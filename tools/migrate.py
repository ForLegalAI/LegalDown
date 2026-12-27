#!/usr/bin/env python3
"""Converts LegalDown documents of version 0.2 to version 0.3. The wording of the text stays the same.
CHANGELOG.md says what prints differently nevertheless, such as quotation marks where a term is defined.

    pip install markdown-it-py pyyaml
    python tools/migrate.py FILE...            say what would change
    python tools/migrate.py --write FILE...    change the files

Name the main documents; their included files and LegalDown attachment files are converted with them. Name all documents
that share such a file in one call. Name answers files (.yaml, .yml, .json) too. A document that needs a person's decision is left as it is, with the reason. "check"
marks what a person should look at afterwards.

Converted: `legaldown`, sides, party labels, document_type, {{side:}}; currency= and unit=, answers and defaults written as maps,
{{field:}}, field_types, note= (specification §16.13). Headings with the same text receive the identifiers that they had, where
something refers to them (§5.5). Reported, but not changed: included and attached files that nest, are
used twice, or have headings of the wrong level (§12);
underlined headings, indented and unclosed code (§4.1, §8.7), and terms in single quotation marks (§7.2); phrases, text defaults,
and answers with a character that is not allowed, and misplaced blanks (§T7.1, §10.7).
"""
import html
import json
import os
import re
import sys

import yaml

import reader

FRONT = re.compile(r'(---[ \t]*\n)(.*?)(^---[ \t]*(?:\n|\Z))', re.S | re.M)
LEGALDOWN = ('.lgd', '.legaldown', '.legal.md')
ANSWERS = ('.yaml', '.yml', '.json')


FILES = {
    'code-indented': 'the text is code because of its indentation; move it to the left, or put it between lines of ```',
    'code-unclosed': 'the code block has no closing line, so all that follows is code',
    'fragment-heading-level': 'the heading has the wrong level for the place where the file is included or attached',
    'fragment-repeated': 'the file is used twice in the document; keep one place',
    'heading-skip': 'the heading skips a level in this file; one that continues a section of an included file moves there',
    'heading-underlined': 'the text above this line was a heading; write # for a heading, or an empty line before a rule',
    'include-nested': 'an included or attached file cannot include another; include both in the main document',
    'insertion-boundary': 'a blank or choice cannot stand here: in a link address or HTML tag, after an unfinished link or tag, or as '
                          'a paragraph that can be empty (give the paragraph a condition instead)',
    'include-text-after': 'the text after this include belongs to the last section of the included file; move it before the '
                          'include or into the file'}


UNCHECKED = '''This script and reader.py do not find every new Error. Look yourself for formatting in headings, two markers in a row,
drafting notes in lists, conditions that are printed as text, text after a comment on its line, `[label]: address`, an
{{include:}} beside other text, and table rows that are too long. CHANGELOG.md, "Overview", lists all of them.'''
NOT_PRINTED = ('effective_date', 'governing_law', 'supersedes', 'adopted_by', 'adoption_date')
NOT_ALLOWED = 'an answer or phrase cannot hold ` < > { } | or a control character; write it differently'


class Stop(Exception):
    """A person must decide."""


def in_html(text):
    return html.escape(text, quote=False).replace('"', '&quot;')


def escaped(text):
    """Text that Markdown prints character for character."""
    result = re.sub(r'([\\`*_\[\]<>{}&|~])', r'\\\1', text)
    if reader.MD.renderInline(result) != in_html(text):
        raise Stop(f'the name "{text}" cannot be written as plain text')
    return result


def quoted(value):
    """A value as written in a directive (§11.3)."""
    if re.search(r'[,"“”„«»]|\}\}|^\s|\s$', value) or reader.PARAM.match(value):
        return '"' + value.replace('\\', '\\\\').replace('"', '\\"') + '"'
    return value


class Names:
    """What {{party:}} and {{side:}} print."""

    def __init__(self):
        self.sides, self.parties = {}, {}              # name: printed text; name: (label or None, legal name)

    def old(self, d):
        if d.name == 'side':
            return d.params.get('label') or self.sides.get(d.value)
        label, legal = self.parties.get(d.value, (None, None))
        return d.params.get('label') or label or legal

    def new(self, d):
        return d.params.get('label') or self.parties.get(d.value, (None, None))[1]


def fields(node, what):
    if not isinstance(node, yaml.MappingNode) or node.flow_style:
        raise Stop(f'{what} is not written with one field per line')
    result = {}
    for key, value in node.value:
        if not isinstance(key, yaml.ScalarNode):
            raise Stop(f'{what} has a field whose name is not a text')
        if key.value in result:
            raise Stop(f'the frontmatter has two fields "{key.value}" in one place')
        result[key.value] = (key, value)
    return result


