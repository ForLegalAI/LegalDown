#!/usr/bin/env python3
"""A small reader for LegalDown, written from the specification alone.

fixtures/verify.py checks the form of the fixtures, not whether a document really draws the diagnostic that
its fixture expects. The released validator follows the last released version. This reader fills the gap while
the specification changes: it reads a document with its included and attached files (§11.4, phases 1 to 5) and
checks the rules in RULES. It is not a validator. It knows few rules and opens no earlier document or translation.

    pip install markdown-it-py pyyaml
    python tools/reader.py              check all fixtures, examples, and samples
    python tools/reader.py FILE...      print what the reader finds in a file
"""
import glob
import html
import json
import os
import re
import sys
import tempfile
import unicodedata

import yaml
from markdown_it import MarkdownIt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RULES = {'anchor-autogen-collision', 'anchor-duplicate', 'anchor-format', 'attach-undeclared',
         'attachment-number-mismatch', 'choose-invalid', 'code-indented', 'code-unclosed', 'directive-malformed',
         'directive-unknown',
         'directive-unknown-param', 'duration-invalid-unit', 'duration-invalid-value', 'fragment-has-frontmatter',
         'fragment-heading-level', 'fragment-repeated', 'heading-hardcoded-number', 'heading-skip', 'heading-underlined', 'include-nested',
         'include-text-after', 'insertion-boundary',
         'label-invalid', 'metadata-form-invalid', 'money-amount-ambiguous', 'money-invalid-amount',
         'money-missing-currency', 'money-unknown-currency', 'old-syntax', 'party-id-duplicate', 'party-id-format',
         'party-type-invalid', 'party-unknown', 'placeholder-in-structural-field', 'placeholder-unknown-currency', 'ref-broken', 'ref-targets-attachment',
         'term-undefined', 'text-invalid'}
# The rules that are also checked in a template, for its main file.
IN_TEMPLATE = {'choose-invalid', 'code-indented', 'code-unclosed', 'directive-malformed', 'directive-unknown',
               'directive-unknown-param', 'heading-underlined', 'insertion-boundary', 'label-invalid', 'text-invalid'}
PARAMS = {'ref': set(), 'def': set(), 'term': {'label'}, 'date': set(), 'money': set(), 'party': {'label'},
          'duration': set(), 'text': set(), 'placeholder': {'type', 'currency', 'unit'}, 'include': set(),
          'attach': {'label'}, 'choose': None}         # None: any parameter
NUMBER = re.compile(r'(?:0|[1-9][0-9]*)(?:\.[0-9]+)?')
UNITS = {'S': 'seconds', 'MIN': 'minutes', 'H': 'hours', 'D': 'days', 'W': 'weeks', 'MO': 'months', 'Y': 'years'}
WORDS = {word for unit in UNITS.values() for word in (unit, unit[:-1])}
CURRENCIES = set('''AED AFN ALL AMD AOA ARS AUD AWG AZN BAM BBD BDT BHD BIF BMD BND BOB BRL BSD BTN BWP BYN BZD CAD CDF
    CHF CLP CNY COP CRC CUP CVE CZK DJF DKK DOP DZD EGP ERN ETB EUR FJD FKP GBP GEL GHS GIP GMD GNF GTQ GYD HKD HNL HTG
    HUF IDR ILS INR IQD IRR ISK JMD JOD JPY KES KGS KHR KMF KPW KRW KWD KYD KZT LAK LBP LKR LRD LSL LYD MAD MDL MGA MKD
    MMK MNT MOP MRU MUR MVR MWK MXN MYR MZN NAD NGN NIO NOK NPR NZD OMR PAB PEN PGK PHP PKR PLN PYG QAR RON RSD RUB RWF
    SAR SBD SCR SDG SEK SGD SHP SLE SOS SRD SSP STN SVC SYP SZL THB TJS TMT TND TOP TRY TTD TWD TZS UAH UGX USD UYU UZS
    VED VES VND VUV WST XAF XCD XOF XPF YER ZAR ZMW ZWG
    BOV CHE CHW CLF COU MXV USN UYI UYW XAD XAG XAU XBA XBB XBC XBD XCG XDR XPD XPT XSU XUA'''.split())      # §10.3; keep it up to date with ISO 4217
THREE_DECIMALS = set('''BHD IQD JOD KWD LYD OMR TND CLF UYW
    XAG XAU XBA XBB XBC XBD XDR XPD XPT XSU XUA'''.split())             # or more, or no minor unit
OWN_NUMBER = re.compile(r'(?:[0-9]+[.)]|[0-9]+(?:\.[0-9]+)+[.)]?|[IVXLCDM]+[.)]|[A-Z][.)])(?:\s|\Z)'
                        r'|(?:(?i:article|section|clause|part|chapter)\s+|§\s*)(?:[0-9]+[a-z]?|[IVXLCDM]+)(?![^\W_])')      # §4.2
