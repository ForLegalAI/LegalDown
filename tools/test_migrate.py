#!/usr/bin/env python3
"""Tests for migrate.py. Run: python tools/test_migrate.py"""
import os
import sys
import tempfile

import migrate

FRONT = '''---
title: T
%ssides:
  - name: sellers
    label: %s
    parties:
      - name: acme
        label: %s
        type: legal_entity
        legal_name: Acme Corporation
  - name: buyers
    parties:
      - name: beta
        legal_name: Beta Industries Inc.
---

# Sale

'''


def run(body, side='Seller', label='Acme', extra='', **files):
    """(new text or reason to stop, checks, the other files)"""
    with tempfile.TemporaryDirectory() as folder:
        files = {'main.lgd': FRONT % (extra, side, label) + body + '\n', **{k + '.lgd': v for k, v in files.items()}}
        for name, text in files.items():
            with open(os.path.join(folder, name), 'w', encoding='utf-8', newline='') as f:
                f.write(text)
        mains = [os.path.join(folder, n) for n in files if files[n].startswith('---') and n in ('main.lgd', 'two.lgd')]
        outcome = migrate.plan(mains)[mains[0]]
        if isinstance(outcome, str):
            return outcome, [], {}
        others = {os.path.basename(p): t for p, t in outcome[0].items()}
        return others['main.lgd'].split('# Sale\n\n')[-1].rstrip('\n'), outcome[1], others


def check(name, got, want):
    if got != want:
        print(f'{name}\n  got  {got!r}\n  want {want!r}')
        check.failed += 1


check.failed = 0


def values(check):
    """Money, durations, custom fields, notes, and answers (specification §16.13)."""
    head = '---\ntitle: T\n---\n\n'
    for old, new in (
            ('{{money: 500, currency=EUR}}', '{{money: 500 EUR}}'),
            ('{{money: 500, currency=EUR, note=Net, currency=USD}}', None),
            ('{{money: 500, note=a --> b, currency=EUR}}', '{{money: 500 EUR}}<!-- a -- > b -->'),
            ('{{money: 500, currency=eur}}', None),
            ('{{money: 0500, currency=EUR}}', None),
            ('{{money: 500 EUR}}', None),
            ('{{duration: 1, unit=MO}}', '{{duration: 1 month}}'),
            ('{{duration: 1.5, unit=H}}', '{{duration: 1.5 hours}}'),
            ('{{duration: 3, unit=M}}', None),
            ('{{placeholder: t, type=duration, unit=MIN}}', '{{placeholder: t, type=duration, unit=minutes}}'),
            ('**{{placeholder: t, note="a, b"}}**', '**{{placeholder: t}}<!-- a, b -->**'),
            ('{{field: "a, b", type=code}}', '{{text: "a, b"}}'),
            ('{{field: "a=b", type=code}}', '{{text: "a=b"}}'),
            ('{{field:, type=code}}', None),
            ('{{choose: q, note=A, unit=D, currency=E}}', None),
            ('`{{money: 500, currency=EUR}}`', None),
            ('| a |\n|---|\n| {{field: a\\|b, type=code, note=c\\|d}} |',
             '| a |\n|---|\n| {{text: a\\|b}}<!-- c\\|d --> |')):
        check('value ' + old, migrate.convert_values(head + old + '\n', 'x', []), head + (new or old) + '\n')
    front = """---
title: "T {{placeholder: t, type=duration, unit=MO, note=x}}"
field_types:
  a: A
  # one more
  b: B

questions:
  fee:
    type: money
    default:
      amount: 1200.00
      currency: EUR
  term:
    type: duration
    default: {value: 1, unit: Y}
---
"""
    empty = '---\ntitle: T\nfield_types:\n---\n'
    notes, dated = [], '---\ntitle: T\neffective_date: 2026-05-01\ntags: [a]\nadopted_by: Board\n---\n'
    check('fields without a meaning', (migrate.convert_values(dated, 'x', notes), notes),
          (dated, ['x:3: no longer checked, and printed only by a style that says so: effective_date, adopted_by; '
                   'say in the text whatever is to bind the parties']))
    for old in ('"0.2"', '0.1', "'0.2'"):
        check('the version', migrate.convert_values(f'---\nlegaldown: {old}   # v\ntitle: T\n---\n', 'x', []),
              '---\nlegaldown: "0.3"   # v\ntitle: T\n---\n')
    check('a newer version stays', migrate.convert_values('---\nlegaldown: "0.4"\n---\n', 'x', []), '---\nlegaldown: "0.4"\n---\n')
    check('field_types without a value', migrate.convert_values(empty, 'x', []), '---\ntitle: T\n---\n')
    checks = []
    check('frontmatter', migrate.convert_values(front, 'x', checks), """---
title: "T {{placeholder: t, type=duration, unit=months}}"

questions:
  fee:
    type: money
    default: 1200.00 EUR
  term:
    type: duration
    default: "1 year"
---
""")
    check('frontmatter checks', checks,
          ['x:3: field_types removed; its types were: a, b', 'x:3: comment removed: # one more',
           'x:1: note removed from the frontmatter: x'])
    with tempfile.TemporaryDirectory() as folder:
        for name, old, new in (
                ('a.yaml', 'fee:\n  amount: 1200.00  # net\n  currency: EUR\nterm: {value: 6, unit: MO}\nx:\n  y: 1\n',
                 'fee: 1200.00 EUR\nterm: "6 months"\nx:\n  y: 1\n'),
                ('b.yaml', '---\nfee: {amount: 5, currency: EUR}\n---\n', '---\nfee: "5 EUR"\n---\n'),
                ('c.yaml', 'fee: &a {amount: 5, currency: EUR}\ndep: *a\n',
                 'the answers use YAML anchors (&) or aliases (*); write each value where it belongs'),
                ('d.yaml', 'fee:\n  amount: 5\n  currency: >-\n    EUR\ny: 1\n',
                 'fee:\n  amount: 5\n  currency: >-\n    EUR\ny: 1\n'),
                ('b.json', '{\n\t"fee": {\n\t\t"amount": 5,\n\t\t"currency": "EUR"\n\t}\n}\n', '{\n\t"fee": "5 EUR"\n}\n'),
                ('a.json', '{"fee": {"amount": 0.50, "currency": "EUR"}, "n": 6}', '{"fee": "0.50 EUR", "n": 6}')):
            path = os.path.join(folder, name)
            with open(path, 'w', encoding='utf-8') as file:
                file.write(old)
            got = migrate.plan([path])[path]
            check('answers ' + name, got if isinstance(got, str) else got[0][path], new)