def items(node, what):
    if not isinstance(node, yaml.SequenceNode) or node.flow_style or not node.value:
        raise Stop(f'{what} is not a list with one entry per line')
    return node.value


def one_line(node, what):
    """The text of a field, empty where it has no value."""
    if not isinstance(node, yaml.ScalarNode) or '\n' in node.value:
        raise Stop(f'{what} is not a text on one line')
    return '' if node.style is None and node.value in ('~', 'null', 'Null', 'NULL') else node.value


def convert_front(text, checks):
    """(new frontmatter, names) for the text between the dashes."""
    names = Names()
    try:
        root = yaml.compose(text, yaml.BaseLoader)
    except yaml.YAMLError as error:
        raise Stop('the frontmatter cannot be read') from error
    if root is None:
        return text, names
    if not isinstance(root, yaml.MappingNode):
        raise Stop('the frontmatter is not a map')
    if root.flow_style:
        return text, names
    top, lines = fields(root, 'the frontmatter'), text.splitlines(keepends=True)
    kind = 'contract'
    if 'document_type' in top:
        kind = one_line(top['document_type'][1], 'document_type') or 'contract'
        if kind not in ('contract', 'unilateral_act', 'collective_act'):
            raise Stop(f'document_type "{kind}" is unknown')
        if kind != 'contract' and 'sides' not in top:
            raise Stop('an act without sides: who signs?')
    gone, put = set(), {}                              # line numbers that go; new lines by the line they stand before

    def drop(number):
        gone.add(number)
        comment = re.search(r'(?:^|\s)(#.*)', lines[number])
        if comment and not re.search(r'["\'].*#.*["\']', lines[number]):
            checks.append(f'comment removed from the frontmatter: {comment[1].strip()}')

    def lines_of(pair):
        """The lines of a field, from its name to the end of its value."""
        start, end = pair[0].start_mark.line, pair[1].end_mark
        whole = end.line < len(lines) and lines[end.line][:end.column].strip() or end.line == start
        return range(start, end.line + 1 if whole else end.line)

    if 'document_type' in top:
        for number in lines_of(top['document_type']):
            drop(number)
    if 'sides' in top:
        if 'parties' in top:
            raise Stop('the frontmatter has both sides and parties')
        key, node = top['sides']
        new, kept = ['parties:\n'], set()
        for side in items(node, 'sides'):
            part = fields(side, 'a side')
            if 'name' not in part or 'parties' not in part:
                raise Stop('a side has no name or no parties')
            if set(part) - {'name', 'label', 'parties'}:
                raise Stop('a side has fields of its own: ' + ', '.join(sorted(set(part) - {'name', 'label', 'parties'})))
            name = one_line(part['name'][1], 'the name of a side')
            if not reader.ID.match(name) or name in names.sides:
                raise Stop(f'the side name "{name}" is not valid or stands twice')
            printed = ' '.join(word.capitalize() for word in name.split('-'))
            source = printed
            if 'label' in part and one_line(part['label'][1], 'the label of a side').strip():
                a, b = part['label'][1].start_mark, part['label'][1].end_mark
                printed = part['label'][1].value
                source = lines[a.line][a.column:b.column] if a.line == b.line else json.dumps(printed, ensure_ascii=False)
            if printed in names.sides.values():
                raise Stop(f'two sides print the same words, "{printed}"')
            names.sides[name] = printed
            for party in items(part['parties'][1], 'the parties of a side'):
                field = fields(party, 'a party')
                if 'name' not in field:
                    raise Stop('a party has no name')
                if {'id', 'side', 'signs'} & set(field):
                    raise Stop('a party has a field of its own named id, side, or signs')
                pid = one_line(field['name'][1], 'the name of a party')
                if not reader.ID.match(pid) or pid in names.parties:
                    raise Stop(f'the party name "{pid}" is not valid or stands twice')
                legal = one_line(field['legal_name'][1], 'a legal_name').strip() if 'legal_name' in field else ''
                if not legal:
                    raise Stop(f'the party "{pid}" has no legal_name')
                label = one_line(field['label'][1], 'the label of a party').strip() if 'label' in field else ''
                names.parties[pid] = (label or None, legal)
                if label and label not in (legal, printed):
                    checks.append(f'the frontmatter no longer holds the short name "{label}" of {legal}: define it in '
                                  f'the text at the first use, as in {{{{party: {pid}}}}} ("{label}" {{{{def: {pid}}}}}), and '
                                  f'write "{label}" after that')
                first, last = party.start_mark.line, party.end_mark.line      # a block ends where the next begins
                while last > first + 1 and (not lines[last - 1].strip() or lines[last - 1].lstrip().startswith('#')):
                    last -= 1
                at = field['name'][0].start_mark
                dash = lines[first].find('-')
                if not re.match(r' *-[ ]+$', lines[first][:party.start_mark.column]) \
                        or not lines[at.line].startswith('name:', at.column):
                    raise Stop(f'the party "{pid}" is written in an unusual way')
                labels = lines_of(field['label']) if 'label' in field else ()
                for number in range(first, last):
                    kept.add(number)
                    line = lines[number]
                    if number in labels:
                        if number == first:
                            raise Stop('the label is the first field of a party')
                        drop(number)
                        continue
                    if number == at.line:
                        line = line[:at.column] + 'id' + line[at.column + 4:]
                    indent = len(line) - len(line.lstrip(' '))
                    line = ' ' * max(0, indent - dash + 2) + line.lstrip(' ') if line.strip() else line
                    new.append(line if line.endswith('\n') else line + '\n')
                    if number == at.line:
                        space = ' ' * (at.column - dash + 2)
                        new.append(f'{space}side: {source}\n')
                        if kind != 'contract' and name != 'issuer':
                            new.append(f'{space}signs: false\n')
        if kind != 'contract' and 'issuer' not in names.sides:
            raise Stop('an act without a side "issuer": who signs?')
        start, end = key.start_mark.line, node.end_mark.line
        while end > start + 1 and (not lines[end - 1].strip() or lines[end - 1].startswith('#')):
            end -= 1
        for number in range(start, end):
            if number not in kept:
                drop(number)
            gone.add(number)
        put[start] = new
    result = []
    for number, line in enumerate(lines):
        result += put.get(number, [])
        if number not in gone:
            result.append(line)
    result = ''.join(result)
    if 'sides' in top or 'document_type' in top:
        compare(text, result, names, kind)
    return result, names