LISTS = {'parties', 'representatives', 'attachments'}
MAPS = {'amends', 'translations', 'questions'}
FIELDS = LISTS | MAPS | set('legaldown title subtitle language authoritative'.split())
# Places in frontmatter that hold no placeholder (§3.10); `*` is an entry of a list or any key.
NO_BLANK = {('legaldown',), ('language',), ('authoritative',), ('translations', '*'), ('amends', 'file'),
            *((name,) for name in LISTS | MAPS), ('parties', '*'), ('attachments', '*'), ('parties', '*', 'representatives'),
            ('parties', '*', 'representatives', '*'), ('parties', '*', 'id'), ('parties', '*', 'type'), ('parties', '*', 'signs'),
            ('attachments', '*', 'id'), ('attachments', '*', 'when'), ('attachments', '*', 'file')}
# Not decided when a file is read on its own: two alternatives may share an identifier, and other documents may define a term.
UNDECIDED = {'questions': {'anchor-duplicate', 'anchor-autogen-collision'}, 'amends': {'term-undefined'}}
LEGALDOWN = ('.lgd', '.legaldown', '.legal.md')
SAMPLES = ('README.md', 'llm/legaldown-spec-llm.md')       # their code blocks with frontmatter are documents
PARTY = set('id legal_name side signs type address identification_number date_of_birth representatives'.split())
ID = re.compile(r'[a-z][a-z0-9-]*\Z')
OPEN = re.compile(r'\{\{([a-z]+):')
BLANK = re.compile(r'\{\{(?:placeholder|choose):')
REFUSED = re.compile('[`<>{}|\x00-\x1f\x7f-\x9f\u2028\u2029\ud800-\udfff\ufffe\uffff]')      # in a text answer, a text default, and a phrase (§T7.1)
PARAM = re.compile(r'([a-z][a-z0-9-]*)=')
MARKER = re.compile(r'(?<!\\)\{(#[^{}]*|when=[^{}]*)\}\Z')
ATTRIBUTE = re.compile(r'(#)[a-z][a-z0-9-]*\Z|(when=)!?[a-z][a-z0-9-]*(?::[a-z][a-z0-9-]*)?\Z')
HTML = re.compile(r'''<!-->|<!--->|<!--.*?-->|<\?.*?\?>|<![A-Za-z][^>]*>|<!\[CDATA\[.*?\]\]>      # comment and others
    |<[A-Za-z][A-Za-z0-9-]*(?:\s+[A-Za-z_:][\w:.-]*(?:\s*=\s*(?:[^\s"'=<>`]+|'[^']*'|"[^"]*"))?)*\s*/?>   # opening tag
    |</[A-Za-z][A-Za-z0-9-]*\s*>|<[A-Za-z][A-Za-z0-9+.-]{1,31}:[^\s<>]*>|<[\w.+-]+@[\w.-]+>''', re.S | re.X | re.A)
MD = MarkdownIt('commonmark').enable('table')


def table_rule(state, start, end, silent, usual=MD.block.ruler.__rules__[MD.block.ruler.__find__('table')].fn):
    """A table only where its first two lines each hold a `|` (§9.1), and the first begins no other block."""
    rules = {rule.name: rule.fn for rule in MD.block.ruler.__rules__}
    if any(rules[name](state, start, end, True) for name in ('fence', 'blockquote', 'hr', 'list', 'heading', 'html_block')):
        return False
    return start + 2 <= end and all(re.search(r'(?<!\\)\|', state.src[state.bMarks[n]:state.eMarks[n]])
                                    for n in (start, start + 1)) and usual(state, start, end, silent)


def fence_rule(state, start, end, silent, usual=MD.block.ruler.__rules__[MD.block.ruler.__find__('fence')].fn):
    """Remembers whether a code block has a closing line (§8.7)."""
    if not usual(state, start, end, silent):
        return False
    if not silent:
        token = state.tokens[-1]
        last = token.map[1] - 1
        token.meta['closed'] = last > start and state.sCount[last] - state.blkIndent < 4 and bool(re.fullmatch(
            re.escape(token.markup) + re.escape(token.markup[0]) + r'*[ \t]*',
            state.src[state.bMarks[last] + state.tShift[last]:state.eMarks[last]]))
    return True


MD.block.ruler.at('table', table_rule, {'alt': ['paragraph', 'reference']})
MD.block.ruler.at('fence', fence_rule, {'alt': ['paragraph', 'reference', 'blockquote', 'list']})
LETTERS = {'ß': 'ss', 'ẞ': 'ss', 'æ': 'ae', 'Æ': 'ae', 'œ': 'oe', 'Œ': 'oe', 'ø': 'o', 'Ø': 'o', 'đ': 'd', 'Đ': 'd',
           'ð': 'd', 'Ð': 'd', 'þ': 'th', 'Þ': 'th', 'ł': 'l', 'Ł': 'l', 'ħ': 'h', 'Ħ': 'h', 'ı': 'i'}