def markdown(check):
    """Forms that a person must change (specification §16.13)."""
    text = '---\ntitle: T\n---\n\n# A\n    code\n\nNovak\n---\n\n‘Fee’ {{def: fee}} and "Client’s" {{def: c}}.\n\n```\nopen\n'
    with tempfile.TemporaryDirectory() as folder:
        path = os.path.join(folder, 'a.lgd')
        with open(path, 'w', encoding='utf-8') as file:
            file.write(text)
        files, checks = migrate.plan([path])[path]
    check('markdown stays', files[path], text)
    check('markdown is named', [c[len(path) + 1:].split(' ')[0] + ' ' + ' '.join(c.split(' ')[1:4]) for c in checks],
          ['11: the term stands', '6: the text is', '9: the text above', '13: the code block'])


def not_allowed(check):
    """Characters that an answer cannot hold, and misplaced blanks (specification §T7.1, §10.7)."""
    text = ('---\ntitle: T\nquestions:\n  who:\n    type: text\n    default: J <j@x.cz>\n  q:\n    type: boolean\n---\n\n# A\n\n'
            'To {{placeholder: who}}{{choose: q, true="{x}", false=""}}.\n\n{{choose: q, true="A_B", false=""}}\n')
    with tempfile.TemporaryDirectory() as folder:
        paths = [os.path.join(folder, name) for name in ('a.lgd', 'a.yaml')]
        for path, content in zip(paths, (text, 'who: "*J*"\nx: a|b\n')):
            with open(path, 'w', encoding='utf-8') as file:
                file.write(content)
        result = migrate.plan(paths)
    check('not allowed: nothing changes', [result[p][0][p] for p in paths], [text, 'who: "*J*"\nx: a|b\n'])
    check('not allowed: named', [c[len(p) + 1:].split(':')[0] for p in paths for c in result[p][1]], ['6', '13', '15', '2'])


