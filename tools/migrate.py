#!/usr/bin/env python3
"""Converts LegalDown documents to the syntax of the current draft. The printed wording of the text stays the same.

    pip install markdown-it-py pyyaml
    python tools/migrate.py FILE...            say what would change
    python tools/migrate.py --write FILE...    change the files

Name the main documents; their include fragments and LegalDown attachment files are converted with them. Name all documents
that share such a file in one call. A document that needs a person's decision is left as it is, with the reason. "check"
marks what a person should look at afterwards.

Converted so far: sides, party labels, document_type, {{side:}} (specification §16.13). Reported, but not changed:
included and attached files that nest, are used twice, or have headings of the wrong level (§12).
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


FILES = {
    'fragment-heading-level': 'the heading has the wrong level for the place where the file is included or attached',
    'fragment-repeated': 'the file is used twice in the document; keep one place',
    'heading-skip': 'the heading skips a level in this file; one that continues a section of an included file moves there',
    'include-nested': 'an included or attached file cannot include another; include both in the main document',
    'include-text-after': 'the text after this include belongs to the last section of the included file; move it before the '
                          'include or into the file'}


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
    if re.search(r'[,"“”„«»]|\}\}|^\s|\s$', value):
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
    if not isinstance(node, yaml.ScalarNode) or '\n' in node.value:
        raise Stop(f'{what} is not a text on one line')
    return node.value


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
                    checks.append(f'the parties block no longer shows the short name "{label}" of {legal}: define it in '
                                  f'the text, as in {{{{party: {pid}}}}} ("{label}" {{{{def: {pid}}}}})')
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
            column = lines[number].find(part, position.get(number, 0))
            if cell and column >= 0:
                position[number] = column + len(part)
            offsets.append(starts[number] + column if column >= 0 else None)
        yield token, cell, offsets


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
                if '{{' in text or cell and '|' in text:
                    raise Stop(f'the label "{text}" cannot be written in {source}')
                result = source[:-2].rstrip() + ', label=' + quoted(text) + '}}'
            line = token.content.count('\n', 0, d.start)
            if offsets[line] is None:
                raise Stop(f'{source} stands in a table cell with \\|')
            start = offsets[line] + d.start - (token.content.rfind('\n', 0, d.start) + 1)
            if body[start:start + len(source)] != source:
                raise Stop(f'{source} was not found in the file')
            edits.append((start, start + len(source), result))
    for start, end, result in sorted(edits, reverse=True):
        body = body[:start] + result + body[end:]
    return body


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
    except (OSError, UnicodeDecodeError) as error:
        raise Stop(f'{path} cannot be read as UTF-8 text') from error


def one_document(main, named):
    """({path: new text} for the document and its parts, checks)"""
    checks, files = [], {}
    files[main], names = convert(read(main), checks=checks)
    queue, others = linked(main, read(main))
    for path in others:
        front = split(read(path).lstrip('\ufeff').replace('\r\n', '\n'))[1]
        if path not in named and re.search(r'^(sides|document_type)[ \t]*:', front, re.M):
            checks.append(f'{path} belongs to this document and still has the earlier form')
    while queue:
        path = queue.pop(0)
        if path not in files:
            files[path] = convert(read(path), names, checks)[0] if names.parties else read(path)
            queue += linked(path, read(path))[0]
    document = reader.Document(main)
    document.join()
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
            result[main] = one_document(main, named)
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
                result[main] = f'{path} is shared by documents in which it prints different names'
    changed = True
    while changed:                                     # a document that stays as it is keeps its parts as they are
        changed, stopped = False, set()
        for main, outcome in result.items():
            if isinstance(outcome, str):
                try:
                    stopped |= {main, *linked(main, read(main))[0]}
                except Stop:
                    pass
        for main, outcome in result.items():
            if not isinstance(outcome, str) and any(p in stopped and t != read(p) for p, t in outcome[0].items()):
                result[main], changed = 'it shares a file with a document that needs a person', True
    return result


def main():
    paths = [a for a in sys.argv[1:] if a != '--write']
    if not paths:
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
            print(f'{main_path}: check: {note}')
    return 1 if stopped else 0


if __name__ == '__main__':
    sys.exit(main())