def target(text, start):
    """The end of the address and title of a link or image that begin at `start`, None where there are none."""
    def space(i):
        return re.compile(r'[ \t\n]*').match(text, i).end()

    if not text.startswith('(', start):
        return None
    address = MD.helpers.parseLinkDestination(text, space(start + 1), len(text))
    end = address.pos if address.ok else space(start + 1)
    if space(end) > end and address.ok:
        title = MD.helpers.parseLinkTitle(text, space(end), len(text))
        end = title.pos if title.ok else end
    return space(end) + 1 if text.startswith(')', space(end)) else None


def slug(text):
    """The automatic identifier of a text (§5.3)."""
    text = ''.join(c for c in unicodedata.normalize('NFKD', text) if unicodedata.category(c) != 'Mn')
    text = ''.join(LETTERS.get(c, c) for c in text).encode('ascii', 'ignore').decode().lower()
    text = re.sub(r'[^a-z0-9-]', '', re.sub(r'[ \t_]', '-', text))
    text = re.sub('-+', '-', text).strip('-')[:64].rstrip('-') or 'section'
    return text if text[0].isalpha() else 'section-' + text


class Directive:
    """One directive: name, positional value (or None), params, and whether it is malformed."""

    def __init__(self, text, start, name, limit):
        self.name, self.start, self.value, self.params = name, start, None, {}
        self.malformed = self.repeated = False
        i, first = start + len(name) + 3, True
        while True:
            while i < limit and text[i] in ' \t':
                i += 1
            if first and text.startswith('}}', i):
                break
            key = PARAM.match(text, i, limit)
            if key:
                i = key.end()
            if text.startswith('"', i):
                quoted = re.compile(r'"((?:[^"\\\n]|\\.)*)"[ \t]*(?=,|\}\})').match(text, i, limit)
                if not quoted:
                    return self.fail(limit)
                value, i = re.sub(r'\\(["\\])', r'\1', quoted[1]), quoted.end()
            else:
                plain = re.compile(r'(?:(?!\}\})[^,\n])*').match(text, i, limit)
                value, i = plain[0].strip(' \t'), plain.end()
                if not value and not key:
                    return self.fail(limit)
            if key:
                self.malformed |= not value and text[key.end():key.end() + 1] != '"'
                self.repeated |= key[1] in self.params
                self.params[key[1]] = value
            else:
                self.malformed |= not first
                self.value = value
            first = False
            if text.startswith(',', i):
                i += 1
            elif text.startswith('}}', i):
                break
            else:
                return self.fail(limit)
        self.end = i + 2

    def fail(self, limit):
        self.malformed, self.end = True, limit


def read_marker(text):
    """The marker that ends a text (§5.2, §T3): (its length, identifier or None, whether it is badly formed).

    None where the text ends with no marker, or with marker syntax that is only literal text."""
    marker = MARKER.search(text)
    before = marker and text[:marker.start()].rstrip()
    if not before or MARKER.search(before):
        return None
    kinds = [ATTRIBUTE.match(a) for a in marker[1].split()]
    if all(kinds) and len({k[1] or k[2] for k in kinds}) == len(kinds):
        return len(marker[0]), next((k[0][1:] for k in kinds if k[1]), None), False
    if marker[1].count('#') == 1 and not re.search(r'\bwhen\s*[=:]', marker[1], re.I):
        return len(marker[0]), None, True
    return None


def scan(text, misplaced=None):
    """Phases 4 and 5 for one heading, paragraph, or cell: (ordinary text, directives, marker).

    Everything that is not ordinary text is blanked, so that positions stay the same. The list `misplaced` receives
    the positions of blanks and choices that stand where §10.7 and §T5 do not allow them."""
    misplaced = [] if misplaced is None else misplaced
    plain, found, brackets, i = list(text), [], 0, 0

    def blank(a, b):
        plain[a:b] = [c if c == '\n' else '\0' for c in text[a:b]]

    while i < len(text):
        end = i + 1
        if text[i] == '\\':
            end = i + 2
            blank(i, end)
        elif text[i] == '`':
            ticks = re.compile('`+').match(text, i)[0]
            close = re.compile(r'(?<!`)%s(?!`)' % ticks).search(text, i + len(ticks))
            end = close.end() if close else i + len(ticks)
            if close:
                blank(i, end)
        elif text[i] == '<' and HTML.match(text, i):
            end = HTML.match(text, i).end()
            comment = text.startswith('<!--', i)
            blank(i, end)
            if comment:
                plain[i:end] = [c if c == '\n' else ' ' for c in text[i:end]]
            else:
                misplaced += [m.start() for m in BLANK.finditer(text, i, end)]
        elif text[i] == '[':
            brackets += 1
        elif text[i] == ']' and brackets:
            brackets -= 1
            if target(text, end):
                misplaced += [m.start() for m in BLANK.finditer(text, end, target(text, end))]
                end = target(text, end)
                blank(i + 1, end)
        elif OPEN.match(text, i):
            limit = text.find('\n', i) if '\n' in text[i:] else len(text)
            last = re.search(r'(?<!\\)\{(?:#[^{}]*|when=[^{}]*)\}\s*\Z', text)
            if last and i < last.start() < limit:
                limit = last.start()
            directive = Directive(text, i, OPEN.match(text, i)[1], limit)
            found.append(directive)
            end = directive.end
            blank(i, end)
        i = end
    left = ''.join(plain).rstrip()
    marker = read_marker(left)
    unfinished = re.search(r'\]\(|<[A-Za-z/]', ''.join(plain))
    misplaced += [d.start for d in found if d.name in ('placeholder', 'choose') and unfinished and unfinished.start() < d.start]
    return left, found, marker


