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
        mains = [os.path.join(folder, n) for n in files if files[n].startswith('---')]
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


def main():
    same = lambda name, body, want, **more: check(name, run(body, **more)[0], want)
    same('names', '{{party: acme}} and {{party: beta}} and {{side: buyers}}.',
         '{{party: acme, label=Acme}} and {{party: beta}} and Buyers.')
    same('label on the directive', '{{party: acme, label=the Seller}} and {{side: sellers, label=Sellers}}',
         '{{party: acme, label=the Seller}} and Sellers')
    same('note', '{{party: acme, note=x}}', '{{party: acme, note=x, label=Acme}}')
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
          'the label "A|B" cannot be written in {{party: acme}}')
    check('unknown party', run('{{party: acmee}}')[0], '{{party: acmee}} names nobody')
    check('a folded side label', run('{{side: sellers}}', side='>-\n      The\n      Sellers')[0], 'The Sellers')
    checks = run('x', label='Supplier')[1]
    check('a short name nobody explains', [c.split(':')[0] for c in checks],
          ['the parties block no longer shows the short name "Supplier" of Acme Corporation'])
    check('comment', run('x', extra='document_type: contract # default\n', label='Seller')[1],
          ['comment removed from the frontmatter: # default'])
    files = run('{{include: part.lgd}}', part='{{party: acme}} pays the {{side: buyers}}.\n')[2]
    check('fragment', files['part.lgd'], '{{party: acme, label=Acme}} pays the Buyers.\n')
    second = FRONT % ('', 'Seller', 'ACME') + '{{include: part.lgd}}\n'
    check('a shared fragment with different names', run('{{include: part.lgd}}', part='{{party: acme}}\n', two=second)[0]
          .split('/')[-1], 'part.lgd is shared by documents in which it prints different names')
    source = (FRONT % ('', 'Seller', 'Acme') + '{{party: acme}}\n').replace('\n', '\r\n')
    check('CRLF', migrate.convert('\ufeff' + source)[0].count('\r\n'), source.count('\r\n') - 4)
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
    once = migrate.convert(front)[0]
    check('a second run changes nothing', migrate.convert(once)[0], once)
    print('test_migrate:', 'OK' if not check.failed else f'{check.failed} failed')
    return 1 if check.failed else 0


if __name__ == '__main__':
    sys.exit(main())
