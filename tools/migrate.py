#!/usr/bin/env python3
"""Converts LegalDown documents to the syntax of the current draft. The printed wording of the text stays the same.

    pip install markdown-it-py pyyaml
    python tools/migrate.py FILE...            say what would change
    python tools/migrate.py --write FILE...    change the files

Name the main documents; their include fragments and LegalDown attachment files are converted with them. A document that
needs a person's decision is left as it is, with the reason. "check" marks what a person should look at afterwards.

Converted so far: sides, party labels, document_type, {{side:}} (specification §16.13).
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


class Stop(Exception):
    """A person must decide."""


def escaped(text):
    """Text that Markdown prints character for character."""
    result = re.sub(r'([\\`*_\[\]<>{}&|~])', r'\\\1', text)
    if reader.MD.renderInline(result) != html.escape(text, quote=True):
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
    if 'sides' not in top and 'document_type' not in top:
        return text, names
    kind = 'contract'
    if 'document_type' in top:
        kind = one_line(top['document_type'][1], 'document_type') or 'contract'
        if kind not in ('contract', 'unilateral_act', 'collective_act'):
            raise Stop(f'document_type "{kind}" is unknown')
    gone, put = set(), {}                              # line numbers that go; new lines by the line they stand before

    def drop(number):
        gone.add(number)
        comment = re.search(r'(?:^|\s)(#.*)', lines[number])
        if comment and not re.search(r'["\'].*#.*["\']', lines[number]):
            checks.append(f'comment removed from the frontmatter: {comment[1].strip()}')

    if 'document_type' in top:
        drop(top['document_type'][0].start_mark.line)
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
                legal = one_line(field['legal_name'][1], 'a legal_name') if 'legal_name' in field else ''
                label = one_line(field['label'][1], 'the label of a party').strip() if 'label' in field else ''
                names.parties[pid] = (label or None, legal)
                if label and label not in (legal, printed):
                    checks.append(f'the parties block no longer shows the short name "{label}" of {legal}: define it in '
                                  f'the text, as in {{{{party: {pid}}}}} ("{label}" {{{{def: {pid}}}}})')
                first, last = party.start_mark.line, party.end_mark.line      # a block ends where the next begins
                while last > first + 1 and (not lines[last - 1].strip() or lines[last - 1].lstrip().startswith('#')):
                    last -= 1
                dash = lines[first].index('-')
                for number in range(first, last):
                    kept.add(number)
                    line = lines[number]
                    if 'label' in field and number == field['label'][0].start_mark.line:
                        if number == first:
                            raise Stop('the label is the first field of a party')
                        drop(number)
                        continue
                    if number == field['name'][0].start_mark.line:
                        column = field['name'][0].start_mark.column
                        line = line[:column] + 'id' + line[column + 4:]
                    indent = len(line) - len(line.lstrip(' '))
                    line = ' ' * max(0, indent - dash + 2) + line.lstrip(' ') if line.strip() else line
                    new.append(line if line.endswith('\n') else line + '\n')
                    if number == field['name'][0].start_mark.line:
                        new.append(f'    side: {source}\n')
                        if kind != 'contract' and name != 'issuer':
                            new.append('    signs: false\n')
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
    return ''.join(result), names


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


def convert_body(body, names):
    edits = []
    for token, cell, offsets in blocks(body):
        for d in reader.scan(token.content)[1]:
            if d.name not in ('party', 'side') or d.malformed or d.repeated:
                continue
            source, text = token.content[d.start:d.end], names.old(d)
            if text is None:
                raise Stop(f'{source} names nobody')
            if d.name == 'side':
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
    """The text of each block as HTML, with the names filled in; for the comparison of old and new."""
    result = []
    for token, _, _ in blocks(body):
        text = token.content
        for d in reversed(reader.scan(text)[1]):
            if d.name in ('party', 'side') and not d.malformed and not d.repeated and name_of(d) is not None:
                text = text[:d.start] + escaped(name_of(d)) + text[d.end:]
        result.append(reader.MD.renderInline(text))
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
    else:
        new_front = front
    new_body = convert_body(body, names)
    if printed(body, names.old) != printed(new_body, names.new):
        raise Stop('the converted text would print differently')
    result = opening + new_front + closing + new_body
    if result != text and opening:
        try:
            meta = yaml.load(new_front, yaml.BaseLoader) or {}
        except yaml.YAMLError as error:
            raise Stop('the converted frontmatter cannot be read') from error
        if names.parties and {p['id']: p.get('legal_name', '') for p in meta['parties']} != \
                {k: v[1] for k, v in names.parties.items()}:
            raise Stop('the converted list of parties differs')
    return mark + result.replace('\n', breaks), names


def fragments(path, source):
    """The LegalDown files that a file includes or attaches."""
    _, front, _, body = split(source.lstrip('\ufeff').replace('\r\n', '\n'))
    try:
        meta = yaml.load(front, yaml.BaseLoader) if front else {}
    except yaml.YAMLError:
        meta = {}
    attached = meta.get('attachments') if isinstance(meta, dict) else None
    found = [a.get('file') for a in attached or [] if isinstance(a, dict)] if isinstance(attached, list) else []
    found += [d.value for token, _, _ in blocks(body) for d in reader.scan(token.content)[1]
              if d.name == 'include' and not d.malformed]
    for name in found:
        target = os.path.normpath(os.path.join(os.path.dirname(path), name)) if isinstance(name, str) else ''
        if target.endswith(LEGALDOWN) and os.path.isfile(target):
            yield target


def read(path):
    with open(path, encoding='utf-8', newline='') as f:
        return f.read()


def plan(paths):
    """{main document: (new texts by path, checks) or the reason to stop}"""
    result, made = {}, {}
    for main in dict.fromkeys(os.path.normpath(p) for p in paths):
        checks, files = [], {}
        try:
            files[main], names = convert(read(main), checks=checks)
            queue = list(fragments(main, read(main)))
            while queue:
                path = queue.pop(0)
                if path not in files:
                    files[path], _ = convert(read(path), names)
                    queue += fragments(path, read(path))
            result[main] = files, checks
            for path, text in files.items():
                made.setdefault(path, {}).setdefault(text, []).append(main)
        except Stop as stop:
            result[main] = str(stop)
    for path, texts in made.items():
        if len(texts) > 1:
            for main in sum(texts.values(), []):
                result[main] = f'{path} is shared by documents in which it prints different names'
    stopped = {path for main, r in result.items() if isinstance(r, str) for path in [main, *fragments(main, read(main))]}
    for main, r in result.items():
        if not isinstance(r, str) and any(path in stopped and text != read(path) for path, text in r[0].items()):
            result[main] = 'it shares a file with a document that needs a person'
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