def compare(old, new, names, kind):
    """Every field of the new frontmatter must have the value it had."""
    old = yaml.load(old, yaml.BaseLoader)
    try:
        new = yaml.load(new, yaml.BaseLoader) or {}
    except yaml.YAMLError as error:
        raise Stop('the frontmatter is written in an unusual way') from error
    old.pop('document_type', None)
    if 'sides' in old:
        old['parties'] = []
        for side in old.pop('sides'):
            for party in side['parties']:
                party.pop('label', None)
                extra = {'signs': 'false'} if kind != 'contract' and side['name'] != 'issuer' else {}
                old['parties'].append({'id': party.pop('name'), 'side': names.sides[side['name']], **extra, **party})
    if old != new:
        raise Stop('the frontmatter is written in an unusual way')


def bars(text, cell):
    """Text as it is written in a table cell."""
    return text.replace('|', '\\|') if cell else text


def blocks(body):
    """(inline token, whether it is a table cell, offsets of its lines in the body) for each heading, paragraph, cell."""
    lines, starts, position = body.split('\n'), [0], {}
    for line in lines:
        starts.append(starts[-1] + len(line) + 1)
    stack = []
    for token in reader.MD.parse(body):
        if token.nesting == 1:
            stack.append(token)
        elif token.nesting == -1:
            stack.pop()
        if token.type != 'inline':
            continue
        cell = stack[-1].type in ('td_open', 'th_open')
        first = (token.map or stack[-1].map or stack[-2].map)[0]
        offsets = []
        for number, part in enumerate(token.content.split('\n'), first):
            part = bars(part, cell)
            column = lines[number].find(part, position.get(number, 0))
            if cell and column >= 0:
                position[number] = column + len(part)
            offsets.append(starts[number] + column if column >= 0 else None)
        yield token, cell, offsets


def place(body, token, cell, offsets, d):
    """Where a directive stands in the body."""
    source, line = bars(token.content[d.start:d.end], cell), token.content.count('\n', 0, d.start)
    before = bars(token.content[token.content.rfind('\n', 0, d.start) + 1:d.start], cell)
    start = offsets[line] + len(before) if offsets[line] is not None else 0
    if body[start:start + len(source)] != source:
        raise Stop(f'{source} was not found in the file')
    return start, start + len(source)


def replace(text, edits):
    edits = sorted(edits, reverse=True)
    if any(second[1] > first[0] for first, second in zip(edits, edits[1:])):
        raise Stop('two changes in the same place')
    for start, end, result in edits:
        text = text[:start] + result + text[end:]
    return text