def amount(value):
    """(number, what follows it or None) of an amount or a period; (None, None) when it does not begin with a number."""
    match = NUMBER.match(value)
    if not match or match.end() < len(value) and value[match.end()] not in ' \t':
        return None, None
    return match[0], value[match.end():].lstrip(' \t') if match.end() < len(value) else None


def contains_number(text, number):
    """Whether a title or label contains the number of the attachment (§3.9)."""
    def free(c):
        return not (c.isdecimal() or c.isascii() and c.isalpha())
    return any(free(text[max(m.start() - 1, 0):m.start()]) and free(text[m.end():m.end() + 1])
               for m in re.finditer(re.escape(number), text))


class Document:
    """One file. `above` is the level of the heading above a fragment, None for a main file."""

    def __init__(self, path, name=None, above=None):
        self.path, self.name, self.above = path, name, above
        with open(path, encoding='utf-8') as f:
            source = f.read().lstrip('\ufeff')
        front = re.match(r'---[ \t]*\n(.*?)^---[ \t]*(?:\n|\Z)', source, re.S | re.M)
        self.meta, self.root, self.first = {}, None, 1
        if front:
            self.first = source[:front.end()].count('\n') + 1
            try:
                self.meta = yaml.load(front[1], yaml.BaseLoader) or {}
                self.meta = self.meta if isinstance(self.meta, dict) else None
                self.root = yaml.compose(front[1], yaml.BaseLoader)
                if any(getattr(e, 'anchor', None) or getattr(e, 'tag', None) for e in yaml.parse(front[1])):
                    self.meta = None                   # an anchor, alias, or tag (§3.1)
            except yaml.YAMLError:
                self.meta = None
            source = source[front.end():]
        elif re.match(r'---[ \t]*\n', source):
            self.meta = None                           # no closing line
        self.has_front = bool(front) or bool(re.match(r'---[ \t]*(?:\n|\Z)', source))
        self.with_blank = set()                        # nodes of the frontmatter that hold a placeholder
        self.diagnostics, self.directives = [], []     # (directive, (file, line))
        if front:
            for n, line in enumerate(front[1].split('\n'), 2):
                if '{{choose:' in re.split(r'(?:^|\s)#', line)[0]:
                    self.report('choose-invalid', n)
        self.headings, self.anchors = [], []           # (level, id or None, text, (file, line)), (id, (file, line))
        self.blocks = []                               # ('heading', level), ('include', path, line, number), ('text',)
        self.read(MD.parse(source), source.split('\n'))

    def report(self, rule, line, level='error'):
        self.diagnostics.append((rule, level) + (line if isinstance(line, tuple) else (self.name, line)))

    def read(self, tokens, lines):
        stack, paragraphs, note = [], {}, None
        for n, token in enumerate(tokens):
            if token.type == 'heading_open' and token.markup in '=-':        # a paragraph and a rule (§4.1)
                self.report('heading-underlined', token.map[1] - 1 + self.first)
                token.type, tokens[n + 2].type = 'paragraph_open', 'paragraph_close'
            elif token.type == 'code_block':
                self.report('code-indented', token.map[0] + self.first)
            elif token.type == 'html_block':
                shown = re.sub(r'<!--.*?-->', lambda m: re.sub('[^\n]', ' ', m[0]), token.content, flags=re.S)
                for m in BLANK.finditer(shown):
                    self.report('insertion-boundary', token.map[0] + self.first + shown.count('\n', 0, m.start()))
            elif token.type == 'fence' and not token.meta['closed']:
                self.report('code-unclosed', token.map[0] + self.first)
            if token.nesting == 1:
                stack.append(token)
                if token.type == 'list_item_open':
                    paragraphs[id(token)] = 0
            elif token.nesting == -1:
                stack.pop()
            if token.type == 'inline' and [t.type for t in stack] == ['blockquote_open', 'paragraph_open'] \
                    and re.match(r'\[!drafting\]', token.content, re.I):
                note = stack[0]
            if token.type in ('fence', 'code_block') and not (stack and stack[0] is note) \
                    or token.type == 'html_block' and re.sub(r'<!--.*?-->', '', token.content, flags=re.S).strip():
                self.blocks.append(('text', token.map))
            if token.type != 'inline':
                continue
            around = [t.type for t in stack]
            block, line = around[-1], (token.map or stack[-1].map or stack[-2].map)[0] + self.first
            misplaced = []
            left, found, marker = scan(token.content, misplaced)
            if block == 'paragraph_open' and found and not (left[:-marker[0]] if marker else left).replace('\0', '').strip() \
                    and all(d.name == 'choose' and any(not v.strip(' ') for v in d.params.values()) for d in found):
                misplaced.append(found[0].start)               # the paragraph can be empty
            for start in misplaced if block != 'heading_open' else ():
                self.report('insertion-boundary', line + token.content.count('\n', 0, start))
            left = left.replace('\0', '').strip()
            alone = len(found) == 1 and found[0].name == 'include' and not found[0].malformed and len(stack) == 1 \
                and found[0].value and (not left or re.fullmatch(r'\{when=[^{}]*\}', left))
            if block == 'heading_open' and len(stack) == 1:
                self.blocks.append(('heading', int(stack[-1].tag[1]), line))
            elif alone:
                self.blocks.append(('include', found[0].value, line, len(self.headings)))
            elif stack[0] is not note and (left or found):
                self.blocks.append(('text', stack[0].map))
            for d in found:
                d.nameless = d.name == 'def' and not d.value and re.search(
                    r'["“„”«»][^"“„”«»]*\{\{(?:placeholder|choose):[^"“„”«»]*["“”«»][*_ \t]*\Z', token.content[:d.start])      # §7.2
                self.directive(d, line + token.content.count('\n', 0, d.start), block == 'heading_open')
            identifier = None
            holders = [t for t in stack if t.type == 'list_item_open']
            place = block == 'heading_open' or block == 'paragraph_open' and (self.headings or self.above) \
                and 'blockquote_open' not in around
            if place and block == 'paragraph_open' and holders:
                paragraphs[id(holders[-1])] += 1
                place = paragraphs[id(holders[-1])] == 1
            if marker and place:
                identifier, last = marker[1], line + token.content.rstrip().count('\n')
                if marker[2]:
                    self.report('anchor-format', last)
                elif identifier and block != 'heading_open':
                    self.anchors.append((identifier, (self.name, last)))
            if block == 'heading_open' and len(stack) == 1:
                self.headings.append((int(stack[-1].tag[1]), identifier, self.heading_text(token.content, marker),
                                      (self.name, line)))

    @staticmethod
    def heading_text(content, marker):
        text = re.sub(r'<!--.*?-->', '', content, flags=re.S).rstrip()
        return (text[:-marker[0]] if marker else text).strip().replace('\n', ' ')

    def directive(self, d, line, heading):
        if heading:
            return
        if d.repeated or d.malformed:
            self.report('directive-malformed', line)
        elif d.name not in PARAMS:
            self.report('directive-unknown', line)
        elif d.name == 'def' and d.value and not ID.match(d.value):
            self.report('anchor-format', line)
        else:
            self.directives.append((d, (self.name, line)))
            self.value(d, line)

    def value(self, d, line):
        """Values (§10) and parameters."""
        known, value = PARAMS[d.name], d.value or ''
        old = {'money': {'currency'}, 'duration': {'unit'}}.get(d.name, set()) & set(d.params)
        kind = d.params.get('type')
        typed = {'money': {'currency'}, 'duration': {'unit'}}
        if known is not None and set(d.params) - known - old \
                or d.name == 'placeholder' and any(p in d.params and kind and p not in typed.get(kind, ()) for p in
                                                   ('currency', 'unit')):
            self.report('directive-unknown-param', line, 'warning')
        if known and 'label' in known and 'label' in d.params and (not d.params['label'] or OPEN.search(d.params['label'])):
            self.report('label-invalid', line)
        if d.name == 'text' and (d.value is None or OPEN.search(value)):
            self.report('text-invalid', line)
        if d.name == 'choose' and (not self.answers(d.value) or self.answers(d.value) != set(d.params)
                                   or any(REFUSED.search(v) for v in d.params.values())):
            self.report('choose-invalid', line)
        if d.name == 'placeholder' and kind in (None, 'duration') and 'unit' in d.params \
                and d.params['unit'] not in WORDS:
            self.report('old-syntax' if d.params['unit'] in UNITS else 'duration-invalid-unit', line)
        if d.name == 'placeholder' and kind in (None, 'money') and 'currency' in d.params:
            code = d.params['currency'] or ''
            if code not in CURRENCIES:
                self.report('placeholder-unknown-currency', line,
                            'warning' if re.fullmatch('[A-Z]{3}', code) else 'error')
        if old:
            self.report('old-syntax', line)
        elif d.name == 'money':
            number, code = amount(value)
            if number and code is None:
                self.report('money-missing-currency', line)
            elif not number or not re.fullmatch('[A-Z]{3}', code):
                self.report('money-invalid-amount', line)
            elif code not in CURRENCIES:
                self.report('money-unknown-currency', line, 'warning')
            elif re.fullmatch(r'[1-9][0-9]{0,2}\.[0-9]{3}', number) and code not in THREE_DECIMALS:
                self.report('money-amount-ambiguous', line, 'warning')
        elif d.name == 'duration':
            number, unit = amount(value)
            if not number or not re.search('[1-9]', number):
                self.report('duration-invalid-value', line)
            elif unit not in WORDS:
                self.report('duration-invalid-unit', line)
            elif '.' in number and unit.rstrip('s') in ('month', 'year'):
                self.report('duration-invalid-value', line)

    def answers(self, question):
        """The possible answers to a decision question (§T2), empty for any other name."""
        questions = (self.meta or {}).get('questions')
        entry = questions.get(question) if isinstance(questions, dict) else None
        choices = entry.get('choices') if isinstance(entry, dict) else None
        return {'true', 'false'} if isinstance(entry, dict) and entry.get('type') == 'boolean' else \
            set(choices) if isinstance(choices, dict) else set()

    def metadata(self):
        """The form of the fields (§3.1), the parties (§16.6), and earlier forms (§16.13). Returns the party ids or None."""
        def line(node):
            return node.start_mark.line + 2

        def form(key, value, kind, known):
            if isinstance(value, yaml.ScalarNode) and value.style is None and value.value in ('', 'null', '~'):
                return None
            if key.value in known and not isinstance(value, kind):
                if id(value) not in self.with_blank:
                    self.report('metadata-form-invalid', line(key))
                return False
            return True

        def kind(name):
            return yaml.SequenceNode if name in LISTS else yaml.MappingNode if name in MAPS else yaml.ScalarNode

        if self.meta is not None:
            self.blanks(self.root)
        parties, readable = [], True
        for key, value in self.root.value if isinstance(self.root, yaml.MappingNode) else []:
            if key.value in ('sides', 'document_type'):
                self.report('old-syntax', line(key))
                readable &= key.value != 'sides' or 'parties' in (self.meta or {})
            fits = form(key, value, kind(key.value), FIELDS)
            if key.value == 'parties':
                readable = fits is not False
                parties = value.value if fits else []
            elif fits and key.value == 'translations':
                for k, v in value.value:
                    form(k, v, yaml.ScalarNode, {k.value})
        ids = []
        for party in parties:
            if not isinstance(party, yaml.MappingNode):
                if id(party) not in self.with_blank:
                    self.report('metadata-form-invalid', line(party))
                continue
            for key, value in party.value:
                fits = form(key, value, kind(key.value), PARTY)
                if key.value == 'label':
                    self.report('old-syntax', line(key))
                elif not fits or not isinstance(value, yaml.ScalarNode) or id(value) in self.with_blank or not value.value.strip():
                    continue
                elif key.value == 'signs' and value.value not in ('true', 'false'):
                    self.report('metadata-form-invalid', line(key))
                elif key.value == 'type' and value.value not in ('legal_entity', 'natural_person'):
                    self.report('party-type-invalid', line(key))
                elif key.value == 'id':
                    if not ID.match(value.value):
                        self.report('party-id-format', line(key))
                    if value.value in ids:
                        self.report('party-id-duplicate', line(key))
                    ids.append(value.value)
        return ids if readable and self.meta is not None else None

    def blanks(self, node, path=()):
        """Where a placeholder stands in frontmatter (§3.10), found in the source and not in the decoded value."""
        if isinstance(node, yaml.MappingNode):
            for key, value in node.value:
                self.blanks(key, None)
                star = path and path[0] == 'translations'
                self.blanks(value, None if path is None or path == () and key.value == 'questions' else
                            path + ('*' if star else key.value,))
        elif isinstance(node, yaml.SequenceNode):
            for value in node.value:
                self.blanks(value, None if path is None else path + ('*',))
        elif node:
            source = node.start_mark.buffer.rstrip('\0')[node.start_mark.pointer:node.end_mark.pointer]
            for match in re.finditer(r'\{\{placeholder:', source):
                self.with_blank.add(id(node))
                line = node.start_mark.line + 2 + source.count('\n', 0, match.start())
                ends = (source + '\n').index('\n', match.start())
                if path is None or path in NO_BLANK or node.style not in ('"', "'"):
                    self.report('placeholder-in-structural-field', line)
                elif Directive(source, match.start(), 'placeholder', ends).malformed:
                    self.report('directive-malformed', line)

    def own_levels(self):
        """The heading levels of this file (§4.1, §12.2)."""
        level = 0
        for n, (depth, _, text, line) in enumerate(self.headings):
            printed = html.unescape(re.sub(r'\\([!-/:-@\[-`{-~])', r'\1', text)).strip()
            if OWN_NUMBER.match(printed):
                self.report('heading-hardcoded-number', line, 'warning')
            if self.above is None:
                if depth > level + 1:
                    self.report('heading-skip', line)
            elif n == 0 and depth != self.above + 1 or n and depth < self.headings[0][0]:
                self.report('fragment-heading-level', line)
            elif n and depth > level + 1:
                self.report('heading-skip', line)
            level = depth

    def attachments(self):
        """(attachment, line of `file`, line of `number`) for each entry."""
        for key, value in self.root.value if isinstance(self.root, yaml.MappingNode) else []:
            if key.value == 'attachments' and isinstance(value, yaml.SequenceNode):
                for entry in value.value:
                    if isinstance(entry, yaml.MappingNode):
                        lines = {k.value: k.start_mark.line + 2 for k, _ in entry.value}
                        texts = {k.value: v.value for k, v in entry.value if isinstance(v, yaml.ScalarNode)
                                 and (v.style or v.value not in ('', 'null', '~'))}
                        texts['blank'] = any(id(v) in self.with_blank for k, v in entry.value if k.value in ('number', 'title'))
                        yield texts, lines.get('file'), lines.get('number')

    def join(self):
        """Read the included and attached files into this document (§12). `missing` names those that cannot be read."""
        used, parts, folder, self.missing = set(), [], os.path.dirname(self.path), []

        def part(name, line, above):
            path = os.path.normpath(os.path.join(folder, name))
            if path in used:
                self.report('fragment-repeated', line)
                return None
            used.add(path)
            try:
                if not name.endswith(LEGALDOWN):
                    raise OSError
                fragment = Document(path, os.path.relpath(path, folder), above)
            except (OSError, ValueError):               # ValueError: not UTF-8, or a NUL in the path
                self.missing.append(name)
                return None
            if fragment.has_front:
                fragment.report('fragment-has-frontmatter', 1)
            for d, place in fragment.directives:
                if d.name == 'include':
                    fragment.report('include-nested', place)
            fragment.own_levels()
            return fragment

        levels, sequence = [h[0] for h in self.headings], []
        for block in self.blocks:
            if block[0] == 'include':
                found = part(block[1], block[2], levels[block[3] - 1] if block[3] else 0)
                if found:
                    parts.append((block[3], found, block[2]))
                    sequence += [('file', block[2], found)] + found.blocks
            else:
                sequence.append(block)
        for n, block in enumerate(sequence):
            if block[0] == 'file' and block[2].headings:
                own = len(block[2].blocks)
                after = [b[0] for b in sequence[n + 1 + own:] if b[0] in ('heading', 'text')]
                if after and after[0] == 'text':
                    self.report('include-text-after', block[1], 'warning')
        for texts, line, _ in self.attachments():
            if texts.get('file', '').endswith(LEGALDOWN):
                found = part(texts['file'], line, 1)
                if found:
                    parts.append((len(self.headings), found, float('inf')))
        self.own_levels()
        for at, fragment, _ in reversed(parts):
            self.headings[at:at] = fragment.headings
        for _, fragment, _ in parts:
            self.anchors += fragment.anchors
            self.directives += fragment.directives
            self.diagnostics += fragment.diagnostics
        self.order = {f.name: (line, n) for n, (_, f, line) in enumerate(parts, 1)}

    def position(self, place):
        """The key of a place (file, line) in document order (§5.5)."""
        name, line = place
        return self.order[name] + (line,) if name else (line, 0, 0)

    def check(self):
        """Diagnostics for RULES, as (rule, level, file, line). `file` is None for the main file."""
        self.join()
        if self.missing:
            return None
        parties = self.metadata()
        attached = {}
        for texts, _, line in self.attachments():
            attached.setdefault(texts.get('id'), []).append(texts)
            number, title = texts.get('number', '').strip(), texts.get('title', '')
            if number and not texts['blank'] and not contains_number(title, number):
                self.report('attachment-number-mismatch', line, 'warning')
        taken, explicit = set(attached), [(i, line) for _, i, _, line in self.headings if i] + self.anchors
        for identifier, line in sorted(explicit, key=lambda x: self.position(x[1])):
            if identifier in taken and identifier not in attached:
                self.report('anchor-duplicate', line)
            taken.add(identifier)
        automatic = [(slug(text), line) for _, identifier, text, line in self.headings if not identifier]
        names = [name for name, _ in automatic]
        for name, line in automatic:
            if name in taken or names.count(name) > 1:
                self.report('anchor-autogen-collision', line, 'warning')
        taken |= {name for name in names if names.count(name) == 1 or 'questions' in (self.meta or {})}
        terms = {d.value for d, _ in self.directives if d.name == 'def' and d.value}
        for d, line in self.directives:
            if d.name == 'ref' and d.value in attached:
                self.report('ref-targets-attachment', line)
            elif d.name == 'ref' and d.value not in taken:
                self.report('ref-broken', line)
            elif d.name == 'party' and parties is not None and d.value not in parties:
                self.report('party-unknown', line)
            elif d.name == 'attach' and d.value not in attached:
                self.report('attach-undeclared', line)
            elif d.name == 'attach' and d.params.get('label'):
                numbers = [a.get('number', '').strip() for a in attached[d.value]]
                if any(n and '{{' not in n + d.params['label'] and not contains_number(d.params['label'], n)
                       for n in numbers):
                    self.report('attachment-number-mismatch', line, 'warning')
            elif d.name == 'term' and d.value not in terms and not any(
                    x.name == 'def' and not x.value and not x.nameless for x, _ in self.directives):
                self.report('term-undefined', line)
        return sorted(set(self.diagnostics), key=lambda x: (x[2] or '', x[3], x[0]))


