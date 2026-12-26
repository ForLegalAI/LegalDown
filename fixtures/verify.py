#!/usr/bin/env python3
"""Self-check for the LegalDown fixtures corpus.

This does NOT validate LegalDown documents — that is an implementation's job.
It checks that the corpus itself is well-formed and honest:

  * every fixture directory names a rule id defined in specification §16 or §T10
  * every expectation file has the required fields and legal values
  * every referenced file exists and every asserted line is in range and non-blank
  * coverage.json matches what is actually on disk
  * every section cited with § exists, and both documents of the specification have the same version and date
  * the reference for AI models stays short

Run from the repository root:  python fixtures/verify.py
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(ROOT)
LEVELS = {'error', 'warning', 'info'}
LLM_WORDS = 2500
CAPABILITIES = {'validate', 'render', 'assemble'}
ASSEMBLY_INPUTS = ('template.lgd', 'answers.yaml')
# Template constructs that must not survive assembly. Body patterns ignore escaped text
# (assembly escapes every inserted "{", so a literal "\{when=" in expected output is correct);
# the attachment "when:" entry is looked for in frontmatter only.
BODY_MARKERS = (
    ('a when= condition', re.compile(r'(?<!\\)\{[^{}\n]*\bwhen=')),
    ('a {{choose:}} directive', re.compile(r'(?<!\\)\{\{choose:')),
    ('a drafting note', re.compile(r'^[ \t]*>[ \t]*\[!drafting\]', re.I | re.M)),
)
FRONTMATTER_MARKERS = (
    ('a questions entry', re.compile(r'^questions:', re.M)),
    ('an attachment when entry', re.compile(r'^[ \t]+when:', re.M)),
)


LEGALDOWN_EXT = re.compile(r'\.(lgd|legaldown|legal\.md)$')


def attachment_files(frontmatter):
    """File paths of the entries in a block-style `attachments` list (quotes and comments allowed)."""
    files, inside = [], False
    for line in frontmatter.split('\n'):
        if re.match(r'^attachments:\s*(#.*)?$', line):
            inside = True
            continue
        if (inside and line.strip() and not line.startswith((' ', '\t', '-'))
                and not line.lstrip().startswith('#')):
            inside = False  # the next top-level key; a column-0 "- " item still belongs to the list
        if inside:
            m = re.match(r'^\s+(?:-\s+)?file:\s*(?:"([^"]*)"|\'([^\']*)\'|([^\s#][^#]*?))\s*(#.*)?$', line)
            if m:
                files.append(m.group(1) or m.group(2) or m.group(3))
    return files


def template_reads_files(text):
    """True when assembling the template reads other files (§T7.2, §17.1)."""
    front, body = '', text
    if text.startswith('---\n') and '\n---\n' in text[4:]:
        end = text.index('\n---\n', 4)
        front, body = text[4:end + 1], text[end + 5:]
    if re.search(r'\{\{include:', body) or re.search(r'^translations:', front, re.M):
        return True
    return any(LEGALDOWN_EXT.search(f) for f in attachment_files(front))


def read(*path):
    return open(os.path.join(REPO, *path), encoding='utf-8').read()


def spec_rule_ids():
    """The rule ids of §16 of the specification and of §T10 of LegalDown Templates, each with every row that defines it."""
    main, templates = read('spec', 'legaldown-spec.md'), read('spec', 'legaldown-templates.md')
    rows = main[main.index('## 16. Validation'):main.index('## 17. ')] + templates[templates.index('## T10. '):]
    return re.findall(r'^\| `([a-z0-9-]+)` \|', rows, re.M)


def check_sections():
    """Every cited section exists, the two documents of the specification belong together, and the reference is short."""
    problems = []
    documents = [read('spec', name) for name in ('legaldown-spec.md', 'legaldown-templates.md')]
    if len({tuple(text.split('\n')[1:4]) for text in documents}) > 1:
        problems.append('spec/: the two documents have different versions or revision dates')
    words = len(read('llm', 'legaldown-spec-llm.md').split())
    if words > LLM_WORDS:
        problems.append('llm/legaldown-spec-llm.md has %d words; at most %d are allowed' % (words, LLM_WORDS))
    sections = {s for text in documents for s in re.findall(r'^#{2,4} (T?\d+(?:\.\d+)*)', text, re.M)}
    files = ['README.md', 'CONTRIBUTING.md']
    for folder in ('spec', 'llm', 'examples', 'fixtures', 'tools'):
        for root, _, names in os.walk(os.path.join(REPO, folder)):
            files += [os.path.relpath(os.path.join(root, n), REPO) for n in names
                      if n.endswith(('.md', '.json', '.py', '.yaml')) or folder == 'examples' and n.endswith('.lgd')]
    for path in sorted(files):
        text = read(path)
        cited = re.findall(r'§(T?\d+(?:\.\d+)*)', text)
        cited += [s for field in re.findall(r'"spec":\s*"([T\d., ]+)"', text) for s in field.split(', ')]
        if path == os.path.join('examples', 'README.md'):          # the column "§" of the table of features
            cited += [s for cell in re.findall(r'^\|.*\| (T?\d[T\d., –]*) \|', text, re.M)
                      for s in re.split(r', |–', cell)]
        problems += ['%s: there is no section %s' % (path, s) for s in sorted(set(cited) - sections)]
    return problems


def needs(name, case, fields=('requires', 'files')):
    """What a case needs from an implementation (§17.1): a capability, and all files or, by default, one."""
    problems = ['%s: old field "%s"' % (name, key) for key in ('requires_level', 'requires_capability') if key in case]
    if 'requires' in fields and case.get('requires') not in CAPABILITIES:
        problems.append('%s: "requires" is %r, not one of %s' % (name, case.get('requires'), sorted(CAPABILITIES)))
    if case.get('files', 'all') != 'all':
        problems.append('%s: "files" can only be "all"' % name)
    return problems


def check():
    problems = check_sections()
    rows = spec_rule_ids()
    known = set(rows)
    problems += ['%s: defined in two rows' % rule for rule in known if rows.count(rule) > 1]
    if not known:
        return ['could not extract rule ids from the specification']

    covered = set()
    for rule in sorted(os.listdir(os.path.join(ROOT, 'invalid'))):
        d = os.path.join(ROOT, 'invalid', rule)
        if not os.path.isdir(d):
            continue
        covered.add(rule)
        if rule not in known:
            problems.append('%s: not a rule id defined in §16 or §T10' % rule)
        expectations = [f for f in os.listdir(d) if f.endswith('.json')]
        if not expectations:
            problems.append('%s: no expectation file' % rule)
        for name in expectations:
            exp = json.load(open(os.path.join(d, name), encoding='utf-8'))
            for key in ('diagnostics', 'exhaustive', 'requires'):
                if key not in exp:
                    problems.append('%s/%s: missing "%s"' % (rule, name, key))
            cap = exp.get('requires')
            problems += needs('%s/%s' % (rule, name), exp)
            config = exp.get('requires_config', {})
            if not isinstance(config, dict):
                problems.append('%s/%s: requires_config must be an object' % (rule, name))
                config = {}
            answers = config.get('answers')
            if cap == 'assemble' and not answers:
                problems.append('%s/%s: an assembly case must name its answers set in '
                                'requires_config.answers' % (rule, name))
            if answers and cap != 'assemble':
                problems.append('%s/%s: a case with an answers set must declare '
                                '"requires": "assemble"' % (rule, name))
            if answers and not os.path.exists(os.path.join(d, answers)):
                problems.append('%s/%s: answers set %s does not exist' % (rule, name, answers))
            if 'final' in config and config['final'] is not True:
                problems.append('%s/%s: requires_config.final must be true' % (rule, name))
            if not exp.get('diagnostics'):
                problems.append('%s/%s: no diagnostics asserted' % (rule, name))
            for diag in exp.get('diagnostics', []):
                if diag.get('level') not in LEVELS:
                    problems.append('%s/%s: level %r not in %s'
                                    % (rule, name, diag.get('level'), sorted(LEVELS)))
                if diag.get('rule') not in known:
                    problems.append('%s/%s: asserts unknown rule %r'
                                    % (rule, name, diag.get('rule')))
                target = diag.get('file') or exp.get('entry') or name.replace('.expected.json', '.lgd')
                path = os.path.join(d, target)
                if not os.path.exists(path):
                    problems.append('%s/%s: target %s does not exist' % (rule, name, target))
                    continue
                if 'line' in diag:
                    lines = open(path, encoding='utf-8').read().split('\n')
                    n = diag['line']
                    if not 1 <= n <= len(lines):
                        problems.append('%s/%s: line %d out of range in %s' % (rule, name, n, target))
                    elif not lines[n - 1].strip():
                        problems.append('%s/%s: line %d is blank in %s' % (rule, name, n, target))

    for name in sorted(os.listdir(os.path.join(ROOT, 'valid'))):
        if not name.endswith('.lgd'):
            continue
        exp_path = os.path.join(ROOT, 'valid', name.replace('.lgd', '.expected.json'))
        if not os.path.exists(exp_path):
            problems.append('valid/%s: no expectation file' % name)
            continue
        exp = json.load(open(exp_path, encoding='utf-8'))
        errors = [d for d in exp.get('diagnostics', []) if d.get('level') == 'error']
        if errors:
            problems.append('valid/%s: asserts Error-level diagnostics' % name)
        problems += needs('valid/' + name, exp)

    assembly = os.path.join(ROOT, 'assembly')
    for case in sorted(os.listdir(assembly)) if os.path.isdir(assembly) else []:
        d = os.path.join(assembly, case)
        if not os.path.isdir(d):
            continue
        for f in ASSEMBLY_INPUTS:
            if not os.path.exists(os.path.join(d, f)):
                problems.append('assembly/%s: missing %s' % (case, f))
        case_file = os.path.join(d, 'case.json')
        meta = {}
        if os.path.exists(case_file):
            meta = json.load(open(case_file, encoding='utf-8'))
            if not isinstance(meta, dict):
                problems.append('assembly/%s: case.json must be an object' % case)
                meta = {}
            problems += needs('assembly/%s: case.json' % case, meta, ('files',))
        # Output is either a single expected.lgd, or an expected/ tree holding every output file
        # (template.lgd plus fragments and LegalDown attachment files at their relative paths).
        single = os.path.join(d, 'expected.lgd')
        tree = os.path.join(d, 'expected')
        if os.path.isdir(tree):
            if os.path.exists(single):
                problems.append('assembly/%s: has both expected.lgd and expected/' % case)
            if not os.path.exists(os.path.join(tree, 'template.lgd')):
                problems.append('assembly/%s: expected/ has no template.lgd' % case)
            outputs = []
            for root, _, files in os.walk(tree):
                for f in files:
                    path = os.path.join(root, f)
                    rel = os.path.relpath(path, tree)
                    outputs.append((rel, path))
                    if rel != 'template.lgd' and not os.path.exists(os.path.join(d, rel)):
                        problems.append('assembly/%s: expected/%s has no input file %s'
                                        % (case, rel, rel))
        elif os.path.exists(single):
            outputs = [('template.lgd', single)]
        else:
            problems.append('assembly/%s: missing expected.lgd or expected/' % case)
            outputs = []
        template_path = os.path.join(d, 'template.lgd')
        if os.path.exists(template_path):
            source = open(template_path, encoding='utf-8').read()
            if template_reads_files(source) and meta.get('files') != 'all':
                problems.append('assembly/%s: the template has include fragments, LegalDown '
                                'attachment files, or translations, so case.json must set '
                                '"files": "all" (§17.1)' % case)
        for rel, path in sorted(outputs):
            text = open(path, encoding='utf-8').read()
            if text == '':
                continue  # an emptied file is written as zero bytes (§T7.2 step 7)
            front, body = '', text
            if text.startswith('---\n') and '\n---\n' in text[4:]:
                end = text.index('\n---\n', 4)
                front, body = text[4:end + 1], text[end + 5:]
            for label, pattern in BODY_MARKERS:
                if pattern.search(body):
                    problems.append('assembly/%s: %s still contains %s' % (case, rel, label))
            for label, pattern in FRONTMATTER_MARKERS:
                if pattern.search(front):
                    problems.append('assembly/%s: %s still contains %s' % (case, rel, label))
            if not text.endswith('\n') or text.endswith('\n\n'):
                problems.append('assembly/%s: %s must end with exactly one line break'
                                % (case, rel))

    manifest_path = os.path.join(ROOT, 'coverage.json')
    if os.path.exists(manifest_path):
        manifest = json.load(open(manifest_path, encoding='utf-8'))
        if set(manifest.get('covered', [])) != covered:
            problems.append('coverage.json "covered" does not match the directories on disk')
        if manifest.get('total_rules') != len(known):
            problems.append('coverage.json total_rules is %r, but §16 and §T10 define %d rule ids'
                            % (manifest.get('total_rules'), len(known)))
        claimed = covered | set(manifest.get('not_yet_covered', [])) \
            | set(manifest.get('not_mechanically_testable', {}))
        if claimed != known:
            missing = sorted(known - claimed)
            extra = sorted(claimed - known)
            if missing:
                problems.append('coverage.json omits rule ids: %s' % ', '.join(missing))
            if extra:
                problems.append('coverage.json lists unknown rule ids: %s' % ', '.join(extra))
    else:
        problems.append('coverage.json is missing')

    return problems


if __name__ == '__main__':
    found = check()
    if found:
        print('FAIL — %d problem(s):' % len(found))
        for p in found:
            print('  -', p)
        sys.exit(1)
    print('OK — corpus is self-consistent')