def convert_body(body, names, checks):
    edits = []
    for token, cell, offsets in blocks(body):
        for d in reader.scan(token.content)[1]:
            if d.name not in ('party', 'side') or d.malformed or d.repeated:
                continue
            source, text = token.content[d.start:d.end], names.old(d)
            if d.value not in (names.sides if d.name == 'side' else names.parties):
                raise Stop(f'{source} names nobody')
            if d.name == 'side':
                hint = f'the text now says "{text}" without a directive: define the group, as in (together, the ' \
                       f'"{names.sides[d.value]}" {{{{def: {d.value}}}}}), and use {{{{term: {d.value}}}}}'
                if hint not in checks:
                    checks.append(hint)
                if 'note' in d.params:
                    checks.append(f'note removed from {source}')
                if '{{' in text:
                    raise Stop(f'{source} prints a blank')
                result = escaped(text)
                before = token.content[:d.start].split('\n')[-1]
                if not before.strip() and re.match(r'[-+#=>]|\d+[.)]', text):
                    raise Stop(f'{source} would begin a line with "{text}"')
            elif names.new(d) == text:
                continue
            else:
                if '{{' in text:
                    raise Stop(f'the label "{text}" cannot be written in {source}')
                result = source[:-2].rstrip() + ', label=' + quoted(text) + '}}'
            edits.append((*place(body, token, cell, offsets, d), bars(result, cell)))
    return replace(body, edits)


def printed(body, name_of):
    """The text of each block as HTML, with the names filled in; for the comparison of old and new.

    While Markdown is read, a sign stands in place of each directive, because a directive counts as punctuation (§11.4)."""
    sign, result = next(c for c in '\u203d\u2042\u2051\u204e' if c not in body), []
    for token, _, _ in blocks(body):
        text, found = token.content, []
        for d in reversed(reader.scan(text)[1]):
            if d.name in ('party', 'side') and not d.malformed and not d.repeated and name_of(d) is not None:
                text = text[:d.start] + sign + text[d.end:]
                found.append(in_html(name_of(d)))
        result.append(re.sub(sign, lambda _: found.pop(), reader.MD.renderInline(text)))
    return result


def split(source):
    front = FRONT.match(source)
    return (front[1], front[2], front[3], source[front.end():]) if front else ('', '', '', source)


def convert(source, names=None, checks=None):
    """The new text of one file and its names. `names` come from the main document when the file is a fragment."""
    checks = checks if checks is not None else []
    mark = '\ufeff' if source.startswith('\ufeff') else ''
    source = source[len(mark):]
    breaks = '\r\n' if '\r\n' in source else '\n'
    text = source.replace('\r\n', '\n')
    if '\r' in text or breaks == '\r\n' and text.replace('\n', '\r\n') != source:
        raise Stop('the file mixes line endings')
    opening, front, closing, body = split(text)
    if names is None:
        new_front, names = convert_front(front, checks)
        if not names.parties:                          # no sides: the document has the present form, or no parties
            if any(d.name == 'side' for token, _, _ in blocks(body) for d in reader.scan(token.content)[1]):
                raise Stop('the text has a {{side:}}, but the frontmatter has no sides')
            return mark + (opening + new_front + closing + body).replace('\n', breaks), names
    elif opening or body.startswith('---'):
        raise Stop('an included or attached file has frontmatter of its own')
    else:
        new_front = front
    new_body = convert_body(body, names, checks)
    if printed(body, names.old) != printed(new_body, names.new):
        raise Stop('the converted text would print differently')
    result = opening + new_front + closing + new_body
    return mark + result.replace('\n', breaks), names


def value(number, unit, words):
    """The present form of an amount or a period, or the reason why a person must write it."""
    number = number or ''
    if not reader.NUMBER.fullmatch(number):
        return None, 'the number has a leading zero or a character that is not allowed; write it like 500 or 12500.50'
    if unit is None:
        return number, None
    if words:
        if unit not in reader.UNITS:
            return None, f'the unit {unit} is unknown'
        if '.' in number and unit in ('MO', 'Y'):
            return None, 'a part of a month or year is not allowed; write whole months, or days'
        unit = reader.UNITS[unit][:-1] if number == '1' else reader.UNITS[unit]
    elif not re.fullmatch('[A-Z]{3}', unit):
        return None, f'{unit} is not a currency code of three capital letters; write the amount as ordinary text'
    return f'{number} {unit}', None


def directive(d, say):
    """The present form of a directive, None where it stays as it is."""
    params, words = dict(d.params), d.name == 'duration'
    note = params.pop('note', None) if d.name != 'choose' else None
    name, text = d.name, d.value
    if name in ('money', 'duration'):
        unit = params.pop('unit' if words else 'currency', None)
        if unit is None:
            number, rest = reader.amount(text or '')
            if number and rest is None:
                say('the duration has no unit' if words else 'the amount has no currency')
        else:
            new, reason = value(text, unit, words)
            if reason:
                say(reason)
                return None
            text = new
            if not words:
                ambiguous(new, say)
    elif name == 'field':
        params.pop('type', None)
        if not (text or '').strip() or reader.OPEN.search(text):
            say('the {{field:}} is empty or shows a directive')
            return None
        name = 'text'
    elif name == 'placeholder' and params.get('unit') in reader.UNITS and params.get('type') in (None, 'duration'):
        params['unit'] = reader.UNITS[params['unit']]
    if (name, text, params) == (d.name, d.value, d.params):
        return None
    result = '{{' + name + ': ' + ', '.join(([] if text is None else [quoted(text)]) +
                                            [f'{k}={quoted(v or "")}' for k, v in params.items()]) + '}}'
    return result + ('<!-- ' + note.replace('-->', '-- >') + ' -->' if (note or '').strip() else '')