def readable(document):
    """Whether the reader can judge the document: no earlier document, no translation, no template."""
    meta = document.meta
    return isinstance(meta, dict) and not {'amends', 'questions', 'translations'} & set(meta) \
        and not any(d.name == 'choose' for d, _ in document.directives)


def alone(document):
    """Diagnostics for a document that is read on its own, and the rules that cannot be decided then."""
    undecided = set().union(*(UNDECIDED[key] for key in set(UNDECIDED) & set(document.meta or {})))
    found = document.check()
    return None if found is None else [x for x in found if x[0] not in undecided], undecided


def samples(folder):
    """The complete sample documents in SAMPLES, each written to `folder` with a short file for every file it names."""
    for path in SAMPLES:
        with open(os.path.join(ROOT, path), encoding='utf-8') as f:
            blocks = re.findall(r'^```markdown\n(---\n.*?)^```', f.read(), re.M | re.S)
        if not blocks:
            raise SystemExit(f'{path}: there is no sample document')
        for number, text in enumerate(blocks, 1):
            place = os.path.join(folder, f'{os.path.basename(path)}-{number}')
            for name in re.findall(r'^ +file: (\S+)$|\{\{include: (\S+)\}\}', text, re.M):
                name = os.path.join(place, *filter(None, name))
                os.makedirs(os.path.dirname(name), exist_ok=True)
                with open(name, 'w', encoding='utf-8') as f:
                    f.write('Text.\n')
            os.makedirs(place, exist_ok=True)
            with open(os.path.join(place, 'sample.lgd'), 'w', encoding='utf-8') as f:
                f.write(text)
            yield os.path.join(place, 'sample.lgd'), f'{path}, sample {number}'