def main():
    same = lambda name, body, want, **more: check(name, run(body, **more)[0], want)
    same('names', '{{party: acme}} and {{party: beta}} and {{side: buyers}}.',
         '{{party: acme, label=Acme}} and {{party: beta}} and Buyers.')
    same('label on the directive', '{{party: acme, label=the Seller}} and {{side: sellers, label=Sellers}}',
         '{{party: acme, label=the Seller}} and Sellers')
    same('note', '{{party: acme, note=x}}', '{{party: acme, label=Acme}}<!-- x -->')
    same('a long name before another directive in one block', 'The {{side: sellers}} pay {{party: acme}}.',
         'The Clients and their Affiliates pay {{party: acme, label=Acme}}.', side='Clients and their Affiliates')
    same('Markdown in a side label', '{{side: sellers}} sell', '\\*A\\* \\[b\\](c) \\& D sell', side='"*A* [b](c) & D"')
    same('comma in a label', '{{party: acme}}', '{{party: acme, label="Acme, Inc."}}', label='Acme, Inc.')
    same('code and comments stay', '`{{party: acme}}` {{party: acme}} <!-- {{side: buyers}} -->',
         '`{{party: acme}}` {{party: acme, label=Acme}} <!-- {{side: buyers}} -->')
    same('quotes, lists, and tables', '> {{party: acme}}\n> x {{party: acme}}\n\n- a\n  {{side: buyers}}\n\n'
         '| a | b |\n|---|---|\n| {{party: acme}} | {{party: acme}} |',
         '> {{party: acme, label=Acme}}\n> x {{party: acme, label=Acme}}\n\n- a\n  Buyers\n\n'
         '| a | b |\n|---|---|\n| {{party: acme, label=Acme}} | {{party: acme, label=Acme}} |')
    text = run('x', extra='document_type: unilateral_act\n')[0]
    check('an act without an issuer', text, 'an act without a side "issuer": who signs?')
    for name, more, reason in (
            ('two sides print the same', dict(side='Buyers'), 'two sides print the same words, "Buyers"'),
            ('own field on a side', dict(side='Seller\n    joint: yes'), 'a side has fields of its own: joint'),
            ('own field on a party', dict(label='Acme\n        id: CZ1'),
             'a party has a field of its own named id, side, or signs'),
            ('a blank as a short name', dict(label='"{{placeholder: short}}"'),
             'the label "{{placeholder: short}}" cannot be written in {{party: acme}}'),
            ('unknown type', dict(extra='document_type: letter\n'), 'document_type "letter" is unknown')):
        check(name, run('{{party: acme}}', **more)[0], reason)
    check('a | in a table', run('| a |\n|---|\n| {{party: acme}} |', label='A|B')[0],
          '| a |\n|---|\n| {{party: acme, label=A\\|B}} |')
    check('unknown party', run('{{party: acmee}}')[0], '{{party: acmee}} names nobody')
    check('a folded side label', run('{{side: sellers}}', side='>-\n      The\n      Sellers')[0], 'The Sellers')
    checks = run('x', label='Supplier')[1]
    check('a short name nobody explains', [c.split(':')[0] for c in checks],
          ['the frontmatter no longer holds the short name "Supplier" of Acme Corporation'])
    check('comment', run('x', extra='document_type: contract # default\n', label='Seller')[1],
          ['comment removed from the frontmatter: # default'])
    same('apostrophe', "{{party: acme}} and {{side: sellers}}", "{{party: acme, label=O'Brien}} and l'Acheteur",
         label="O'Brien", side="l'Acheteur")
    same('bold', '**{{side: buyers}}** pay', '**Buyers** pay')
    same('emphasis that would begin', 'x*{{side: buyers}}*y', 'the converted text would print differently')
    same('undeclared side with a label', '{{side: zzz, label=Q}}', '{{side: zzz, label=Q}} names nobody')
    check('note on a side', [c for c in run('The {{side: buyers, note=ask}} pay.')[1] if 'note' in c],
          ['note removed from {{side: buyers, note=ask}}'])
    check('group without a definition', any('define the group' in c for c in run('The {{side: buyers}} pay.')[1]), True)
    for label in ('>-\n          Acme\n          Corp', '"Acme\n          Corp"'):
        front = run('x', label=label)[2]['main.lgd']
        check('label on several lines', 'Acme\n' in front or 'Corp"' in front, False)
    front = run('x', extra='document_type:\n  contract\n')[2]['main.lgd']
    check('document_type on two lines', front.startswith('---\ntitle: T\nparties:'), True)
    old = FRONT % ('', 'Seller', 'Acme')
    for name, text, reason in (
            ('quoted key', old.replace('- name: acme', '- "name": acme'), 'the party "acme" is written in an unusual way'),
            ('dash alone', old.replace('- name: acme', '-\n        name: acme'),
             'the party "acme" is written in an unusual way'),
            ('no legal_name', old.replace('legal_name: Acme', 'other: Acme'), 'the party "acme" has no legal_name'),
            ('complex key', old.replace('title: T', '? [a, b]\n: c'), 'the frontmatter has a field whose name is not a text'),
            ('side directive without sides', '---\ntitle: T\n---\n\n{{side: x}}\n',
             'the text has a {{side:}}, but the frontmatter has no sides')):
        try:
            got = migrate.convert(text)[0]
        except migrate.Stop as stop:
            got = str(stop)
        check(name, got, reason)
    wide = migrate.convert(old.replace('- name: acme\n        label: Acme\n        type: legal_entity\n        legal',
                                       '-   name: acme\n          legal'))[0]
    check('wide dash', '  -   id: acme\n      side: Seller\n      legal_name: Acme Corporation\n' in wide, True)
    check('fragment with frontmatter', run('{{include: part.lgd}}', part='---\ntitle: P\n---\n\n{{party: acme}}\n')[0],
          'an included or attached file has frontmatter of its own')
    done = run('{{party: acme}}\n')[2]['main.lgd']
    check('a converted document stays', migrate.convert(done)[0], done)
    check('a file that cannot be read', migrate.plan(['/nowhere/x.lgd'])['/nowhere/x.lgd'],
          'there is no file /nowhere/x.lgd')
    files = run('{{include: part.lgd}}', part='{{party: acme}} pays the {{side: buyers}}.\n')[2]
    check('fragment', files['part.lgd'], '{{party: acme, label=Acme}} pays the Buyers.\n')
    second = FRONT % ('', 'Seller', 'ACME') + '{{include: part.lgd}}\n'
    check('a shared fragment with different names', run('{{include: part.lgd}}', part='{{party: acme}}\n', two=second)[0]
          .split('/')[-1], 'part.lgd is shared by documents in which it needs different text')
    source = (FRONT % ('', 'Seller', 'Acme') + '{{party: acme}}\n').replace('\n', '\r\n')
    check('CRLF', migrate.convert('\ufeff' + source)[0].count('\r\n'), source.count('\r\n') - 4)
    checks = run('{{include: part.lgd}}\n\nMore text.\n\n{{include: part.lgd}}', part='## A\n\n{{include: x.lgd}}\n')[1]
    check('included files', [c.split(': ', 1)[1].split(';')[0][:50] for c in checks if '.lgd:' in c],
          ['the text after this include belongs to the last se', 'the file is used twice in the document',
           'an included or attached file cannot include anothe'])
    for include in ('{{include:}}', '{{include: x=1}}', '{{include: scan.pdf}}', '{{include: missing.lgd}}'):
        body = '{{include: part.lgd}}\n\n' + include
        checks = [c.split(os.sep)[-1] for c in run(body, part='# A\n')[1]]
        missing = [f'{include[11:-2]} cannot be read, so its headings are not checked'] if '.' in include else []
        check('included files: ' + include, [c.split(': ', 1)[1] for c in checks if 'part.lgd:1' in c or 'cannot' in c],
              ['the heading has the wrong level for the place where the file is included or attached'] + missing)
    front = '''---
title: Notice
document_type: unilateral_act
sides:
  - name: addressee
    parties:
      - type: legal_entity
        name: beta
        legal_name: Beta
  - name: issuer
    label: Issuer
    parties:
      - name: acme
        legal_name: Acme
---
'''
    check('an act', migrate.convert(front)[0], '''---
title: Notice
parties:
  - type: legal_entity
    id: beta
    side: Addressee
    signs: false
    legal_name: Beta
  - id: acme
    side: Issuer
    legal_name: Acme
---
''')
    values(check)
    markdown(check)
    not_allowed(check)
    text, notes, _ = run('Rent.\n\n## Fees\n\nA.\n\n# Costs\n\n## Fees <!-- yearly -->\n\nSee {{ref: fees}} and {{ref: fees-2}}.', label='~')
    check('headings with the same text', [line for line in text.split('\n') if line.startswith('## ')],
          ['## Fees {#fees}', '## Fees {#fees-2} <!-- yearly -->'])
    text, found, _ = run('Rent.\n\n# Fees\n\nFees\n----\n\n# Fees\n\nSee {{ref: fees-2}}.')
    check('an underlined heading counts', ('{#' in text, [n.split(', so')[-1] for n in found if 'fees-2' in n]),
          (False, [' fees-2 may no longer be the identifier of one; write it by hand at the heading that is meant, unless the headings '
           'exclude each other']))
    text, found, _ = run('Rent.\n\n# Fees\n\n# Fees\n\n# Fees 2\n\nSee {{ref: fees-2}} and {{ref: fees-2-2}}.')
    check('an identifier that looks like an old one', [line for line in text.split('\n') if line.startswith('#')],
          ['# Fees', '# Fees {#fees-2}', '# Fees 2 {#fees-2-2}'])
    check('no label', [note for note in notes if 'short name' in note], [])
    check('part of a year', run('{{duration: 1.5, unit=Y}}')[0], '{{duration: 1.5, unit=Y}}')
    once = migrate.convert(front)[0]
    check('a second run changes nothing', migrate.convert(once)[0], once)
    print('test_migrate:', 'OK' if not check.failed else f'{check.failed} failed')
    return 1 if check.failed else 0


if __name__ == '__main__':
    sys.exit(main())