def meaning(body):
    """The text of each block with what its values say, the same for the earlier and the present form."""
    sign, result = next(c for c in '\u203d\u2042\u2051\u204e' if c not in body), []
    for token, _, _ in blocks(body):
        text, found = token.content, []
        for d in reversed(reader.scan(text)[1]):
            if d.malformed or d.repeated:
                continue
            params = {k: v for k, v in d.params.items() if k != 'note' or d.name == 'choose'}
            unit = params.pop({'money': 'currency', 'duration': 'unit'}.get(d.name), None)
            said = f'{d.value} {unit}' if unit is not None else d.value
            if d.name in ('duration', 'placeholder'):
                key = said if d.name == 'duration' else params.get('unit')
                key = re.sub(r'\b(MIN|MO|[SHDWY])$', lambda m: reader.UNITS[m[1]], key or '').removesuffix('s')
                said, params = (key, params) if d.name == 'duration' else (said, {**params, 'unit': key})
            if d.name == 'field':
                params.pop('type', None)
            text = text[:d.start] + sign + text[d.end:]
            found.append(str(('text' if d.name == 'field' else d.name, said, sorted(params.items(), key=str))))
        printed_text = re.sub(r'<!--.*?-->', '', reader.MD.renderInline(text), flags=re.S)
        result.append(re.sub(sign, lambda _: found.pop(), printed_text))
    return result


def simple(value_):
    """Loaded YAML with every map that stands for an amount or a period written as one text."""
    if isinstance(value_, list):
        return [simple(v) for v in value_]
    if not isinstance(value_, dict):
        return value_
    for keys in (('amount', 'currency'), ('value', 'unit')):
        if keys[0] in value_ and set(value_) <= set(keys) and all(isinstance(v, str) for v in value_.values()):
            return value(value_[keys[0]], value_.get(keys[1]), keys[0] == 'value')[0] or value_
    return {k: simple(v) for k, v in value_.items()}


def compose(text, what):
    """The YAML tree of a text. Nothing in it may stand in two places."""
    try:
        if any(getattr(event, 'anchor', None) for event in yaml.parse(text, yaml.BaseLoader)):
            raise Stop(f'{what} use YAML anchors (&) or aliases (*); write each value where it belongs')
        return yaml.compose(text, yaml.BaseLoader)
    except yaml.YAMLError as error:
        raise Stop(f'{what} cannot be read') from error


def unchanged(old, new, left_out=()):
    """Stop unless both YAML texts say the same, apart from the fields in `left_out`."""
    try:
        old, new = (simple(yaml.load(text, yaml.BaseLoader) or {}) for text in (old, new))
    except (yaml.YAMLError, TypeError) as error:
        raise Stop('the converted values cannot be read') from error
    old, new = ({k: v for k, v in x.items() if k not in left_out} for x in (old, new))
    if old != new:
        raise Stop('a value cannot be converted without changing another one; write it as one text by hand')


def ambiguous(new, say):
    if re.match(r'[1-9]\d{0,2}\.\d{3}( |$)', new or '') and new[-3:] not in reader.THREE_DECIMALS:
        say(f'{new}: check that the point does not separate thousands')


def maps(text, pairs, say):
    """Edits that write {amount, currency} and {value, unit} as one text (§T7.1)."""
    edits = []
    for key, node in pairs:
        if not isinstance(node, yaml.MappingNode) or not all(
                isinstance(x, yaml.ScalarNode) for pair in node.value for x in pair):
            continue
        parts = {k.value: v.value for k, v in node.value}
        words = 'value' in parts
        if len(parts) != len(node.value) or not set(parts) <= ({'value', 'unit'} if words else {'amount', 'currency'}) \
                or not parts:
            continue
        line = text.count('\n', 0, key.start_mark.index) + 1
        new, reason = value(parts.get('value' if words else 'amount'), parts.get('unit' if words else 'currency'), words)
        if reason:
            say(line, f'{key.value}: {reason}')
            continue
        if any(v.start_mark.line != v.end_mark.line for _, v in node.value):
            say(line, f'{key.value}: a value that is not on one line; write "{new}" by hand')
            continue
        if not words:
            ambiguous(new, lambda text, line=line: say(line, text))
        start, end = (node.start_mark.index, node.end_mark.index) if node.flow_style else \
            (key.end_mark.index, max(v.end_mark.index for _, v in node.value))
        comment = '' if node.flow_style else ''.join(re.findall(r'(?:^|\s)(#.*)', text[start:end]))
        if comment:
            say(line, f'comment removed: {comment}')
        edits.append((start, end, f'"{new}"' if node.flow_style else f': {new}'))
    return edits