def main():
    if sys.argv[1:]:
        for path in sys.argv[1:]:
            if not os.path.isfile(path):
                print(f'{path}: there is no such file')
                continue
            document = Document(path)
            if document.meta is None:
                print(f'{path}: the frontmatter cannot be read (frontmatter-invalid-yaml)')
                continue
            found, undecided = alone(document)
            if found is None:
                print(f'{path}: an included or attached file cannot be read')
                continue
            for rule, level, name, line in found:
                print(f'{os.path.join(os.path.dirname(path), name) if name else path}:{line}: {level}: {rule}')
            print(f'{path}: {len(found) or "no"} problem{"s" * (len(found) != 1)} found by {len(RULES - undecided)} rules'
                  + (f'; not checked: {", ".join(sorted(undecided))}' if undecided else ''))
        return 0
    with tempfile.TemporaryDirectory() as folder:
        return compare(folder)


def compare(folder):
    """Compare the diagnostics of the fixtures with the expected ones. Examples and samples expect none."""
    wrong = checked = partly = skipped = 0
    seen = set()
    cases, names = [], dict(samples(folder))
    for path in sorted(glob.glob(os.path.join(ROOT, 'fixtures/*valid/**/*expected.json'), recursive=True)):
        with open(path, encoding='utf-8') as f:
            case = json.load(f)
        entry = os.path.join(os.path.dirname(path), case.get('entry') or os.path.basename(path)[:-13] + 'lgd')
        cases.append((entry, case))
    cases += [(p, None) for p in sorted(glob.glob(os.path.join(ROOT, 'examples/**/*.lgd'), recursive=True))]
    cases += [(p, None) for p in names]
    for entry, case in cases:
        shown = names.get(entry) or os.path.relpath(entry, ROOT)
        document, known = Document(entry), RULES
        template = isinstance(document.meta, dict) and 'questions' in document.meta
        if entry in names:
            found, undecided = alone(document)
            known = RULES - undecided
        elif template:
            found, known = [x for x in document.diagnostics if x[0] in IN_TEMPLATE], IN_TEMPLATE
        else:
            found = document.check() if readable(document) and (case is not None or document.meta) else None
        if found is None:
            skipped += 1
            continue
        checked, partly = checked + 1, partly + (known is IN_TEMPLATE)
        found, main_file = set(found), os.path.basename(entry)
        expected = {(d['rule'], d['level'], None if d.get('file') == main_file else d.get('file'), d.get('line'))
                    for d in case['diagnostics']} if case else set()
        if template:
            expected = {d for d in expected if d[0] in known and d[2] is None}
        seen |= {d[0] for d in expected}
        for rule, level, name, line in sorted(expected - found, key=str):
            if rule in known and not (line is None and any(f[0] == rule for f in found)):
                wrong += 1
                print(f'{shown}: {name or main_file}:{line}: {rule} is expected, not found')
        for rule, level, name, line in sorted(found - expected, key=str):
            if (rule, level, name, None) not in expected:
                wrong += 1
                print(f'{shown}: {name or main_file}:{line}: {rule} is found, not expected')
    print(f'{checked} documents checked against {len(RULES)} rules ({partly} templates against {len(IN_TEMPLATE)}), '
          f'{wrong} differences; {skipped} left out (amendments, translations, fragments, missing files)')
    if RULES - seen:
        print('no checked fixture expects:', ', '.join(sorted(RULES - seen)))
    return 1 if wrong else 0


if __name__ == '__main__':
    sys.exit(main())