def convert_values(source, path, checks, original=None):
    """Money, durations, custom fields, and notes (§10) in one file. Messages give the lines of the original."""
    mark = '\ufeff' if source.startswith('\ufeff') else ''
    breaks = '\r\n' if '\r\n' in source else '\n'
    opening, front, closing, body = split(source[len(mark):].replace('\r\n', '\n'))

    before = ''.join(split((original or source).lstrip('\ufeff').replace('\r\n', '\n'))[:3]).split('\n')
    now = (opening + front + closing).split('\n')

    def say(line, text):
        if line >= len(now):
            line += len(before) - len(now)
        elif before.count(now[line - 1]) == 1:
            line = before.index(now[line - 1]) + 1
        checks.append(f'{path}:{line}: {text}')

    root = compose(front, 'the fields of the frontmatter') if front else None
    edits, first = [], opening.count('\n')
    found = [key for key, _ in root.value if key.value in NOT_PRINTED] if isinstance(root, yaml.MappingNode) else []
    if found:
        say(found[0].start_mark.line + 1 + first, f'no longer checked, and printed only by a style that says so: {", ".join(key.value for key in found)}; '
                                                  'say in the text whatever is to bind the parties')
    for key, node in root.value if isinstance(root, yaml.MappingNode) else []:
        if key.value == 'questions' and isinstance(node, yaml.MappingNode):
            pairs = [pair for _, question in node.value if isinstance(question, yaml.MappingNode)
                     for pair in question.value if pair[0].value == 'default']
            for _, node_ in pairs:
                if isinstance(node_, yaml.ScalarNode) and reader.REFUSED.search(node_.value):
                    say(node_.start_mark.line + 1 + first, NOT_ALLOWED)
            edits += maps(front, pairs, lambda line, text: say(line + first, text))
        elif key.value == 'legaldown' and isinstance(node, yaml.ScalarNode) and node.value in ('0.1', '0.2'):
            edits.append((node.start_mark.index, node.end_mark.index, '"0.3"'))
        elif key.value == 'field_types' and not root.flow_style:
            types = [k.value for k, _ in node.value] if isinstance(node, yaml.MappingNode) else []
            last = max([key.end_mark.index] + [x.end_mark.index for pair in (node.value if types else []) for x in pair]
                       + ([node.end_mark.index] if isinstance(node, yaml.ScalarNode) or node.flow_style else []))
            end = front.find('\n', last - (front[last - 1:last] == '\n'))
            edits.append((key.start_mark.index, end + 1 if end >= 0 else len(front), ''))
            say(key.start_mark.line + 1 + first, 'field_types removed; its types were: ' + (', '.join(types) or 'none'))
            for comment in re.findall(r'(?:^|\s)(#.*)', front[key.start_mark.index:edits[-1][1]]):
                say(key.start_mark.line + 1 + first, f'comment removed: {comment}')
    if edits:
        new_front = replace(front, edits)
        unchanged(front, new_front, ['field_types', 'legaldown'])
        front = new_front

    def blank(match):
        d, line = reader.Directive(match[0], 0, 'placeholder', len(match[0])), 0
        new = None if d.malformed or d.repeated else directive(d, lambda text: None)
        if new and 'note' in d.params:
            say(1, f'note removed from the frontmatter: {d.params["note"]}')
        return new.split('<!--')[0] if new else match[0]

    front = re.sub(r'\{\{placeholder:[^{}"\'\n]*\}\}', blank, front)
    if re.search(r'\{\{placeholder:[^{}\n]*(note=|unit=(MIN|MO|[SHDWY])\b)', front):
        say(1, 'a blank in the frontmatter still has a note or an earlier unit')
    edits, lines = [], (opening + front + closing).count('\n') + 1
    for token, cell, offsets in blocks(body):
        for d in reader.scan(token.content)[1]:
            line = lines + (token.map[0] if token.map else 0) + token.content.count('\n', 0, d.start)
            if d.malformed and re.search(r'=[ \t]*(,|\}\})', token.content[d.start:d.end]):
                say(line, f'{token.content[d.start:d.end]}: a parameter without a value; leave it out, or write "" in a {{{{choose:}}}}')
            if d.malformed or d.repeated:
                continue
            if d.name == 'def' and re.search(r'[‘‚‹][^‘‚‹\n]*[’‘›][*_]*[ \t]*\Z', token.content[:d.start]):
                say(line, 'the term stands in single quotation marks; write double ones')
            if d.name == 'choose' and any(reader.REFUSED.search(v or '') for v in d.params.values()):
                say(line, f'{token.content[d.start:d.end]}: {NOT_ALLOWED}')
            new = directive(d, lambda text: say(line, f'{token.content[d.start:d.end]}: {text}'))
            if new:
                edits.append((*place(body, token, cell, offsets, d), bars(new, cell)))
    new_body = replace(body, edits)
    if meaning(body) != meaning(new_body):
        raise Stop('the converted text would print differently')
    return mark + (opening + front + closing + new_body).replace('\n', breaks)


def convert_answers(path):
    """({path: new text}, checks) for an answers file."""
    source, checks = read(path), []
    mark = '\ufeff' if source.startswith('\ufeff') else ''
    text = source[len(mark):]
    plain = re.sub(r'(?:^|(?<=\n))(---|\.\.\.)[ \t]*\r?\n?\Z', '', text)        # a last line --- or ... (§T7.1)
    if path.endswith('.json'):
        plain = plain.replace('\t', ' ')                # the same length, so that the places stay right
    root = compose(plain, 'the answers')
    if root is not None and not isinstance(root, yaml.MappingNode):
        raise Stop('the answers are not a map')
    edits = maps(plain, root.value if root else [], lambda line, reason: checks.append(f'{path}:{line}: {reason}'))
    checks += [f'{path}:{node.start_mark.line + 1}: {NOT_ALLOWED}' for _, node in (root.value if root else [])
               if isinstance(node, yaml.ScalarNode) and reader.REFUSED.search(node.value)]
    if edits:
        unchanged(plain, replace(plain, edits))
    return {path: mark + replace(text, edits)}, checks


def linked(path, source):
    """The existing LegalDown files that a file includes or attaches, and those of its translations and its original."""
    _, front, _, body = split(source.lstrip('\ufeff').replace('\r\n', '\n'))
    try:
        meta = yaml.load(front, yaml.BaseLoader) if front else {}
    except yaml.YAMLError:
        meta = {}
    meta = meta if isinstance(meta, dict) else {}

    def get(name, kind):
        return meta[name] if isinstance(meta.get(name), kind) else kind()

    parts = [a.get('file') for a in get('attachments', list) if isinstance(a, dict)]
    parts += [d.value for token, _, _ in blocks(body) for d in reader.scan(token.content)[1]
              if d.name == 'include' and not d.malformed]
    others = [*get('translations', dict).values(), get('amends', dict).get('file')]

    def existing(names):
        paths = [os.path.normpath(os.path.join(os.path.dirname(path), n)) for n in names if isinstance(n, str)]
        return [p for p in paths if p.endswith(LEGALDOWN) and os.path.isfile(p)]

    return existing(parts), existing(others)


def read(path):
    try:
        with open(path, encoding='utf-8', newline='') as f:
            return f.read()
    except FileNotFoundError as error:
        raise Stop(f'there is no file {path}') from error
    except IsADirectoryError as error:
        raise Stop('this is a folder; name the files') from error
    except (OSError, UnicodeDecodeError) as error:
        raise Stop(f'{path} cannot be read as UTF-8 text') from error


def identifiers(document, files, checks):
    """Write the identifiers that version 0.2 gave to headings with the same text, where something refers to them (§5.5)."""
    attached = {texts.get('id') for texts, _, _ in document.attachments()}
    explicit = attached | {i for _, i, _, _ in document.headings if i} | {i for i, _ in document.anchors}
    wanted = {d.value for d, _ in document.directives if d.name == 'ref'} - explicit
    automatic = [reader.slug(text) for _, i, text, _ in document.headings if not i]
    unsure = {'heading-underlined', 'fragment-repeated', 'include-nested'} & {d[0] for d in document.diagnostics}
    if unsure or 'questions' in (document.meta or {}):         # version 0.2 may have counted the headings differently
        repeated = {i for i in automatic if automatic.count(i) > 1 or i in explicit or unsure}
        lost = sorted(i for i in wanted if i not in automatic and re.sub(r'-\d+$', '', i) in repeated or automatic.count(i) > 1)
        if lost:
            checks.append(f'{document.path}: headings have the same text, so {", ".join(lost)} may no longer be the identifier of one; '
                          'write it by hand at the heading that is meant, unless the headings exclude each other')
        return
    taken = set(explicit)
    for _, identifier, text, (name, line) in document.headings:
        if identifier:
            continue
        base = old = reader.slug(text)
        number = 1
        while old in taken:
            number += 1
            old = f'{base}-{number}'
        taken.add(old)
        if old not in wanted or old == base and automatic.count(base) == 1:
            continue
        path = os.path.normpath(os.path.join(os.path.dirname(document.path), name)) if name else document.path
        with open(path, encoding='utf-8') as f:
            before = f.read().count('\n')
        lines = files[path].split('\n')
        at = len(lines) - 1 - before + line - 1            # the body keeps its lines; the frontmatter may not
        heading = re.fullmatch(r'( {0,3}#+[ \t].*?[^\s#}])([ \t]*(?:<!--.*?-->[ \t]*)*\r?)', lines[at])
        checks.append(f'{path}:{line}: {{#{old}}} belongs at the heading, which had this identifier in version 0.2'
                      + ('' if heading else '; write it by hand'))
        if not heading:
            continue
        lines[at] = f'{heading[1]} {{#{old}}}{heading[2]}'
        files[path] = '\n'.join(lines)


def one_document(main, named):
    """({path: new text} for the document and its parts, checks)"""
    checks, files = [], {}
    files[main], names = convert(read(main), checks=checks)
    queue, others = linked(main, read(main))
    for path in others:
        front = split(read(path).lstrip('\ufeff').replace('\r\n', '\n'))[1]
        if path not in named and (re.search(r'^(sides|document_type)[ \t]*:', front, re.M)
                                  or re.search(r'\{\{(money|duration|field):[^{}\n]*(currency|unit|type)='
                                               r'|\{\{(?!choose:)[a-z]+:[^{}\n]*,[ \t]*(note=|unit=(MIN|MO|[SHDWY])\b)'
                                               r'|(?m:^[ \t]+default:\s*(\{[ \t]*)?(amount|value|currency|unit):)',
                                               read(path))):
            checks.append(f'{path} belongs to this document and still has the earlier form')
    while queue:
        path = queue.pop(0)
        if path not in files:
            files[path] = convert(read(path), names, checks)[0] if names.parties else read(path)
            queue += linked(path, read(path))[0]
    files = {path: convert_values(text, path, checks, read(path)) for path, text in files.items()}
    document = reader.Document(main)
    document.join()
    if not document.missing:
        identifiers(document, files, checks)
    checks += [f'{os.path.join(os.path.dirname(main), name) if name else main}:{line}: {FILES[rule]}'
               for rule, _, name, line in sorted(document.diagnostics, key=lambda d: (d[2] or '', d[3], d[0])) if rule in FILES]
    checks += [f'{main}: {name} cannot be read, so its headings are not checked' for name in document.missing]
    return files, checks


def plan(paths):
    """{main document: (new texts by path, checks) or the reason to stop}"""
    result, made = {}, {}
    named = list(dict.fromkeys(os.path.normpath(p) for p in paths))
    for main in named:
        try:
            result[main] = convert_answers(main) if main.endswith(ANSWERS) else one_document(main, named)
        except Stop as stop:
            result[main] = str(stop)
        except Exception as error:                     # a fault of this script must not stop the other documents
            result[main] = f'this script failed ({type(error).__name__}: {error})'
        else:
            for path, text in result[main][0].items():
                made.setdefault(path, {}).setdefault(text, []).append(main)
    for path, texts in made.items():
        if len(texts) > 1:
            for main in sum(texts.values(), []):
                result[main] = f'{path} is shared by documents in which it needs different text'
    changed = True
    while changed:                                     # a document that stays as it is keeps its parts as they are
        changed, stopped = False, set()
        for main, outcome in result.items():
            if isinstance(outcome, str) and not main.endswith(ANSWERS):
                try:
                    stopped |= {main, *linked(main, read(main))[0]}
                except Exception:                      # the file cannot be read; the reason is in `outcome`
                    pass
        for main, outcome in result.items():
            if not isinstance(outcome, str) and any(p in stopped and t != read(p) for p, t in outcome[0].items()):
                result[main], changed = 'it shares a file with a document that needs a person', True
    return result


def main():
    paths = [a for a in sys.argv[1:] if a != '--write']
    if not paths or '--help' in paths or '-h' in paths:
        print(__doc__)
        return 2
    stopped = 0
    for main_path, outcome in plan(paths).items():
        if isinstance(outcome, str):
            stopped += 1
            print(f'{main_path}: left as it is: {outcome}')
            continue
        files, checks = outcome
        if all(text == read(path) for path, text in files.items()):
            print(f'{main_path}: nothing to convert')
        for path, text in files.items():
            if text != read(path):
                print(f'{path}: {"converted" if "--write" in sys.argv else "would be converted"}')
                if '--write' in sys.argv:
                    with open(path, 'w', encoding='utf-8', newline='') as f:
                        f.write(text)
        for note in checks:
            print(f'check: {note}' if note.startswith(tuple(files)) else f'{main_path}: check: {note}')
    if len(paths) > stopped:
        print(UNCHECKED)
    return 1 if stopped else 0


if __name__ == '__main__':
    sys.exit(main())
