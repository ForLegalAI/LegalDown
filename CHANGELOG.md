# Changelog

All notable changes to the LegalDown specification are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

LegalDown is in early draft. Until v1.0, breaking changes may occur between minor versions; each
will be recorded here with a migration note.

---

## [Unreleased]

### The released tools read version 0.3

`legaldown-validator` 0.7.0 and `legaldown-render` 0.11.0 follow version 0.3. The specification has not changed.

#### Changed

- **Overview of version 0.3, `README.md`, `examples/README.md`** They no longer advise waiting for the tools. They say what the renderer
  cannot do yet: insert included files.

#### Fixed

- **Fixture `valid/insertion-positions`** It held an image with a web address, which is the Error `path-not-relative` (§2.3). It holds a
  link in its place. Found with `legaldown-validator` 0.7.0.

---

## [0.3] — 2026-12-27

### Overview: what changes from version 0.2

This version says the same with fewer forms: one list of parties, one form for each value, and one place for each fact. It is a
breaking change.

**Update the tools too:** `legaldown-validator` reads version 0.3 from 0.7.0 on, and `legaldown-render` from 0.11.0 on. Earlier versions read
version 0.2 only. The renderer does not insert included files yet, so wait with a document that has them and that you must still print.

To convert a document:

1. Keep a copy, or commit it. The script changes the files in place.
2. Run `pip install markdown-it-py pyyaml` once. `python tools/migrate.py FILE` names the files that would change and what is left to
   you; `python tools/migrate.py --write FILE` changes them, with the included and attached files. Name answers files, and all documents
   that share an included file, in one call. The wording of the text stays. The field
   `legaldown` becomes `"0.3"`.
3. Compare the result with your copy, and decide what the lines marked `check:` name. Their line numbers are those of the old file.
4. `legaldown validate FILE` finds the new Errors. "Text that prints differently" names what draws no Error.

The entries after this overview are the full record, newest first. Each describes its own time, so an older one can name a
section, form, or rule that a newer one changed.

#### Forms that are written differently

| Version 0.2 | Now |
|---|---|
| `sides`, each with `parties`; `name` of a party | one list `parties`; `id` of a party |
| `label: Provider` of a party, then `{{party: acme}}` in the text | `{{party: acme}} (the "Provider" {{def: provider}})` once, then "the Provider" |
| `{{side: buyers}}` | a defined term: `(together, the "Buyers" {{def: buyers}})` |
| `document_type` | leave out; `signs: false` on every party that does not sign |
| `{{money: 12500, currency=USD}}` | `{{money: 12500 USD}}`, always with a currency and without leading zeros |
| `{{duration: 30, unit=D}}` | `{{duration: 30 days}}`; whole months and years only, so `18 months` for 1.5 years |
| `unit=MO` in a blank, and the other codes | `unit=months` |
| `{{field: INV-2026-0042, type=invoice-id}}`, `field_types` | ordinary text, or `{{text: 2*3*4 m}}` for text that Markdown would change |
| `note=` in a directive | a comment after it: `<!-- closing date -->` |
| `{{attach: pricing, label=Schedule B}}` | the same, or better `number: B` at the attachment and `Schedule {{attach: pricing}}`, which stays right |
| `amends.file` of a second or later amendment: the original agreement | the amendment before it, so that the terms it added are known. No tool reports this |
| answers as maps, such as `{amount: 500, currency: EUR}`; `yes` and `no` | `500 EUR`; `true` and `false` |
| `effective_date`, `governing_law`, `version`, `supersedes`, `adopted_by`, `adoption_date`, `tags` | a sentence in the text for whatever is to bind the parties; the fields are allowed and mean nothing |

Most of the earlier forms draw an Error, usually `old-syntax`, which names the new one. A leftover `note=` draws a Warning.
`field_types` and the seven fields draw nothing.

#### Text that is now an Error

Each of these used to be accepted, and most of them could change or lose text without notice.

| Topic | An Error now | Instead |
|---|---|---|
| Headings | text above a line of `-` or `=` (`heading-underlined`); formatting or a directive in a heading (`heading-not-plain`); a document whose first heading is not level 1, or a heading that continues a section of an included file (`heading-skip`) | `#` and plain text; an empty line before a rule |
| Code | indented text (`code-indented`), a block that is not closed (`code-unclosed`) | move the text to the left; close the block |
| Definitions | a term in single quotation marks, with nested marks of the same kind, with an odd number of double marks in it, or empty (`def-no-quoted-span`) | double marks around the term, another kind inside it |
| References | to one of several headings with the same text, or to a list item before the first heading (`ref-broken`); to a paragraph that the style does not number (`ref-not-enumerated`) | write the identifier at the heading, `# Fees {#fees-2}`; refer to the section |
| Identifiers | a badly formed one, also `{#Late Fees}` at the end of a heading, item, or paragraph (`anchor-format`) | small letters, digits, and hyphens |
| Amendments | in an amendment of a PDF, a `{{term:}}` without a `label` that the amendment does not define (`term-undefined`); a chain that returns to itself (`amends-cycle`) | define the term, or write it as text |
| Included and attached files | an `{{include:}}` in such a file (`include-nested`), beside other text (`include-not-alone`), a file used twice (`fragment-repeated`), headings of another level than the place requires (`fragment-heading-level`), and in attachments any breach of the rules for the body | one file per place, its first heading one level below the heading above it; `##` in an attachment |
| Links, tables, comments | `[label]: address` (`link-definition`); a row with more cells than the header (`table-excess-cells`); an unclosed comment, or text after one on a line that begins with it (`comment-malformed`) | `[text](address)`, or `\[`; `\|` in a cell; a comment on lines of its own |
| Files | a missing image (`image-file-missing`); a backslash or drive letter in a path (`path-not-relative`) | relative paths with `/` |
| Frontmatter | a block that is not closed or not a map, repeated keys, tags, anchors, or aliases (`frontmatter-invalid-yaml`); a field of the wrong form (`metadata-form-invalid`) or a missing one, such as `legal_name` of a party (`metadata-field-missing`); a placeholder without quotation marks (`placeholder-in-structural-field`) | begin a file with `***` where a rule is meant; quotation marks around placeholders |
| Directives | a directive in a `label`, or an empty one (`label-invalid`); a parameter without a value, as in `label=` (`directive-malformed`) | plain text; leave out what is empty |
| Translations | attachment ids or files that do not match (the `translation-…` rules) | the same attachments in each language |
| Conditions | `{when=…}` that has no effect: in the wrong place, mistyped, as a second marker, or after text without a letter; a conditional item in a list whose items begin in different columns (`condition-invalid`) | one marker at the end: `{#fee when=fixed}`; the same column for all items |
| Alternatives | a reference whose alternatives depend on two questions together, or of which one is an attachment and the other a section (`condition-reference-unsafe`) | one `choice` question, or different identifiers |
| Drafting notes | in a list or another block quote, or with a line without `>` (`drafting-note-invalid`) | above the list, with an empty line after it |
| Answers, defaults, and phrases | `` ` ``, `<`, `>`, `{`, `}`, `\|`, and tabs (`answer-invalid`, `question-invalid`, `choose-invalid`); a question answered twice | `Jan Novák, jan@example.com` instead of `Jan Novák <jan@example.com>` |
| Blanks | in raw HTML or a link address, or after an unfinished link or tag; a paragraph that only holds phrases which can be empty (`insertion-boundary`) | a condition on the paragraph |

#### Text that prints differently

- **The parties block is new.** Renderers should print the legal name, number, date of birth, address, and representatives of each
  party between the title and the text. Where the text states them too, use a style that leaves the block out.
- `effective_date` is printed only by a style that says so. The renderer of version 0.2 printed "Effective date: …" under the title. Nothing checks the seven fields
  in the last row above, so say in the text when the document takes effect, who adopted it, and what it replaces.
- `{{party:}}` prints the full legal name.
- The quotation marks around a term are printed where it is defined. A style template can leave them out.
- Numbering restarts in every attachment. A reference into one prints "Section 2 (Schedule A: Services)", so do not write the title
  beside it.
- Lists and headings in a block quote are reproduced as written, without numbers of their own. Move a list that is to be numbered out
  of the quote.
- Raw HTML, such as a blank written `<Client name>`, is printed as written instead of being left out. A link prints as text unless its
  address begins with `https:`, `http:`, `mailto:`, or `tel:`.
- Dates, amounts, and periods are always in the document's `language`, whatever the style says. An unknown currency code is printed.
- An attachment that is not a LegalDown file appears with its content or a page with its title. In version 0.2 it could be missing
  without notice; a style that leaves it out now draws a Warning.
- Under a style that is not the default: a list continues where the letters of its section stop, so 1(a)(i) and not 1(a)(a);
  numbered paragraphs in a section with subsections are (1), (2); and a list that something refers to always has letters.
- Placeholders work in nearly every frontmatter field (§3.10), and the final check reports those that are not filled.
- Assembly writes unusual answers as `{{text: "…"}}`, not with backslashes. A line whose only phrase is empty stays, as `{{text: ""}}`.
  Put an optional line of an address at the end of the line before it:
  `{{placeholder: company}}{{choose: department, true=", Legal Department", false=""}}`.

#### What was given up

These checks and features are gone without a replacement: a contract with only one side, circular definitions, terms used before their
definition, automatic recognition of terms, a `{{field:}}` of a kind that was not declared, the form of the dates and
of `supersedes` in frontmatter and the existence of the replaced file, included files that include others, and the mode that prints unknown
directives as written.

#### For tools

The levels Core, Rendering, and Full are replaced by the capabilities Validate, Render, and Assemble, each for one file or for all files
(§17.1). In the fixtures, `requires` and `files` take the place of `requires_level` and `requires_capability`.

- Every value in frontmatter is read as text (§3.1), the set of quotation marks for terms is fixed (§7.2), and Warnings are reported
  by default (§16.1).
- Failure markers (§13.5, §17.2): `[INVALID DIRECTIVE: …]`, `[INVALID TEXT: …]`, and `[NOT PROCESSED: …]` for references, terms,
  attachments, and images are new. `[UNKNOWN CURRENCY: …]`, `[INVALID DURATION UNIT: …]`, `[INVALID FIELD: …]`, `[INVALID PARTY: …]`,
  `[INVALID SIDE: …]`, and `[UNKNOWN SIDE: …]` are gone.

There are 115 rules instead of 116.

| | Rule ids |
|---|---|
| New, Error | `amends-cycle`, `code-indented`, `code-unclosed`, `comment-malformed`, `drafting-note-invalid`, `fragment-has-frontmatter`, `fragment-heading-level`, `fragment-repeated`, `heading-not-plain`, `heading-underlined`, `image-file-missing`, `include-nested`, `include-not-alone`, `label-invalid`, `link-definition`, `metadata-field-missing`, `metadata-form-invalid`, `old-syntax`, `party-id-duplicate`, `party-id-format`, `table-excess-cells`, `text-invalid` |
| New, Warning | `attachment-number-mismatch`, `check-not-performed`, `content-not-rendered`, `include-text-after`, `link-address-invalid`, `list-suspicious`, `money-amount-ambiguous`, `ref-ambiguous`, `translation-position-mismatch` |
| Continued under another id | `amend-term-undefined` → `term-undefined`; `include-anchor-duplicate`, `attachment-anchor-duplicate` → `anchor-duplicate`; `include-has-h1`, `attachment-has-h1` → `fragment-heading-level`; `include-heading-skip` → `heading-skip`, `fragment-heading-level`; `include-has-frontmatter`, `attachment-has-frontmatter` → `fragment-has-frontmatter`; `include-cycle` → `include-nested`; `party-name-duplicate` → `party-id-duplicate`; `party-name-malformed` → `party-unknown`; `side-party-name-format` → `party-id-format`, for parties; `def-single-quote-ambiguous` → `def-no-quoted-span`; `directive-duplicate-param` → `directive-malformed`; `note-invalid` → `label-invalid` |
| Removed | `definition-circular`, `definition-used-before-declaration`, `document-type-invalid`, `field-type-key-format`, `field-type-key-reserved`, `field-type-missing`, `field-type-undeclared`, `issuer-side-required`, `metadata-date-invalid`, `parties-minimum`, `side-name-duplicate`, `side-name-malformed`, `side-unknown`, `sides-absent`, `sides-minimum`, `supersedes-file-missing`, `supersedes-title-empty` |
| Warning, now Error | `money-missing-currency`, `ref-not-enumerated`, and `placeholder-unknown-currency` for a code that is not three capital letters |

Sections of version 0.2 that moved or hold something else now. All others keep their numbers; 5.8 and 16.13 are new.

| Version 0.2 | Now |
|---|---|
| 3.6 Rendering Rules | 10.4 and 2.2; 3.6 is about the parties block |
| 6.3 Reference Rendering | 13.3 |
| 7.4 Optional Automatic Term Recognition | removed |
| 9.2 Table Limitations | removed |
| 10.6 Custom Field Directive | removed; 10.6 is the `{{text:}}` directive |
| 10.8 Side Directive | removed |
| 12.3 Distinction from Attachments | 12.2, 12.4 |
| 13.4 Definition Resolution | 7.3; 13.4 is about values |
| 13.5 Field Spec Resolution | 10; 13.5 lists the failure markers |
| 14.3 Bilingual Validation | 14.2, 16.7 |
| Linked templates, in 14.2 and 14.3 | T9 |
| 15.1 to 15.8, for example 15.7.3 | T1 to T8, for example T7.3, in `spec/legaldown-templates.md` |
| 15.9 The Final Check | 16.12 |
| 16.12 Template Validation | T10; parts in 16.4 and 16.5 |
| 17.1 to 17.4, 17.6 (levels, assembly) | 17.1 |
| 17.5 Constructs Beyond the Claimed Level | 17.2 |
| 18.1 to 18.4 (examples) | `examples/` |

### Version number

- Both parts of the specification and the examples name version 0.3.
- **`tools/migrate.py`** It writes `legaldown: "0.3"` where a document names version 0.1 or 0.2.

### Four rules that tools could read differently

#### Changed

- **§4.2** An exact list says when a heading, as it is printed, begins with a number of its own: `1. Fees`, `1.1 Fees`, `B. Fees`, `§ 5a Fees`,
  and Article, Section, Clause, Part, or Chapter with a number, but not `2026 Budget` or `Phase 1`.
- **§10.3, §T7.1** The recognized currency codes are those of the current ISO 4217 list, funds and precious metals included. `XTS`, `XXX`,
  and withdrawn codes such as `HRK` are not recognized. A code without a minor unit draws no `money-amount-ambiguous`.
- **§11.2, §11.4** A directive ends at the first `}}` outside a quoted value, and `{{{ref: fees}}}` holds a directive between two
  ordinary braces, with one Warning.
- **§T6** A use inside a drafting note does not count for `def-unreferenced`, `attachment-unreferenced`, and `question-unused`.
- **§7.2** A definition whose term holds a blank declares nothing if its identifier is not written.
- **`tools/reader.py`** It checks `heading-hardcoded-number`, so it knows 39 rules.

#### Files touched

- `spec/legaldown-spec.md` §4.2, §7.2, §8.5, §10.3, §11.2, §11.4, §16.2, §16.4, §16.10; `spec/legaldown-templates.md` §T6, §T7.1, §T10
- `README.md`; `tools/reader.py`, `tools/migrate.py`, `tools/test_migrate.py`; new cases in `fixtures/invalid/heading-hardcoded-number`,
  `money-unknown-currency`, `brace-stray`, `attachment-unreferenced`, and `def-term-variable`

### Clearer wording and small corrections after the final review

#### Changed

- **Overview** It says when to convert a document and in which steps, and lists `amends.file` among the forms that are written differently.
- **§7.2, §T3** The cases of `def-no-quoted-span` and `condition-invalid` are lists. The rules are the same.
- **§8.6, §8.7, §12.2, §T4** Sentences that could be read in two ways. The rules are the same.
- **§1.2, `CONTRIBUTING.md`, `README.md`** The `number` of an attachment is written by the author, like the numbers in quoted text.
- **§7.2** A definition whose term holds a blank (`def-term-variable`) is still declared, if its identifier is written.
- **§T1.1** Assembly makes a draft, or a final document where every blank has an answer.
- **§T5** A `{{choose:}}` in a heading draws `heading-not-plain`, and only one in frontmatter draws `choose-invalid`.
- **Fixtures** `condition-invalid/after-signs` and `valid/chapters` had a list with one item, which draws a Warning that the case did not
  name.
  `assembly/removal` tests the empty line before `---`, which could otherwise make a heading.
- **`README.md`** What the numbers and the parties block print; how to write a schedule, and how to refer to a paragraph; the project
  status names what comes next.
- **`llm/legaldown-spec-llm.md`** HTML is printed as written, where a drafting note may stand, which grammatical forms are written as text,
  `date_of_birth`, whole months and years, and what to do where a phrase of a `{{choose:}}` needs a directive.
- **`tools/migrate.py`** It names a file that does not exist, and the fields that nothing checks any more, such as `effective_date`.

#### Removed

- **§7.3** The sentence about word forms and authoring tools, which stated no rule.

#### Files touched

- `spec/legaldown-spec.md` §1.2, §1.3, §3.2, §7.2, §7.3, §8.6, §8.7, §12.2, §16.11; `spec/legaldown-templates.md` §T1.1, §T3, §T4, §T5
- `llm/legaldown-spec-llm.md`, `README.md`, `CONTRIBUTING.md`; `tools/migrate.py`, `tools/test_migrate.py`
- `fixtures/invalid/condition-invalid`, `fixtures/valid/chapters`, `fixtures/assembly/removal`

### Four cuts

Passages that were not worth their length.

#### Changed

- **§T7.2** Assembly no longer renumbers ordered lists. Renderers count the items anyway. In a list with a conditional item, write `1.`
  before every item: a gap such as 1, 2, 4 draws the Warning `list-suspicious`, which also finds paragraphs that begin with a date.
- **§T7.3** A text in bold or italics is always inserted as `{{text: "…"}}`, as in `**{{text: "Novák s.r.o."}}**`. It prints the same, and
  the exception for a text that fills an emphasis needed five conditions.
- **§3.9** The number of an attachment stands in its title where no digit and no letter from A to Z is directly beside it.

#### Removed

- **§9.2** Table limitations, which allowed extended table syntax against §1.3.
- **§5.4** The rule against paths with dots, which nothing suggests.

#### Validation (§16)

| Rule | Before | Now |
| --- | --- | --- |
| `attachment-number-mismatch` | Any letter with upper and lower case beside the number | A letter from A to Z |

#### Files touched

- `spec/legaldown-spec.md` §3.9, §5.4, §8.2, §9; `spec/legaldown-templates.md` §T7.2, §T7.3; `llm/legaldown-spec-llm.md`;
  `tools/reader.py`; `fixtures/README.md`; `fixtures/assembly/{ordered-lists,removal,plain-or-directive,insertion-positions}`

### Corrections from the review of the whole

Three reviews read the specification for contradictions, as a tool author, and as a lawyer.

#### Changed

- **§T3** The items of a list that holds a conditional item begin in the same column. In a list indented unevenly, removing one item
  could make the next one part of the item before it, without notice.
- **§T4** A section and an attachment may share an identifier, but `{{ref:}}` finds only the section and `{{attach:}}` only the attachment. Where a definition has a
  condition, its term should be marked at every use.
- **§T7.2** Blank lines in raw HTML blocks stay as they are.
- **§T9** Linked templates need not reach the same state, draft or final. No rule could ensure it.
- **§11.3, §11.5** A parameter without a value, as in `label=`, makes a directive malformed, and an empty `label` is an Error. A
  directive without its value draws the Error for a value that is not found.
- **§13.7** A renderer that prints no parties block or no signature blocks tells its user.
- **§16.12** Under the final option, a renderer refuses a document with any Error, also one that depends on the style.
- **§14.2** The headings and definitions of the included files of a translation carry identifiers too.
- **§3.8, §7.5, §13.3, §14.2** Advice: cite an amended section with number and heading; name the text as signed; write "of this
  Schedule" after a reference within it; compare amounts in two languages by hand.

#### Validation (§16)

| Rule | Before | Now |
| --- | --- | --- |
| `condition-invalid` | – | Also a conditional item in a list whose items begin in different columns |
| `condition-reference-unsafe` | – | Also a reference that only a declaration of another kind covers |
| `label-invalid` | A directive in a `label` | Also an empty `label`; its marker is `[INVALID DIRECTIVE: name]` |
| `directive-malformed` | – | Also a parameter without a value |
| `question-invalid` | – | Its row again names the ids that a placeholder in a template must not have |
| `translation-implicit-id` | The document and its attachments | Also its included files |
| `ref-ambiguous` | "Implementations" | Renderers only, as §16.3 said |

#### Fixtures and tools

- `fixtures/invalid/`: `condition-invalid/uneven-list`, `condition-reference-unsafe/other-kind`, `directive-malformed/param-without-value`,
  `label-invalid/empty`, `question-invalid/placeholder-id`, `ref-broken/no-value`, `translation-implicit-id/included`
- `tools/migrate.py` writes the identifiers that headings with the same text had in version 0.2, where something refers to them. It
  reads `label: null` as no label, no longer writes fractions of months or years, and says what it does not check.
- `tools/reader.py` reports a `label` on `{{ref:}}`, and says when it cannot read the frontmatter.

### An overview of this version, and two markers in a row

#### Changed

- **§T3** Marker syntax that directly follows other marker syntax, as in `Pay now {when=c}{when=c}`, is an Error like
  `{#fee} {when=c}`. The rule named only markers with a space or line break between them. Reported in
  [#40](https://github.com/ForLegalAI/LegalDown/issues/40).
- **§10, §10.1, §16.5** have new titles, "Values and Blanks", "Common Rules", and "Validation of Values and Blanks". "Field spec"
  came from `{{field:}}`, which is gone.
- The overview above replaces the long list of breaking changes.

#### Files touched

- `spec/legaldown-spec.md` §3.8, §4.4, §10, §16.5; `spec/legaldown-templates.md` §T3; `README.md`, `CONTRIBUTING.md`, `proposals/templates.md`
- `fixtures/invalid/condition-invalid/adjacent-markers-no-space`; `fixtures/valid/values-and-blanks`, which was `all-field-specs`

### A short reference for AI models, and documents that read like contracts

The reference for AI models was a second specification of 8,683 words, and the examples marked almost
every use of every term. Both made documents hard to read. No document becomes invalid, and no rule changes.

#### Changed

- **Reference for AI models:** rewritten, about 2,400 words. It has syntax, advice, and two complete samples, and says when
  plain words are better than a directive. The lists of Errors and Warnings, the algorithm for automatic identifiers,
  and the details of assembly are only in the specification.
- **Defined terms (§7.3):** new advice. Mark a term with `{{term:}}` once in each file, at its first use after the definition,
  and write plain words after that. Where the style highlights defined terms, mark every use.
- **Explicit identifiers (§5.2):** new advice on when to write one: where something refers to the heading, or where the
  heading receives no useful automatic one.
- **Renaming a term (§5.8):** a tool SHOULD also list the uses of the old term in plain words.
- **Examples:** 216 directives instead of 280, and 25 identifiers instead of 82. The notice needs no defined terms, and the NDA
  has a cross-reference.
- **README:** the sample follows the same advice. It no longer promises PDF, which no tool writes yet, and says that the released
  tools follow v0.2.

#### Added

- `fixtures/verify.py` reports a reference for AI models of more than 2,500 words.
- `tools/reader.py` also checks the complete samples in the README and in the reference.
- **License:** the samples in the README and in the reference for AI models are released under CC0 1.0, like `examples/`.

#### Affected

- `spec/legaldown-spec.md` §5.2, §5.8, §7.3
- `llm/legaldown-spec-llm.md`, `README.md`, `LICENSE`, `CONTRIBUTING.md`, `examples/`, `fixtures/verify.py`, `tools/reader.py`

---

### Capabilities instead of levels, and templates in a document of their own

No document changes its meaning. Two things that a reader or a tool author met everywhere are now in one place.

**Capabilities.** A tool claims to validate, render, or assemble, each for one file or for all files of a document. The three
levels had no place for a tool that checks a contract with its attachments and prints nothing, or that assembles templates
with included files:

| Before | Now |
| --- | --- |
| Core | Validate, one file |
| Rendering | Render, one file |
| Full | Render, all files |
| Core + Assembly | Assemble, one file |
| – | Validate, all files |
| – | Assemble, all files |

**Templates.** `spec/legaldown-templates.md` is a second part of the specification, with the same version and not optional. Whoever
writes an ordinary contract does not need it: placeholders and the final check stay in the main document. Its sections have a T:

| Before | Now |
| --- | --- |
| §15.1 to §15.8, for example §15.7.3 | §T1 to §T8, for example §T7.3 |
| §15.9, and the final checks of §16.12 | §16.12 |
| The other rules of §16.12, and `translation-template-mismatch` | §T10 |
| `def-term-variable`, `insertion-boundary` | §16.4, §16.5; where a blank may stand is in §10.7, and for choices in §T5 |
| Linked templates in §14.2 | §T9 |
| Two versions of one attachment, in §3.9 | §T3 |
| §17.2 to §17.4, §17.6 | §17.1 |
| §17.5 | §17.2 |

The entries below use the numbers of their time.

#### Changed

- **§T1.2** (new) lists what differs in a template. Remarks such as "except between alternatives in a template" are gone from
  the main document, but no rule is.
- **§T7.2** The result of an assembly is checked by the rules for validators, no longer "at the level the implementation claims".
  Every tool therefore accepts the same results. That a style prints no number for a paragraph (`ref-not-enumerated`) is
  reported when the document is rendered.
- **§17.1** Render and Assemble each include Validate for the same files. A tool that reads one file only refuses to assemble a
  template with other files, as before, unless it reads all of them.
- **§11.1** The table of directives has no column "Level".

#### Fixtures

- `"requires"` is `validate`, `render`, or `assemble`; `"files": "all"` is written where one file is not enough. The script that
  runs the fixtures needs the new names. `spec` names the new sections.
- `python fixtures/verify.py` also checks that every section cited with § exists, in the specification, the guides, the examples, the
  fixtures, and the tools, and that both documents have the same version and date.

#### Affected

- `spec/legaldown-spec.md` §1.3, §1.5, §2.3, §3.9, §3.10, §4.2, §4.4, §5.2, §5.5–§5.8, §7.2, §7.5, §8.4, §8.7, §10.1, §10.3, §10.7,
  §11.1, §11.4, §12, §13.1, §14.2, §15, §16, §17; `spec/legaldown-templates.md`; `llm/legaldown-spec-llm.md` (references only);
  `README.md`, `CONTRIBUTING.md`, `examples/README.md`, `fixtures/`, `tools/`

---

### Templates: blanks anywhere, and answers without backslashes

Six rules said what may stand next to a blank, and a drafter could hardly know them. Blanks and choices may now stand next to
any character. The assembler decides how to write the answer, so that the text is always printed as it was given:

| Template | Answer | Assembled text |
| --- | --- | --- |
| `**{{placeholder: name}}**` | `Novák s.r.o.` | `**Novák s.r.o.**` |
| `due on {{placeholder: day}}` | `31. 12. 2026` | `due on 31. 12. 2026` |
| `{{placeholder: day}}` at the start of a line | `31. 12. 2026` | `{{text: "31. 12. 2026"}}` |
| `write to {{placeholder: mail}}` | `jan_novak@example.com` | `write to {{text: "jan_novak@example.com"}}` |
| `**Addressee:**{{placeholder: name}}` (was an Error) | `Acme` | `**Addressee:**{{text: "Acme"}}` |

This replaces the rules described below under "Where blanks and choices may stand".

#### Changed

- **§15.7.3** Where a blank may stand: three cases remain Errors. How a text is inserted: a test of its characters and of what
  stands beside it replaces the escaping with backslashes, the nine patterns for line starts, and the rules for spaces at the
  start and end of a line.
- **§15.7.1, §15.5** Six characters and all control characters are refused in answers, `text` defaults, and phrases. They could
  complete Markdown that stands before the blank, end a table cell, or begin a directive.
- **§15.4** A reference is safe if one declaration covers it, or if the declarations cover it for every answer to one question. This
  replaces the trial of all combinations of answers, with its limit of 4,096.
- **§10.6, §11.3** `{{text: ""}}` is valid and prints nothing. `{{text:}}` stays an Error.
- **§15.3** A marker that holds only `when=` stands after text with a letter, so that removing it cannot leave an underline or an
  empty list item. It used to be escaped.
- **§7.2** A directive beside the quotation marks of a defined term counts as a character: `{{placeholder: name}}"Services" {{def: services}}`
  is an Error, and a space before the mark mends it.

#### Validation (§16)

| Rule | Before | Now |
| --- | --- | --- |
| `insertion-boundary` | Six conditions | Three cases: in a link address, autolink, or raw HTML; after an unfinished link or tag; a paragraph that can be empty |
| `answer-invalid`, `question-invalid`, `choose-invalid` | – | Also a character that is not allowed |
| `condition-reference-unsafe` | Every combination of answers | One declaration, or one question |
| `condition-invalid` | – | Also after text without a letter |
| `text-invalid` | Also an empty value and a value of spaces | No value, or a directive in it |
| `check-not-performed` | Also for a limit on combinations | No longer for it |

#### For implementers

- `fixtures/assembly/escaping` is now `unusual-answers`. Four assembly cases have new results, and `plain-or-directive` is new.
- Text that only looks like a directive or comment, after a backslash or in a code span, counts as ordinary text in the test of
  §15.7.3. A search by pattern alone gets this wrong, and an answer could then create a link.
- Judge every blank in the text as it stands after the markers are removed (§15.7.2 step 3), before any blank is filled.
- The rules were tested with random hostile templates and answers: the assembled document always had the structure and text of the
  template with the answers read into it.

#### Files touched

- `spec/legaldown-spec.md` §7.2, §7.5, §10.6, §11.3, §11.4, §13.5, §15.2–§15.5, §15.7, §16.5, §16.9, §16.12
- `llm/legaldown-spec-llm.md`, `fixtures/README.md`, `tools/reader.py`, `tools/migrate.py`, `tools/test_migrate.py`
- `fixtures/`: `insertion-boundary`, `text-invalid`, `choose-invalid`, `question-invalid`, `answer-invalid`, `condition-invalid`,
  `condition-reference-unsafe`, `def-no-quoted-span`, `valid/insertion-positions`, `valid/reference-alternatives`, and `assembly/`

### Seven metadata fields and rarely used rules are gone

A document stated its date, its law, and the document it replaces twice: in frontmatter and in the text. No rule compared the
two. The fields remain possible for contract registers, like a file number, but tools give them no meaning:

```yaml
title: Master Service Agreement
contract_number: MSA-2026-014
file_number: "{{placeholder: file-number}}"
```

#### Changed

- **§3.2, §3.7** `version`, `effective_date`, `governing_law`, `adopted_by`, `adoption_date`, `supersedes`, and `tags` are other
  fields. They may have any form, and a file that one of them names is not looked for. A renderer may print one where its
  style template says so.
- **§3.10** Placeholders may stand in every value within quotation marks, also in other fields and in their lists and maps,
  except in the places listed there, to which a whole list or map such as `parties` now belongs. It was open whether they
  work in a field that the specification does not know.
- **§11.4** A directive that repeats a parameter is malformed. Its effect and its marker are the same as before.

#### Removed

- **§7.2** The scope of a definition, which only `definition-circular` used.
- **§7.4** Automatic recognition of terms. Two tools could show different links in the same contract.
- **§11.5** The permissive mode. It could print a typing error such as `{{trem: services}}` in a signed contract. An unknown
  directive is still only a Warning in a document that declares a newer version of LegalDown.

#### Validation (§16)

| Rule | Before | Now |
| --- | --- | --- |
| `definition-circular` | Warning | Removed: LegalDown does not know where a definition ends, so the rule was unclear |
| `definition-used-before-declaration` | Info | Removed: the order is normal, for example in an alphabetical list |
| `metadata-date-invalid` | Error | Removed |
| `supersedes-title-empty` | Error | Removed |
| `supersedes-file-missing` | Error | Removed |
| `directive-duplicate-param` | Error | Now part of `directive-malformed` |
| `metadata-form-invalid` | Error | No longer for `tags` and the other six fields |
| `placeholder-in-structural-field` | Error | Also a key, a whole list or map, and a value without quotation marks in an other field |

The six ids are retired and not used again (§16.1).

#### For implementers

- Find a placeholder or choice in the source of a YAML value, not in the value after reading. `"\x7b{placeholder: x}}"` holds none,
  and one that YAML would join from two lines is malformed.
- The released renderer (0.9.0) prints `effective_date` under the title, and `version` if its style says so. That stays allowed,
  but the date is not compared with the text, so it should not be the default.

#### Files touched

- `spec/legaldown-spec.md` §2.3, §3.1, §3.2, §3.4, §3.7, §3.8, §3.10, §7.2, §7.4, §11.2, §11.4, §11.5, §13.5, §15.2, §15.5,
  §16.2–§16.6, §16.12, §16.13, §17.1, §17.4, §17.5, §19
- `llm/legaldown-spec-llm.md`, `README.md`, `examples/README.md`, `fixtures/README.md`, `fixtures/coverage.json`, `tools/reader.py`
- `examples/`: the seven fields are removed. The policy now states in its text when it was adopted. `advanced/msa` shows an
  other field; its placeholder for the replaced agreement is deleted
- `fixtures/valid/{other-fields,question-in-other-field,frontmatter-values,attachment-numbers}`, `fixtures/assembly/consulting`,
  `fixtures/invalid/placeholder-in-structural-field/{other-fields,whole-list,whole-map}`,
  `fixtures/invalid/{choose-invalid/frontmatter,placeholder-unfilled/other-field,metadata-form-invalid/basic}`,
  `fixtures/invalid/directive-malformed/{repeated-param,repeated-param-no-effect,repeated-answer,frontmatter}`
- Removed: the directories of the six rules under `fixtures/invalid/`

### Text no longer turns into headings or code by accident

A signature line of dashes under a name made the name a numbered article. A clause indented by four spaces was printed
as program code, with its references unchecked (issue 41). Neither drew a message. Now both are Errors:

```markdown
Jana Nováková
--------------------

    The Client pays under Section {{ref: scoep}}.
```

#### Changed

- **§4.1** Headings are written with `#` only. A heading that CommonMark forms from an underline is read as a paragraph
  followed by a rule.
- **§7.2** Seven pairs of double quotation marks define a term. Single marks do not, because `’` is also the apostrophe.
- **§8.7** Indented code and code blocks without a closing line are not allowed. Fenced code stays.
- **§9.1, §11.4** The header row and the separator row of a table each hold a `|`. Markdown programs disagreed about
  `| Fee |` above `---`.
- **§15.3** The first item of a list with which another item begins takes no condition, also where the list begins on the
  next line. Removing it could move the text after it out of the list.
- **§15.7.2** Assembly no longer has rules for indented code.

#### Validation (§16)

| Rule | Before | Now |
| --- | --- | --- |
| `heading-underlined` | – | Error: a line of `-` or `=` directly under text |
| `code-indented` | – | Error: text that is code because of its indentation |
| `code-unclosed` | – | Error: a code block without a closing line |
| `def-single-quote-ambiguous` | Warning | Removed: a term in single marks draws `def-no-quoted-span` |
| `list-suspicious` | Warning | Also a line that is indented too far to begin a list; no longer an indented `---` in an item |
| `condition-invalid` | Error | Also on the first item of a list with which another item begins on the line before |

#### For implementers

Usual Markdown parsers do not mark these forms, but they can be told apart. A heading that covers more than one line has an
underline. An indented code block is not opened by a fence line. A fenced block is closed if it has at least two lines and
the last one, after the prefix of its list item or block quote, holds at most three spaces, the fence character at least as
often as the opening line, and then only spaces or tabs. That line must lie in the same list item or block quote: some
parsers, cmark among them, give an extent that is one line too long. Parsers also differ in what they read as a table:
markdown-it takes `| Fee |` above `---`, and cmark-gfm `Fee` above `|---|` or `:-:`. Both need a check of the first two
lines. `tools/reader.py` does all this with markdown-it.

#### Fixtures

- `fixtures/invalid/{heading-underlined,code-indented,code-unclosed}`, `list-suspicious/lost-list`,
  `condition-invalid/first-item-of-item`, `def-no-quoted-span/single-marks`,
  `fixtures/valid/{rules-and-indentation,nested-conditions}`
- Removed: `fixtures/invalid/def-single-quote-ambiguous`

### Values are written as they read

A value was split into a number and a parameter, with codes to learn (`MO`, `MIN`), and an answer had a third form, a
map. A `note` was never printed, and the declared types of `{{field:}}` had no effect. A value now has one form:

```markdown
The Client pays {{money: 12500 USD}} within {{duration: 30 days}}.
```

#### Changed

- **§10.1, §10.3** The value of `{{money:}}` is a number, a space, and a currency code. An amount without a currency is
  an Error. Leading zeros are not allowed.
- **§10.5, §10.7** The value of `{{duration:}}` is a number, a space, and an English unit from `second` to `year`,
  singular or plural, in a document of any language. A blank fixes its unit in the same way: `unit=months`.
- **§10.6** `{{text: 2*3*4 m}}` prints its value exactly as written. It takes the place of `{{field:}}`; an invoice
  number needs no directive.
- **§15.7.1** An answer or `default` is written like the value: `48000.00 EUR`, `6 months`, or the number alone where
  the blanks fix the rest. Maps are no longer answers.
- **§15.7.2** Assembly writes one space and the unit in the plural, for `1` in the singular, also in frontmatter,
  where it used to write `6 MO`.
- **§13.5** An amount without a currency, and an amount or period in the earlier form, print `[INVALID AMOUNT: value]`
  or `[INVALID DURATION: value]`. A blank whose currency or unit is an Error prints `[INVALID PLACEHOLDER: id]`.
  `[INVALID DURATION UNIT: UNIT]` and `[INVALID FIELD: value]` are gone, and `[INVALID TEXT: value]` is new.
- **§10.1** A renderer that does not support the document's language prints `30 days` instead of `30 D`.

#### Removed

- `note` on every directive. A comment after the directive says the same: `{{date: 2026-06-01}}<!-- closing date -->`.
- **§3.2** `field_types`. It is ignored like any unknown field.

#### Validation (§16)

| Rule | Before | Now |
| --- | --- | --- |
| `money-amount-ambiguous` | – | Warning: a point before exactly three digits, as in `12.500 EUR` |
| `money-missing-currency` | Warning | Error |
| `money-invalid-amount` | The number | Also a code that is not three capital letters |
| `duration-invalid-value`, `duration-invalid-unit` | `unit` codes | English words; no leading zeros |
| `placeholder-unknown-currency` | Warning | Error for a code that is not three capital letters |
| `text-invalid` | – | Error: an empty `{{text:}}`, or a directive in it |
| `label-invalid` | – | Error: a directive in a `label` |
| `note-invalid` | Error | Removed (`label-invalid`) |
| `field-type-key-format`, `field-type-key-reserved`, `field-type-missing`, `field-type-undeclared` | Error, Warning | Removed |
| `old-syntax` | Sides and party labels | Also `currency=` on `{{money:}}`, `unit=` on `{{duration:}}`, and unit codes on blanks |

#### For implementers

A value in the earlier form draws `old-syntax` alone, and no other rule about that value. `{{field:}}` draws
`directive-unknown`, and a leftover `note` `directive-unknown-param`; both SHOULD name the present form. The released
validator (0.6.0) and renderer (0.9.0) do not read the present form.

#### Fixtures

- `fixtures/valid/values`; `fixtures/invalid/{money-amount-ambiguous,text-invalid,label-invalid}`,
  `old-syntax/values`, six answers files in `answer-invalid`, two defaults in `question-invalid`, and cases for every form that is not a value.
- `answers-as-written` covers numbers alone, the singular, and amounts and periods in frontmatter.
- `tools/reader.py` checks these rules, and `tools/migrate.py` converts the values.

### Attachment numbers, and one model for included and attached files

An attachment had only a title, so a sentence printed "in Schedule B: Pricing" or needed a `label=Schedule B`, which
nobody corrected when the schedule became C. An attachment can now have a number, written once:

```markdown
The prices are in Schedule {{attach: pricing}}.
```

With `number: B` in the entry of the attachment, this prints "in Schedule B". The author writes the word, also in a
language with cases: `v příloze č. {{attach: rozsah}}`.

Included files could include others, in any depth, and could contain no level 1 heading, so a contract could not
consist of one file per chapter. Whether heading levels were right depended on which included files were present. Now
an included file and an attached file follow the same few rules, and each can be checked on its own.

#### Added

- **§3.9, §6.4** `number` of an attachment, a text such as `A`, `1`, or `III`. `{{attach:}}` prints it, otherwise the title.
- **§12.1** Chapters: an included file may begin with a level 1 heading where no heading of the main file stands above it.
- **§12.2** A Warning for text after an included file that contains a heading: the text belongs to the last section of
  that file, which the author of the main file does not see.

#### Changed

- **§12.2** The first heading of an included file is exactly one level below the heading above its `{{include:}}`, and no
  later heading is of a higher level. In an attachment file, the title counts as level 1.
- **§12.2** A LegalDown file is used once in a document. This applied only to templates.
- **§12.1, §12.2** An `{{include:}}` in the wrong place, and the second use of a file, are not expanded.
- **§4.1, §15.3** Every file keeps the heading hierarchy on its own. In a template, it is no longer checked for every
  combination of answers.

#### Removed

- **§12.1** Included files that include other files.

#### Validation changes

| Rule | Before | After |
|---|---|---|
| `include-nested`, `fragment-repeated`, `fragment-heading-level` | – | Error |
| `fragment-has-frontmatter` | `include-has-frontmatter`, `attachment-has-frontmatter` | Error, one rule for both |
| `attachment-number-mismatch`, `include-text-after` | – | Warning |
| `heading-skip` | The document after inclusion | Each file on its own |
| `template-fragment-invalid` | Error also for a file included twice and a nested include | No longer for these |
| `include-cycle`, `include-has-h1`, `attachment-has-h1`, `include-has-frontmatter`, `attachment-has-frontmatter` | Error | Removed |

#### For implementers

The released validator (0.6.0) knows no `number` and needs the new rules. It no longer has to follow chains of included
files, or to try combinations of answers for heading levels. The released renderer (0.9.0) prints the title for
every `{{attach:}}` without a `label`, so "Schedule Schedule B: Pricing"; it must print the number.

#### Files touched

- `spec/legaldown-spec.md` §2.3, §3.1, §3.9, §3.10, §4.1, §4.4, §5.7, §6.4, §12, §13.8, §14.2, §15.3, §15.4, §15.7.4, §16.2,
  §16.10, §16.11, §16.12, §17.3, §17.4, §17.5, §19; "included file" instead of "include fragment" throughout
- `llm/legaldown-spec-llm.md`, `README.md`
- `examples/README.md` and the examples with attachments
- `tools/{migrate,test_migrate,reader}.py`: the test reader now opens included and attached files
- `fixtures/`: new directories for the new rules, in place of those of the removed ones; new
  `valid/{chapters,attachment-numbers,attachment-alternatives}`;
  changed `valid/{include-paths,unread-files}`, `invalid/{heading-skip,check-not-performed,template-fragment-invalid}`,
  `assembly/multi-file`; `coverage.json`, `README.md`

### Parties: one list

A party was an entry in a list inside a side, with an identifier, a short name, and a legal name, and the side had an
identifier and a name of its own. The text used the short name, and only a generated block said who that was. Now a party
is one entry with an identifier and a legal name, and the text defines its role, as lawyers usually draft it:

```markdown
{{party: acme}} (the "Provider" {{def: provider}}) and {{party: beta}} (the "Client" {{def: client}}) agree:
```

| Released version 0.2 | Now |
|---|---|
| `sides`, each with `parties` | `parties`; `side: Buyers` on each party of a group |
| party `name` | `id` |
| party `label: Provider` | `(the "Provider" {{def: provider}})` once, then `{{term: provider}}` |
| `{{side: buyers}}` | `(together, the "Buyers" {{def: buyers}})` once, then `{{term: buyers}}` |
| `document_type: unilateral_act` or `collective_act` | `signs: false` on every party outside the side `issuer`, such as the addressee |
| `document_type`, any value | leave out |

#### Added

- **§3.3** `signs: false` marks a party that does not sign. Everyone else listed signs. A power of attorney that the
  attorney accepts can now be written.
- **§16.13** `old-syntax` reports forms of earlier versions, which would otherwise be ignored without notice.
- `tools/migrate.py` converts documents; `tools/test_migrate.py` tests it.

#### Changed

- **§3.3, §3.4** `parties` is a flat list. `id` and `legal_name` are required; `type` is optional. A document may have
  any number of parties, also a contract with one.
- **§3.6** The parties block prints `side` as a heading and no short names.
- **§10.4** `{{party:}}` prints the `legal_name`. `label` is for grammatical forms of the name.

#### Removed

- **§3.2** `document_type`. It only decided how many sides a document needs and who signs.
- **§10.8** `{{side:}}`. A group of parties is a defined term. The other sections keep their numbers.

#### Validation changes

| Rule | Before | After |
|---|---|---|
| `old-syntax` | – | Error |
| `party-id-format`, `party-id-duplicate` | – | Error |
| `party-unknown` | Not reported for a missing or badly formed name | Error for every value that is the `id` of no party |
| `metadata-form-invalid` | – | Error also for `signs` other than `true` or `false` |
| `metadata-field-missing` | Error for a party without `type` | No longer for that |
| `document-type-invalid`, `issuer-side-required`, `sides-minimum`, `sides-absent`, `side-name-duplicate`, `side-name-malformed`, `side-unknown`, `side-party-name-format`, `party-name-duplicate`, `party-name-malformed` | Error; `sides-absent` Warning | Removed |

### Automatic identifiers: references follow their target

A heading or term without an identifier receives one from its text. When the text changed, the references
broke. Of two headings `Fees`, the first received `fees` and the second `fees-2`, so when the first was deleted, a
reference to it silently meant the other one.

#### Added

- **§5.8** An editing tool updates the references in the same change, so that each still points to the same section
  or definition: in the document, its fragments and attachment files, linked translations, and amendments. After
  changes by hand, a reference to an identifier that no longer exists is an Error.

#### Changed

- **§5.5** Headings with the same automatic identifier receive none, instead of `-2`, `-3`. The same applies to
  a heading whose automatic identifier is written elsewhere as an explicit one.
- **§15.3** Headings in the include fragments of a template need no explicit identifier.

#### Removed

- **§15.7.2** Assembly no longer writes identifiers into headings (old step 7). No reference needs it now.

#### Validation changes

| Rule | Before | After |
|---|---|---|
| `anchor-autogen-collision` | Warning at each heading that receives a suffix | Warning at each heading that receives no identifier |
| `ref-broken` | A reference to `fees` or `fees-2` meant the first or second heading `Fees` | Error |
| `template-fragment-invalid` | Error also for a heading without an explicit identifier | No longer for that |

### Shorter specification: repetition removed

Many rules stood in the specification two or three times. Each now stands in one place. No rule, level, or
document changes.

#### Changed

- **§13.4, §13.5** The steps for rendering each directive repeated §6, §7, §10, and §15. What only they said, the
  markers for directives that cannot be rendered, is now one table in §13.5.
- **§16** Rows that restated a rule at length now name it and point to its section.
- **§17.2 to §17.4** The three levels are described by what separates them, not by lists of sections.
- **§18** The examples are no longer printed in the specification. They are in `examples/`.

#### Removed

- **§6.3, §12.3, §14.3** They repeated §13.3, §12.2 and §12.4, and §14.2. The other sections keep their numbers.

#### Added

- `tools/reader.py`: a small reader that checks some of the fixtures and examples against the specification
  while it changes.

### Examples, README, and licence

Some examples were wrong as contracts, and some samples in the README and the LLM reference did not work when
copied. Under CC BY, a contract based on an example would have needed an attribution.

#### Added

- `examples/advanced/czech`: a contract in Czech with numbered paragraphs, references such as "čl. 2 odst. 2",
  a reference into an attachment, and a style that prints them.
- References into an attachment in `examples/advanced/msa`.

#### Changed

- **Licence:** `examples/` and the copies in §18 are released under CC0 1.0. The rest stays under CC BY 4.0.
- **§18.1** The mutual NDA binds both parties. It restricted only one of them.
- **§18.2** The termination notice names its addressee, the agreement, and the ground for termination.
- **§18.4** and `examples/advanced/amendment`: a new provision receives its own number, such as 3a. The larger
  amendment no longer adds a daily charge beside the interest rate of the agreement, and keeps the reference
  to the price schedule.
- `examples/advanced/msa`: no blanks are left, and its prices no longer contradict Schedule B.
- The invented client of the template example had the registration number of a real company. It is replaced by
  a number that cannot exist.
- **README:** a reference prints only the number, so the word "Section" is written before it. The command is
  `legaldown validate`, and `legaldown-render` also writes DOCX.
- **LLM reference:** samples can be copied as they are, and five missing Errors are listed.
- **§10.5** A printed duration may have the wrong grammatical case, as in Czech "do 4 hodiny". It is then
  written as text.
- **§17.5** A path that breaks a rule is not looked for, so nothing further is reported about it.
- **§18.4** and `examples/advanced/amendment`: text that an amendment adds stands in a block quote, like text
  it replaces. The numbers of the amendment can then not be taken for those of the new provision.
- **§8.2** A list with one item, such as `- 5 % on signature`, draws `list-suspicious` also when it is not
  ordered. The minus sign would be lost.
- **§8.6** `<!-->` and `<!--->` count as comments that are not closed. A comment on an unindented line between
  list items or table rows divides them, so it does not stand there.
- **§8.7, §9.2** Raw HTML is printed as text by every renderer. The exception for HTML tables is gone.
- **§7.2** "Whitespace" has one meaning in the whole section, so a no-break space may stand before a
  quotation mark. In directive values, only spaces and tabs are trimmed (§11.3).
- **§15.7.2** A marker deleted at the start of a line leaves the indentation, so nested items stay nested. A
  `\` that ended the line before a deleted marker line is deleted with it.

#### Validation changes

| Rule id | Before | After |
|---|---|---|
| `list-suspicious` | One item: ordered lists only | Any list that is not inside a list item |
| `def-autogen-collision` | Two automatic identifiers | Also an automatic and a written one, which was not assigned to a rule |
| `comment-malformed` | — | Also `<!-->` and `<!--->` |

104 fixtures are `exhaustive`, so a validator that reports anything else in them fails.

#### For implementers

The released renderer (0.9.0) does not read attachments. It prints `[BROKEN REF: …]` for a reference into one,
as in the two examples above, where §17.5 asks for `[NOT PROCESSED: …]`.

#### Files touched

- `spec/legaldown-spec.md` §3.3, §3.8, §5.7, §7.2, §8.2, §8.6, §8.7, §9.2, §10.5, §11, §13.2, §15.7.2, §16, §17.5, §18, `llm/legaldown-spec-llm.md`, `README.md`, `LICENSE`, `CONTRIBUTING.md`
- `examples/`, `fixtures/`

### Legal meaning of metadata

A lawyer could read `governing_law: Delaware` as a choice of law, although nothing says that the field is
printed. The specification also asked for more personal data than identifying a person needs, and did not say
what a side or a legal entity is.

#### Added

- **§3.2** Frontmatter describes the document. Terms that bind the parties belong in the body.
- **§3.3** A side is only a grouping, and says nothing about joint rights or duties.
- **§3.4** `legal_entity` is every party other than an individual, whether or not it is a legal person.
- **§3.5** A representative may be an entity.
- **§3.6** Renderers should print a parties block; a style template may leave it out.
- **§3.8** Where the latest earlier amendment exists only as a PDF, `amends.file` may name the latest earlier
  LegalDown document. Terms that the PDF introduced or changed are then declared again.
- **§14.2** Without `authoritative`, no version prevails.

#### Changed

- **§3.4** `date_of_birth` is OPTIONAL instead of RECOMMENDED.
- **§3.2** `authoritative` is no longer RECOMMENDED for every document with `translations`.
- **§7.3** A `label` should be a grammatical form of the defined term. The example with "Hosted Services",
  which is another term, is replaced.

#### Validation changes

None.

#### Files touched

- `spec/legaldown-spec.md` §3.2–§3.6, §3.8, §7.3, §7.5, §10.4, §13.7, §14.1, §14.2, §18, §19
- `llm/legaldown-spec-llm.md`
- `examples/`: the body now states what only the frontmatter said, such as the governing law, the effective
  date, and replaced documents; a national identification number is removed, and the notice has no
  `effective_date`, since a notice takes effect when it is received
- `fixtures/valid/` (`party-details`, `equally-authentic`, `amendment-after-pdf`)

### Corrections from reading the whole specification

The specification was read from start to finish after the changes below. A blank written `<Client name>`,
which Markdown reads as an HTML tag, disappeared from the printed contract. Nothing said what a renderer
shows for an unfinished directive, or whether an unquoted comma in a `label` is a mistake.

#### Added

- **§11.4** A malformed directive has no effect and is shown as `[INVALID DIRECTIVE: name]`. This includes a
  directive that repeats a parameter or has a second positional value, usually after an unquoted comma. The
  text says how far a malformed directive extends.
- **§8.7** Raw HTML is printed as plain text.
- **§15.7.1** A `text` answer goes unchanged into every language version.

#### Changed

- **§11.3** A `label` is printed character for character, so `*` and `_` in it are ordinary characters.
- **§11.4** A marker needs no space before it, on a heading either.
- **§13.2** The items of every ordered list are numbered from 1.
- **§8.2** How far a nested list is indented.
- **§10.3** How an amount and a currency code are written. **§3.6** Renderers must derive the fallback for a
  missing side `label`.

#### Validation changes

| Rule | Before | After |
|---|---|---|
| `note-invalid` | Error for Markdown formatting and directives | Error for directives only |
| `directive-malformed` | The grammar of §11.2 | Also its rules on positional values, as the released validator already does |
| `def-no-quoted-span` | Error where the opening `"` follows a letter, a digit, or one of `.,!?)` | Also after other symbols, as in `"Rule "5%" Cap"` |
| `anchor-misplaced` | Also a marker on a heading without a space before it | No longer |
| `ref-broken` | Also a reference to an attachment id | Only `ref-targets-attachment` reports it |

#### For implementers

The released validator (0.6.0) reports `note-invalid` for Markdown in a `note`, does not accept `{#fees}`
directly after the text of a heading, and still applies other rules to a malformed directive. The released
renderer (0.9.0) leaves raw HTML out, shows a marker of the directive's own for a malformed directive, such
as `[BROKEN REF]`, and prints a directive that repeats a parameter as if it were correct.

#### Files touched

- `spec/legaldown-spec.md` §2.3, §3, §5.2, §5.6, §6.2, §7.2, §7.3, §8, §10, §11.2–§11.4, §13.2, §15,
  §16.2–§16.6
- `llm/legaldown-spec-llm.md`, `fixtures/README.md`, `fixtures/coverage.json`
- `fixtures/valid/` (`labels-as-text`, `marker-without-space`, `markers-and-comments`),
  `fixtures/assembly/removal-beside-files`, and new cases under `fixtures/invalid/`

### Reading of frontmatter and safe files and links

Which YAML the frontmatter uses was not specified. A common parser reads the company number `01234567` as
342391, the language code `no` as false, and the version `1.10` as 1.1. Where a key was written twice, one
of the two values was dropped, and in an answers set nobody was told. A symbolic link could lead out of the
document root, and renderers had to turn every address into a link, even `javascript:`.

#### Added

- **§3.1** How frontmatter is read: where it ends, values as they are written, no repeated keys, tags,
  anchors, or aliases, and which fields are texts, lists, and maps.
- **§2.3** With a document root, a file is read only if it lies inside the root after symbolic links are
  followed. Paths use `/`, and are used as written. Rules about cycles compare the files on disk.
- **§8.7** The addresses that may become links.
- **§13.6** Text from the document is escaped for the output format.
- **§15.7.2** Assembly does not write outside the output location.

#### Changed

- **§2.1** File extensions are recognized in any letter case.
- **§3.2** The value of `legaldown` no longer needs quotation marks.
- **§3.10** Says why a placeholder in frontmatter needs quotation marks, and which rule reports a missing pair.
- **§15.7.1** An answers set is read like frontmatter, so amounts and durations need no quotation marks.
  `null` is no answer.

#### Validation changes

| Rule | Before | After |
|---|---|---|
| `metadata-form-invalid` | – | Error (new) |
| `link-address-invalid` | – | Warning (new) |
| `frontmatter-invalid-yaml` | Any valid YAML | Also a missing closing line, content that is not a map, repeated keys, tags, anchors, aliases |
| `placeholder-in-structural-field` | Structural and format-checked fields | Also values without quotation marks |
| `path-not-relative` | Absolute paths and URI schemes | Also backslashes and drive letters |
| `path-outside-root` | The path as written | Where a file is read or looked for, also after symbolic links are followed |
| `answer-invalid` | The form of an answer | Also an answers set that cannot be read or repeats a key |

#### For implementers

Use a YAML parser that gives access to its events or nodes, such as `parse` and `compose` in PyYAML or the
`yaml` package for JavaScript. Repeated keys, tags, anchors, aliases, and the difference between `null` and
`"null"` are lost in the finished values.

- The released tools (validator and assembler 0.6.0, renderer 0.9.0) already read `01234567` and `1.10` in
  frontmatter as written, follow symbolic links before reading, find cycles through them, refuse to write
  outside the output folder, escape text in HTML, and make no link of `javascript:`.
- They do not yet report wrongly formed fields, unsafe links, aliases, backslashes in paths, or a missing
  closing line. They report repeated keys and unquoted placeholders in frontmatter under ids of their own
  (`ldv-…`).
- The assembler takes the last of two answers to one question without a diagnostic. It rejects
  amounts and texts that look like numbers when they have no quotation marks, and reads `yes` as `true`.
- The renderer makes a link of `//host` and of relative addresses. The validator does not accept `.LGD` as
  the extension of an included file.

#### Files touched

- `spec/legaldown-spec.md` §2.1, §2.3, §3.1, §3.2, §3.10, §8.7, §13.6, §15.2, §15.7, §16.2, §16.5, §16.6,
  §16.12, §17.4
- `llm/legaldown-spec-llm.md`, `fixtures/README.md`, `fixtures/coverage.json`
- `fixtures/valid/frontmatter-values`, `fixtures/assembly/answers-as-written`, and new cases under
  `fixtures/invalid/` for the rules above, except the check of symbolic links

### Quotation marks around defined terms

`(the "Services" {{def: services}})` was printed as (the Services), so in plain text nobody could see that
this is a definition. `„…”`, the usual marks in Polish, Hungarian, and Romanian, were an Error, and tools
could change the accepted set, so that one document was valid in one tool and not in another.

#### Added

- **§7.2** The pairs `„…”` and `”…”`.
- **§7.5** How to introduce an imported term in quotation marks: `(the "{{term: agreement}}")`. The
  examples of amendments use it.

#### Changed

- **§7.2** The marks are printed where the term is defined, unless the style template leaves them out. A
  `{{term:}}` still displays the term without them.
- **§7.2** The set of accepted marks is fixed. The nearest valid opening mark before the closing mark counts.

#### Validation changes

| Rule | Before | After |
|---|---|---|
| `def-no-quoted-span` | Error for `„…”` and `”…”`; accepted mixed marks after an earlier pair | Accepts the new pairs; Error for nested marks of the same kind and mixed marks, which gave a wrong term, and for an empty term |
| `def-emphasis` | `**` and `__` | Also `*` and `_`; the markers may stand around the quotation marks |

#### For implementers

The released validator (0.6.0) and renderer (0.9.0) need the two new pairs. In `the "Fees" and the „Services"
{{def: services}}` both take `and the „Services` as the term, without a diagnostic. For
`"Company "Alpha" Ltd."` they take `Ltd.`. The validator warns of emphasis markers around the quotation marks
but not inside them, and counts a mark written as `\"`. The renderer
leaves the marks out where a term is defined and must print them by default.

#### Files touched

- `spec/legaldown-spec.md` §7.2, §7.5, §8.1, §11.4, §13.7, §16.4, §18.4
- `llm/legaldown-spec-llm.md`, `examples/simple/amendment/first-amendment.lgd`,
  `examples/advanced/amendment/first-amendment.lgd`
- `fixtures/valid/quotation-marks`, `fixtures/invalid/def-no-quoted-span`

### Amendments

A second amendment could not be validated: definitions were imported from one file only, so terms from
either the original agreement or the first amendment were undefined. For an amendment of a PDF, an unknown
term was only Info, although `[UNDEFINED: ...]` was printed in the contract.

#### Added

- **§7.5** What an import covers: the definitions of every earlier document, with its include fragments and
  LegalDown attachments. The latest document wins.
- **§7.5** An amendment should say in its text that terms of the agreement keep their meaning. Importing a
  definition does not have that effect. The example in §18.4 says it.

#### Changed

- **§3.8, §7.5** `amends.file` names the latest earlier amendment, if there is one, and tools follow the
  chain to the original agreement. `amends.title` stays the title of the original agreement.
- **§7.5** A term that cannot be looked up, because the amended document is a PDF or has no `file`, is
  displayed by its `label`. Without one, it is an Error.
- **§7.5, §17.5** An earlier LegalDown document that was not read is treated like any other unread file.
- **§15.9** An amendment with a term that only an unread document may define cannot pass the final check.

#### Removed

- `amend-term-undefined`, which is now part of `term-undefined`. The id is retired (§16.1).

#### Validation changes

| Rule | Before | After |
|---|---|---|
| `amends-cycle` | — | New Error (Full) |
| `term-undefined` | Not in amendments | Also in amendments, against all imported definitions |
| `amend-term-unresolvable` | Info for every term not found, also when a LegalDown original was not read | Info only for a term with a `label`, where the chain ends at a PDF or has no `file` |
| `amend-def-override` | Compared with the original | Compared with every earlier document |

*Migration:* add a `label` to each term taken from an agreement that is not a LegalDown file. In a second
amendment, let `amends.file` name the first.

#### For implementers

The released validator (0.6.0) imports definitions from one file only, without its include fragments and
attachments, and must follow the chain. It reports an unknown term as Info when the amended document is a PDF, with or without a
`label`. The released renderer (0.9.0) does not read the amended document and prints `[UNDEFINED: ...]` for
its terms; it needs the marker of §17.5, or the `label` where the document is not LegalDown.

#### Files touched

- `spec/legaldown-spec.md` §3.8, §7.3, §7.5, §11.5, §13.4, §15.7.2, §15.9, §16.3, §16.8, §16.9, §17.2, §17.4, §17.5, §18.4
- `llm/legaldown-spec-llm.md`, `examples/simple/amendment/first-amendment.lgd`
- `fixtures/valid/amendment-chain`,
  `fixtures/invalid/{amends-cycle,term-undefined,amend-term-unresolvable}`, `fixtures/coverage.json`

### Missing checks

Some requirements had no rule, so nothing reported a party without `legal_name` or a heading with a
directive in it. Skipped heading levels and duplicate anchors each had separate rules for included and
attached files, and it was open which one applied to two equal anchors in one attachment file.

#### Added

- **§4.2, §11.4** Text of a heading: what "plain text" allows. A directive in a heading has no effect.
- **§5.2** A mistyped marker such as `{#Late Fees}` is still a marker: an Error, and not printed.
- **§14.2** An item or paragraph with an anchor should stand in the same place in every language version.

#### Changed

- **§5.3** An automatic identifier is made from the heading as written in the source, so `&amp;` counts as
  the letters `amp`, and a line break as a space.
- **§8.7** A renderer that cannot load an image says so with a Warning.
- **§16.6** Only one rule reports a missing value; rules about its format do not apply to it.

#### Removed

- `include-heading-skip`, `include-anchor-duplicate`, and `attachment-anchor-duplicate`. Their checks are
  now part of `heading-skip` and `anchor-duplicate`.
- `parties-minimum`. With enough sides, there are too few parties only where a side has none, which
  `metadata-field-missing` reports.

The four ids are retired and not used again (§16.1).

#### Validation changes

| Rule | Before | After |
|---|---|---|
| `heading-not-plain` | — | New Error |
| `metadata-field-missing` | — | New Error |
| `image-file-missing` | Check without an id | New Error (Full) |
| `translation-position-mismatch` | — | New Warning (Full) |
| `anchor-format` | Section identifiers | Also item and paragraph anchors, definition identifiers, attachment ids |
| `heading-skip` | Included headings had their own rule | Covers them too |
| `anchor-duplicate` | Fragments and attachments had their own rules | Covers all files of the document |
| `choose-invalid` | Also in a heading | `heading-not-plain` |
| `note-invalid` | `note` only | Also `label` |
| `brace-stray` | Body text | Also headings |

*Migration:* a tool configuration that names a removed rule names `heading-skip`, `anchor-duplicate`,
or `metadata-field-missing` instead.

#### For implementers

The released validator (0.6.0) already applies `anchor-format` to all these identifiers, and reports a
directive in a heading as `ldv-heading-directive`, which `heading-not-plain` replaces. It accepts formatting
in headings, a party without `legal_name`, `{#Late Fees}`, and formatting in a `label`. It reports a side
without `parties` only as `parties-minimum`, when there are too few parties in all. For a party without
`type` it reports `party-type-invalid`, and for an attachment without `id` or `file` it reports
`anchor-format` and `attachment-file-missing`; these become `metadata-field-missing`.

The released renderer (0.9.0) resolves directives in headings and prints `{#Late Fees}`. It must stop doing
both.

#### Files touched

- `spec/legaldown-spec.md` §2.1, §3.2, §4.2, §5.2, §5.3, §8.7, §11.4, §12.2, §12.4, §14.2, §14.3, §15.3,
  §15.5, §16.2, §16.6, §16.7, §16.10, §16.11, §16.12, §17.2, §17.4
- `llm/legaldown-spec-llm.md`, `CONTRIBUTING.md`
- `fixtures/invalid/{heading-not-plain,metadata-field-missing,image-file-missing,note-invalid}`,
  `fixtures/invalid/{translation-position-mismatch,anchor-format,anchor-duplicate,heading-skip}`,
  `fixtures/coverage.json`, `fixtures/README.md`

### Files a tool did not read

A tool at the Core or Rendering level reads only the main file. A reference into an attachment is valid,
but such a tool had to report it as broken, and the renderer printed `[BROKEN REF]` into the contract.
The Warning that something was not checked had no rule id. The final check did not mention blanks in
attachments.

#### Added

- **§17.5** A check whose result could change once an unread file is read is not performed, and never
  reported as failed. A table lists the checks this concerns.
- **§17.5** A renderer shows `[NOT PROCESSED: ...]` for an unread include or LegalDown attachment, and for
  a reference that may point into one.
- **§15.4** A tool may limit how many combinations of answers it tries, but not below 4,096.

#### Changed

- **§13.8, §17.5** An unread LegalDown attachment is shown by its title and the marker, not by a slip
  sheet, which made an incomplete document look complete.
- **§15.9** The final check covers include fragments and LegalDown attachment files. A document of which a
  tool did not read every such file cannot pass it: `check-not-performed` is an Error there, and a renderer
  refuses it.
- **§16.1** A Warning must be reported by default; a user may turn it off. Before, the general rule said
  SHOULD and many rules said MUST. The single rules that said SHOULD now say MUST too.

#### Validation changes

| Rule | Before | After |
|---|---|---|
| `check-not-performed` | Required by §17.5, without an id | New Warning, once per document; Info where only the existence of files was not checked; Error under the final option |
| `content-not-rendered` | Required by §13.8 and §17.5, without an id | New Warning |
| `ref-broken`, `term-undefined`, `def-unreferenced`, and others | Reported from the main file alone | Not reported where an unread file could change the result |
| `placeholder-unfilled`, `template-construct-present` | Attachments not mentioned | Also in include fragments and LegalDown attachment files |

#### For implementers

The released validator (0.6.0) reports skipped checks as `ldv-check-skipped`; the new id replaces it. It
already stops at 4,096 combinations. The released renderer (0.9.0) prints `[BROKEN REF: ...]` and
`[UNDEFINED: ...]` for identifiers in files it does not read, and needs the marker of §17.5 instead.

When an included file is missing, the validator also reports the references into it
as Errors; it must stop doing so. The renderer shows an unread LegalDown attachment by its title and path,
and must add the marker. With `--final` it renders such a document, which it must refuse.

#### Files touched

- `spec/legaldown-spec.md` §5.7, §7.2, §11.3, §11.4, §13.3, §13.8, §14.2, §15.4, §15.7.4, §15.9, §16.1, §16.9,
  §16.12, §17.2, §17.3, §17.4, §17.5
- `llm/legaldown-spec-llm.md`
- `fixtures/valid/{unread-files,attachment-content,include-paths}`,
  `fixtures/invalid/{check-not-performed,placeholder-unfilled,attachment-unreferenced}`,
  `fixtures/coverage.json`, `fixtures/README.md`

### Included files and headings

The specification did not say what an `{{include:}}` does in the middle of a sentence or in a list item, or
which folder a path in an included file starts from. A document could begin with a level 2 heading, whose
number was undefined. One rule allowed a condition on a list item before the first heading, and another
called it literal text.

#### Added

- **§12.1** An `{{include:}}` stands alone in a top-level or preamble paragraph.
- **§12.2** Every file is read on its own, so a list or code block never continues from one file into the
  next. Assembly therefore needs no special rule for lists next to an `{{include:}}`.
- **§2.3** A path starts from the folder of the file it is written in.
- **§4.1** The first heading is level 1. A heading inside a list item opens no section.

#### Changed

- **§4.4, §15.3** List items before the first heading may be conditional, but take no anchor, because they
  have no number.
- **§12.1** An `#id` after an `{{include:}}` is no longer ignored with a Warning. It is text like any
  other, so the directive does not stand alone.
- **§5.3, §5.7, §11.4** A comment may follow a marker or an `{{include:}}`, and is not part of a generated
  identifier.
- **§13.2** The preamble takes no section-qualified numbers.
- **§15.3** An `{{include:}}` in a drafting note is reported as `include-not-alone`, as in any block quote,
  and no longer as `template-fragment-invalid`.

#### Validation changes

| Rule | Before | After |
|---|---|---|
| `include-not-alone` | — | New Error: an `{{include:}}` with other content in its paragraph, or outside a top-level or preamble paragraph |
| `heading-skip` | Only levels between headings | Also a first heading that is not level 1 |
| `list-suspicious` | — | Also a list item that contains a heading |
| `template-fragment-invalid` | Also an include in a drafting note | Not for drafting notes |
| `condition-invalid` | Covered list items before the first heading | Does not cover them |
| `anchor-misplaced` | Also an `#id` after an `{{include:}}` | Reported as `include-not-alone` |

*Migration:* give every `{{include:}}` a paragraph of its own, with blank lines around it.

#### For implementers

The released renderer (0.9.0) does not expand includes. The released validator (0.6.0) reads them, each file
on its own, and already reports a first heading below level 1; it needs `include-not-alone`, the new case of
`list-suspicious`, and conditions on list items before the first heading.

#### Files touched

- `spec/legaldown-spec.md` §2.3, §4.1, §4.4, §5.3, §5.6, §5.7, §8.2, §8.4, §11.4, §12.2, §12.3, §13.2, §13.8,
  §14.2, §15.3, §15.7.2,
  §16.2, §16.7, §16.11, §16.12, §17.2, §17.3, §17.4
- `llm/legaldown-spec-llm.md`, `CONTRIBUTING.md`
- `fixtures/invalid/{include-not-alone,heading-skip,list-suspicious,anchor-misplaced}`,
  `fixtures/valid/{include-paths,preamble-conditions}`, `fixtures/assembly/removal`,
  `fixtures/coverage.json`, `fixtures/README.md`

### References to list items and paragraphs

Two lists in one section both begin with (a), so "Termination under 1(a)" could mean two clauses, and no
tool said so. When paragraphs were numbered, the reference left the paragraph out: "čl. 5 odst. 2 písm. a)"
could not be printed. Where a style did not number the target, the reference named the whole section
instead, which changes what the contract says.

#### Added

- **§13.3** A table defines what a reference prints for a section, a paragraph, and a list item.
- **§13.3** A reference that fits two places draws a Warning.
- **§13.3, §13.7** The style template sets how a reference prints paragraph numbers and items, so a Czech
  style can print "5 odst. 2 písm. a)".
- **§13.1, §13.2** All five heading levels of each numbering scheme, list levels 4 and 5, and what
  follows (z).

#### Changed

- **§13.3** When paragraphs are numbered, an item's designation begins with the paragraph before its list:
  5.2(a).
- **§13.2** A list that holds the target of a reference is always enumerated, whatever the style.
- **§13.3** A reference to a paragraph without a number is an Error and prints `[BROKEN REF: id]`.
- **§13.2** Numbers of the form 5.1, 5.2, … are used for paragraphs or list items, not both, and run
  through the whole section. In a section with subsections, which need these numbers, paragraphs are
  numbered (1), (2), ….
- **§13.2** Under the mixed scheme, lists continue the sequence of the headings, so 1(a)(a) becomes
  1(a)(i).

#### Validation changes

| Rule | Before | After |
|---|---|---|
| `ref-ambiguous` | — | New Warning: the printed designation of a reference fits two places |
| `ref-not-enumerated` | Warning, for items and paragraphs | Error, for paragraphs only |

#### For implementers

The released renderer (0.9.0) needs `ref-ambiguous`, the Error for paragraphs, and the paragraph number in
item references. It repeats the list sequence after three levels instead of five. Its built-in
`continental` style gives list items numbers of the form 1.1 in sections that have subsections, and
begins again at 1.1 in every list of a section; both are no longer allowed. A validator without a style
template reports neither rule, because it cannot know how paragraphs are numbered.

#### Files touched

- `spec/legaldown-spec.md` §6.3, §13.1, §13.2, §13.3, §13.7, §13.8, §16.3, §17.2, §17.3
- `llm/legaldown-spec-llm.md`
- `fixtures/invalid/ref-ambiguous`, `fixtures/invalid/ref-not-enumerated`,
  `fixtures/valid/anchors-and-refs`, `fixtures/coverage.json`, `fixtures/README.md`
- `examples/README.md`

### Attachments follow the rules of the main body

The specification did not say how the headings of an attachment are numbered. They start at `##`, so
the first could print as 1, 0.1, or 9.1. The content of attachments was exempt from the structure
checks. A reference into an attachment printed the English word "Section", next to the word the author
had written. A PDF attachment could be missing from the output without any notice.

#### Changed

- **§12.4** The title of an attachment counts as its level 1 heading. Every check of body content
  applies to attachment files, and text before the first `##` may carry anchors.
- **§13.8** Numbering restarts in every attachment, so its `##` headings are 1, 2, 3. A style template
  can no longer continue the numbers of the main body.
- **§13.3** A reference between the main body and an attachment prints the number first and then the
  title: "Section 2 (Schedule A: Service Description)". No word is generated.
- **§12.4, §13.8** A renderer inserts a slip sheet with the title and file name for each attachment
  that is not a LegalDown file, or its content. When a style template turns slip sheets off, the
  renderer emits a Warning that names each attachment left out.
- **§13.8** A reference to a place before the first heading of an attachment prints the item path or
  paragraph number alone.
- **§14.2** Linked translations declare the same attachment ids in the same order, and their LegalDown
  attachment files match like the documents themselves.

#### Validation changes

| Rule | Before | After |
|---|---|---|
| All other checks of body content | Not stated for attachment files | Apply to them |
| `translation-anchor-mismatch`, `translation-hierarchy-mismatch`, `translation-def-mismatch`, `translation-implicit-id` | Attachments not mentioned | Also cover attachment ids, their order, and LegalDown attachment files |

*Migration:* begin the headings of an attachment file with `##`.

#### For implementers

The released validator and renderer (0.6.0 and 0.9.0) do not read attachment files. A renderer that
does needs the numbering and the reference form above. The released renderer prints a slip sheet for
every attachment, but adds the heading "Attachments" and the word "File:", which are no longer allowed.

#### Files touched

- `spec/legaldown-spec.md` §3.9, §4.1, §5.7, §6.3, §12.3, §12.4, §13.3, §13.8, §14.2, §14.3, §16.2,
  §16.7, §16.10, §17.3, §17.4
- `llm/legaldown-spec-llm.md`
- `fixtures/invalid/heading-skip`, `fixtures/invalid/translation-implicit-id`,
  `fixtures/invalid/translation-anchor-mismatch`, `fixtures/invalid/translation-hierarchy-mismatch`,
  `fixtures/valid/attachment-content`, `fixtures/README.md`

### Stable identifiers and matching definitions

Assembly writes an identifier on a heading whose automatic identifier would change. Writing one can
change the identifier of another heading, for example with the headings `Fees` and `Fees 2`, and then a
reference to that heading no longer resolved. In linked translations, a definition could be conditional in
one language and permanent in the other.

#### Changed

- **§5.5** One rule for all documents: a heading takes the lowest suffix whose result is not taken by an
  explicit anchor or an earlier heading.
- **§15.7.2** Step 7 repeats until every heading has the identifier it had in the template. It says
  where the identifier goes on a heading with closing `#`.
- **§14.2, §14.3** Linked templates declare each definition under the same conditions.
- **§15.7.4** The assembly guarantee states its scope. It covers Errors that depend on the document
  alone, not the final option, added checks, or the style template.

#### Validation changes

| Rule | Before | After |
|---|---|---|
| `translation-template-mismatch` | Did not compare the conditions of definitions | Error where they differ |

#### For implementers

The released assembler (0.6.0) runs step 7 once and leaves `# Fees 2` without its identifier in
`fixtures/assembly/identifier-chain`. The released validator does not perform bilingual validation, so
it does not report `translation-template-mismatch` at all.

#### Files touched

- `spec/legaldown-spec.md` §5.5, §14.2, §14.3, §15.7.2, §15.7.4, §16.7
- `llm/legaldown-spec-llm.md`
- `fixtures/assembly/identifier-chain`, `fixtures/invalid/translation-template-mismatch`,
  `fixtures/README.md`

### What takes the place of removed text

Deleting a drafting note or a conditional clause could change the text around it. A removed list item
between a paragraph and a `---` line turned the paragraph into a heading. A removed paragraph between
two numbered lists joined them, so the second list was numbered on from the first. Removing a marker
could also bring the marker before it to life.

#### Added

- **§15.7.2** Step 2 says what takes the place of removed text: nothing between items of one list, a
  `<!-- -->` line where two lists would join, and otherwise one empty line.
- **§15.3** A unit has at most one marker. A marker after another marker, or without text before it, is
  literal text.
- **§15.3** A `{when=...}` that is not a condition is an Error. Before, it drew a Warning, the clause was
  present for every answer, and the marker was printed.
- **§15.3** The same Error covers mistyped markers such as `{when = fixed}`, `{when: fixed}`, and `{fee
  when=fixed}`, and a condition on a text that becomes a link reference definition when the marker is
  deleted.
- **§2.1, §15.7.2** The byte order mark and line endings: a byte order mark is ignored, assembly keeps
  existing line endings, and added lines end like the first line of the file.

#### Changed

- **§15.7.2** Step 3 deletes a line that held only a condition. The blank line it left behind changed
  the spacing of a list.

#### Validation changes

| Rule | Before | After |
|---|---|---|
| `anchor-misplaced` | Did not cover a second marker; covered `{when=...}` | Also a marker after another marker, or without text before it; no longer a marker that holds `when=` |
| `condition-invalid` | Only the question and value named | Also `{when=...}` that is not a condition, mistyped markers, and a text that becomes a link reference definition without its marker |

#### For implementers

The released assembler (0.6.0) leaves no separator and no empty line, so it does not produce the
expected output of `fixtures/assembly/removal`. In `{#fee} {when=fixed}`, the released tools still apply
the condition and report only `{#fee}`, as a Warning; now the whole is an Error. They do not report the
case `link-label`, and report `misplaced` as `anchor-misplaced`.

#### Files touched

- `spec/legaldown-spec.md` §2.1, §5.7, §15.3, §15.7.2, §16.2, §16.12
- `llm/legaldown-spec-llm.md`
- `fixtures/assembly/removal`, `fixtures/invalid/condition-invalid`, `fixtures/README.md`

### Where blanks and choices may stand

The insertion rules listed the characters permitted next to a blank. The list rejected ordinary text,
such as `„{{placeholder: name}}“` and `{{placeholder: rate}}%`, and still let harmful cases through.
A template line `<b {{placeholder: x}} >` became an HTML tag once it was filled, and the text in it
disappeared. An empty phrase before a comment printed the comment. An answer such as `AT&T` in one
blank could make the next blank invalid.

#### Changed

- **§15.7.3** lists what is forbidden instead of what is permitted. An insertion does not touch
  certain brackets and does not follow an unfinished construct in its paragraph. It touches emphasis
  marks only to begin or end a whole emphasis, as in `**{{placeholder: name}}**` or
  `(„**{{placeholder: name}}**“)`. The rules apply to `{{choose:}}` and to
  `text` blanks only, because other blanks become directives.
- **§15.7.3** adds rules for table rows and for lines that an empty phrase can leave empty. A phrase
  of spaces counts as empty, and such a line is never the first line of a paragraph.
- **§15.7.3** The check of line starts is a table of patterns that looks at the filled line alone.
  Before, it depended on whether the construct could begin there, and implementations could differ.
- **§15.7.3** An `&` in an answer is escaped unless a space, a tab, or the end of the line follows it.
- **§15.7.3** A filled line keeps exactly the spaces at its start and end that the template line had.
  Removing them could move text in or out of a list item, or lose a hard line break.
- **§15.7.2** Step 5 also deletes a line of a block quote that a choice leaves with only `>`. The line
  after a deleted line is no longer checked, because the new rules make that unnecessary.
- **§15.7.1** A `text` answer contains no control characters except tabs, and no whitespace of any kind
  at its start or end.
- **§15.7.2, §15.8** The output check runs without the final option, and a renderer does not render the
  output of a failed assembly as a document.

#### Validation changes

| Rule | Before | After |
|---|---|---|
| `insertion-boundary` | A list of permitted neighboring characters | A list of forbidden positions (§15.7.3) |

*Migration:* most templates need no change. To make a whole paragraph or list item optional, give it a
condition instead of an empty phrase. Begin and end a table row that holds a blank with `|`.

#### For implementers

The released validator and assembler (0.6.0) implement the previous list and the previous line-start
check. They reject `fixtures/valid/insertion-positions` and the template of
`fixtures/assembly/insertion-positions`, and do not report the cases `table-row`, `unfinished-tag`,
`empty-list-item`, `empty-first-line`, and `empty-before-comment` of `insertion-boundary`.

#### Files touched

- `spec/legaldown-spec.md` §11.4, §15.5, §15.7.1, §15.7.2, §15.7.3, §15.8, §16.12
- `llm/legaldown-spec-llm.md`
- `fixtures/invalid/insertion-boundary`, `fixtures/valid/insertion-positions`,
  `fixtures/assembly/insertion-positions`, `fixtures/assembly/draft-and-line-starts`,
  `fixtures/README.md`

### A safety net for assembly

A template without Errors is meant to assemble into a document without Errors, but nothing told an
assembler to check. When a case slipped through, the faulty document was delivered as a success.

#### Added

- **§15.7.2** Step 9, the output check: an assembler validates the document it has produced, and an
  assembly whose output has an Error has failed. A template with Errors is refused.
- **§15.7.4** states what the check cannot find: a fault that is not an Error.
- **§15.8, §17.6** repeat the duty for rendering with answers and for the Assembly capability.

No rule is new, and the output of a successful assembly is unchanged.

#### For implementers

The released assembler (0.6.0) refuses a template only for Errors in the template rules; it must
refuse it for every Error, such as `ref-broken`. It must also add the output check.

#### Files touched

- `spec/legaldown-spec.md` §15.7.2, §15.7.4, §15.8, §17.6
- `llm/legaldown-spec-llm.md`, `fixtures/README.md`

### Money, durations, and the language of values

A currency code the renderer did not know replaced the whole amount: `{{money: 5000, currency=XBT}}`
was printed as `[UNKNOWN CURRENCY: XBT]`, at Warning level. A style template could supply a missing
currency, so the same source could state a debt in dollars at one firm and in euros at another.
Nothing prohibited converting 30 days to a month, and nothing tied the words in a formatted value to
the document's language, so an English contract could contain "30 Tage".

#### Changed

- **§10.1** Words in formatted values are in the document's `language`. The locale chooses only the
  region and format. A renderer that lacks the language uses canonical forms and warns.
- **§10.2** Styles should not default to numeric dates with an ambiguous order of day and month.
- **§10.3, §13.5** An unknown currency is printed as written after the amount, still with a Warning.
  An amount without a currency is printed alone.
- **§10.5** Durations are never converted. `D` means calendar days. Months and years take whole
  numbers.

#### Removed

- **§10.3** The default currency of a style template or renderer configuration.
- **§13.5** The marker `[UNKNOWN CURRENCY: CODE]`, for amounts and for blanks.

#### Validation changes

| Rule | Before | After |
|---|---|---|
| `money-missing-currency` | Warning unless a default was configured | Warning always |
| `duration-invalid-value` | Fractional months and years accepted | Error |

#### For implementers

The released renderer (0.9.0) already formats English, Czech, and German values in the document's
language. It must drop `[UNKNOWN CURRENCY]`, stop using English for a language it does not support,
and refuse a locale in another language. The validator (0.6.0) must reject fractional months and
years, in directives and in assembly answers.

#### Files touched

- `spec/legaldown-spec.md` §10.1, §10.2, §10.3, §10.5, §13.5, §13.7, §16.5
- `llm/legaldown-spec-llm.md`
- `fixtures/invalid/duration-invalid-value/fractional-months`,
  `fixtures/invalid/money-missing-currency`, `fixtures/valid/durations`

### Lists and quoted text

A paragraph that begins with `31. prosince 2026` is a list in CommonMark, and because list numbers
are replaced at render time, it was printed as `1. prosince 2026`, or with another number, without a
diagnostic. For the same reason, a clause quoted from another agreement lost its own numbering. And
when assembly removed the first item of an ordered list, `2.` directly after paragraph text no longer
began a list, so the items ran into the paragraph.

#### Added

- **§8.2** Accidental lists: how to write a paragraph that begins with a number or a hyphen, and a
  Warning for lists that look accidental.
- **§8.4** The content of a block quote is reproduced as written: list numbers and delimiters are
  kept, bullets stay bullets, and headings are not sections. This is the one exception to "no
  hardcoded numbers in source" (§1.2).
- **§15.7.2** Step 2 renumbers the remaining items of an ordered list that loses some of them, and
  fills a shorter number with leading zeros so that nested content keeps its place.

#### Changed

- **§8.2** The blank line before and after a list is recommended (SHOULD) instead of required. The
  requirement had no rule id, so nothing reported a violation; `list-suspicious` now does.

#### Validation changes

| Rule | Before | After |
|---|---|---|
| `list-suspicious` | — | Warning, Core |

#### For implementers

The released reference tools (validator 0.6.0, renderer 0.9.0) need three changes: the new Warning,
renumbering during assembly, and rendering of block quotes as written.

#### Files touched

- `spec/legaldown-spec.md` §1.2, §1.3, §8.2, §8.4, §13.2, §15.7.2, §16.2
- `llm/legaldown-spec-llm.md`, `README.md`, `CONTRIBUTING.md`
- `fixtures/invalid/list-suspicious`, `fixtures/valid/lists`, `fixtures/valid/quoted-text`,
  `fixtures/assembly/ordered-lists`, `fixtures/coverage.json`, `fixtures/README.md`

### Text that disappears

Five ordinary slips changed the text of a contract without a sufficient diagnostic. A clause
written directly below a drafting note, with no blank line, is part of the note in CommonMark, and
assembly deleted it. A comment that begins a line takes the rest of the line with it, and one that is
never closed takes the rest of the document. A comment opened inside a paragraph and never closed
does the opposite: it is ordinary text, so a private note was printed in the contract. A line such as
`[Note]: TBC` is a link reference definition in CommonMark, which prints nothing. GFM drops every
table cell beyond the width of the header, so an unescaped `|` lost the rest of its row.

#### Added

- **§8.6** Comments must be closed, and a comment that begins a line is not followed by text.
- **§15.6** A drafting note stands at the top level of its file, and every line of it begins with
  `>`. Notes inside list items and other block quotes also had no defined removal.
- **§8.7** Link reference definitions are not allowed; links are written inline.
- **§9.1** A table row has no more cells than the header row. It may have fewer.

#### Changed

- **§15.7.3** A placeholder or choice must not stand in a paragraph where a link reference definition
  could form, including one spread over several lines or completed by an empty phrase. The previous
  text covered only a line that already is a definition.

#### Validation changes

| Rule | Before | After |
|---|---|---|
| `comment-malformed` | — | Error, Core |
| `drafting-note-invalid` | — | Error, Core |
| `link-definition` | — | Error, Core |
| `table-excess-cells` | — | Error, Core |
| `insertion-boundary` | On a line that is a link reference definition | In a paragraph where one could form |

#### For implementers

None of the four new rules is in the released reference validator (0.6.0), so their cases fail there.
It already applies the wider `insertion-boundary` check. No rule
can detect a recital that a `>` line joins to a drafting note, so §15.6 states it as a duty of the
author.

#### Files touched

- `spec/legaldown-spec.md` §1.3, §8.6, §8.7, §9.1, §11.4, §15.6, §15.7.3, §16.2, §16.12
- `llm/legaldown-spec-llm.md`
- `fixtures/invalid/comment-malformed`, `fixtures/invalid/drafting-note-invalid`,
  `fixtures/invalid/link-definition`, `fixtures/invalid/table-excess-cells`,
  `fixtures/invalid/insertion-boundary/link-definition`, `fixtures/valid/comments-and-notes`,
  `fixtures/valid/brackets-and-tables`, `fixtures/coverage.json`, `fixtures/README.md`

### Parsing foundation

§1.3 claimed that LegalDown is a superset of CommonMark in which every CommonMark construct is
valid. It is not: level 6 headings, skipped levels, formatted headings, and remote images are
Errors, and the pipe tables of §9 are not part of CommonMark at all. No CommonMark version was
named, and nothing said which construct wins where Markdown and LegalDown overlap, so two
implementations could read a backtick inside a directive value, or a `|` inside a directive in a
table, differently.

#### Changed

- **§1.3** LegalDown is based on CommonMark 0.31.2 plus the GFM table extension, and no other GFM
  extension. Its restrictions are listed.
- **§11.4** defines the processing order: frontmatter, blocks, table cells, one left-to-right inline
  scan in which the construct that starts first wins, markers, remaining inline constructs.
- **§11.4** Directives are not recognized in raw HTML, autolinks, link or image destinations and
  titles, or link reference definitions. In autolinks, destinations, and titles they draw
  `brace-stray`, because the directive source would otherwise become part of a URL unnoticed.
- **§9.1** A `|` inside a table cell is written `\|`, also within a directive or a code span.
- **§8.7** A bare URL without angle brackets is plain text, as in CommonMark.

#### Validation changes

| Rule | Before | After |
|---|---|---|
| `brace-stray` | A `{{` that begins no directive | Also a directive in an autolink or a link or image destination or title (Warning, unchanged) |

#### For implementers

The released reference validator (0.6.0) follows this order for code spans, code blocks, comments,
and table cells. It still recognizes directives inside inline HTML tags, autolinks, link titles,
link reference definitions, and destinations written in `<…>`, and reports them as ordinary
directives. It does not report a directive in any link destination as `brace-stray`.

#### Files touched

- `spec/legaldown-spec.md` §1.3, §5.7, §8.7, §9.1, §11.4, §16.2
- `llm/legaldown-spec-llm.md`
- `fixtures/valid/parsing-order`, `fixtures/invalid/directive-malformed/table-pipe`,
  `fixtures/invalid/brace-stray/link-destination`,
  `fixtures/invalid/brace-stray/link-destination-brackets`, `fixtures/invalid/ref-broken/not-a-link`

### Fixture corrections

A review of the corpus against the specification found expectations that a conforming validator
could not meet, or that described the case wrongly. No rule, severity, or fixture document changes.

#### Changed

- `party-name-duplicate` expected line 10, the entry of a side; the repeated party name is on
  line 12.
- `attachment-id-duplicate` expected line 8, the `title` line; the repeated `id` is on line 7, the
  line its sibling fixtures assert.
- `translation-implicit-id` started from the primary document and expected a diagnostic in the
  translation, yet was marked `core`, a level that opens no other file (§17.2). Its `entry` is now
  the translation itself.
- `party-name-malformed` and `side-name-malformed` cited §16.6; the rules are defined in §16.5.
- The note of `placeholder-type-invalid` omitted `duration`, supported since 0.2 (§10.7).
- `fixtures/README.md` documents the `file` key of a diagnostic, which 33 expectations already use.

#### Files touched

- `fixtures/README.md` and the six expectation files named above

---

## [0.2] — 2026-09-23

The template release. Templates could hold fillable blanks in 0.1, but nothing else a template
needs: a template that said one thing to a consumer and another to a business had to be split in
two, drafting guidance lived in HTML comments that no rendered review ever showed, and turning a
template into a document was left to whichever tool did it. That put the most valuable part of a
template — its logic — outside the format
([#38](https://github.com/ForLegalAI/LegalDown/issues/38)). 0.2 brings it in, as a new §15, while
keeping templates simple, language-neutral, and deterministic. The design and its rationale are
recorded in [`proposals/templates.md`](proposals/templates.md); where the proposal and the
specification differ, the specification is normative.

> **Breaking changes.** Most 0.1 documents are unaffected. The following now draw Errors or
> Warnings they did not draw in 0.1 — see *Migration* below:
>
> - one placeholder id fixing two different currencies or units (`placeholder-type-inconsistent`)
> - a placeholder in a date field that is not the whole value or not of type `date`
>   (`metadata-date-invalid`, `date-of-birth-invalid`), or in a file path, attachment `id`,
>   language code, or `field_types` (`placeholder-in-structural-field`)
> - a blank glued to Markdown punctuation — `&`, `<`, `**`, a link target — in a draft
>   (`insertion-boundary`)
> - an `#id` on a paragraph that holds only an `{{include:}}` (ignored, `anchor-misplaced`)
>
> **Renumbering.** Sections 15–18 are now 16–19 (Validation, Conformance Levels, Complete Examples,
> Roadmap). Rule ids are unchanged, so fixture directories and rule suppressions keep working;
> citations of section numbers need updating.

### Added

**Templates (§15).** A template is an ordinary LegalDown document that declares `questions`,
carries a `when=` condition, or contains a `{{choose:}}` directive.

- **Questions (§15.2).** Optional frontmatter `questions`. Value questions (`text`, `date`,
  `money`, `duration`) give a placeholder of the same id a `prompt` and a `default`; decision
  questions (`boolean`, `choice`) drive conditions and inline choices. A placeholder's omitted
  `type` now defaults to its declared question's type.
- **Conditions (§15.3).** `when=` on the existing anchor marker — `{#id when=q}`, `when=!q`,
  `when=q:value`, `when=!q:value` — on whole units only: sections (with their subsections), list
  items, top-level and preamble paragraphs, `{{include:}}` paragraphs, and attachments
  (`attachments[].when`). One test per marker, with no expression language; nesting combines
  conditions. The syntax uses no English words.
- **Alternatives and reference safety (§15.4).** Units whose conditions can never both hold MAY
  share an identifier, so an either/or clause keeps one reference target. Every `{{ref:}}`,
  `{{term:}}`, and `{{attach:}}` must resolve under every combination of answers.
- **Inline choices — `{{choose:}}` (§15.5).** A plain-text phrase chosen by a decision; every
  possible answer must be listed, so a new choice value cannot silently drop text.
- **Drafting notes (§15.6).** `> [!DRAFTING]` block quotes: guidance for the template user, shown
  in template views and removed on assembly. A look-alike marker draws a Warning.
- **Assembly (§15.7).** A byte-deterministic transformation of a template and an answers set into
  an ordinary LegalDown document: defined answer forms (§15.7.1), an eight-step procedure
  (§15.7.2), escaping and insertion boundaries so answers are inserted as literal text (§15.7.3),
  and identifier preservation. **A template without Errors assembles without Errors for every
  valid answers set** (§15.7.4). Drafts are filled by the same procedure; unanswered blanks keep
  their declared type.
- **Template view (§15.8)** for rendering a template without answers, and the **final check**
  (§15.9), a validation option that rejects any blank, drafting note, or template construct left
  in a document meant for signature.
- **Includes and attachment files in templates (§15.3).** Kept simple so every fragment has one
  place and one condition: `{{include:}}` only in the template's own body, each fragment included
  once, no conditions or drafting notes in fragments, explicit heading identifiers there.
- **Bilingual templates (§14.2).** Linked templates share questions, defaults (a `text` default is
  translated but present in every language or none), placeholders, conditions, and `{{choose:}}`
  parameter names, so one answers set assembles every language version to the same state.
- **Assembly capability (§17.6)**, claimable alongside any conformance level. Templates with
  includes, LegalDown attachment files, or `translations` need Full.
- **`duration` placeholder type (§10.7).**

**Conformance corpus.**

- Fixtures for every new rule id; the corpus now accounts for all 116 rule ids (113 with fixtures).
- `fixtures/assembly/` — six byte-exact cases (template + answers set → expected output),
  including a multi-file case with an `expected/` output tree and a `case.json` level.
- `verify.py` checks assembly cases, `requires_capability` / `requires_config`, `case.json`
  levels, and the total rule count.

### Changed

- Uniqueness of section identifiers, anchors, attachment ids, and definition ids — and
  auto-generated identifier collisions — applies only between declarations that can appear
  together (§5.2, §5.4, §5.5, §7.2), which is what lets alternatives share an identifier.
- Repeated occurrences of one placeholder id that fix a `currency` or `unit` must fix the same
  one, in every document (§10.7) — previously only a SHOULD.
- A placeholder in a frontmatter date field must be the whole value and of type `date`, and
  placeholders are not allowed in file paths, attachment `id`/`when`, language codes, or
  `field_types`, which a filled-in value could break (§3.10, §16.6).
- `{{placeholder:}}` and `{{choose:}}` must be kept apart from Markdown punctuation they could
  combine with, in templates and drafts alike (§15.7.3, `insertion-boundary`).
- An `#id` on a paragraph that holds only an `{{include:}}` is ignored with `anchor-misplaced`, in
  any document: the paragraph is replaced by its fragment, so it is not a reference target
  (§12.2). A `when=` in the same marker still applies in a template.
- `{when=...}` markers outside a condition position, and markers repeating an attribute, draw
  `anchor-misplaced`. In a template, a `{when=}`-only marker is allowed on a preamble paragraph;
  in any other document it remains literal text (§5.7).
- Anchor and condition markers are excluded from heading text for identifier generation (§4.2,
  §5.3) and are not recognized inside code or comments (§11.4).
- "Template" now always means a document template (§15); presentation settings are called the
  **style template** throughout (§5.7, §6.2–§6.3, §7.2, §10, §13, §16.3, §19).

### Validation changes

| Rule | Before | After |
|---|---|---|
| `question-invalid`, `placeholder-question-mismatch`, `condition-invalid`, `condition-reference-unsafe`, `choose-invalid`, `drafting-note-def`, `def-term-variable` | — | Error (Core) |
| `question-unused`, `condition-never-true`, `drafting-note-unrecognized` | — | Warning (Core) |
| `template-fragment-invalid` | — | Error (Core; Full where it reads another file) |
| `insertion-boundary` | — | Error (Core; Full where it reads a fragment) — templates and drafts |
| `answer-missing`, `answer-invalid` | — | Error (Assembly) |
| `answer-unknown` | — | Warning (Assembly) |
| `placeholder-unfilled`, `template-construct-present` | — | Error (final option only) |
| `translation-template-mismatch` | — | Error (Full) |
| `placeholder-type-inconsistent` | Same effective type | Also the same fixed `currency`/`unit` (previously a SHOULD with an optional Warning) |
| `placeholder-in-structural-field` | Side/party names, `type`, `document_type`, `legaldown`, structure | Adds anything inside `questions`, file paths, attachment `id`/`when`, language codes, `field_types` |
| `metadata-date-invalid`, `date-of-birth-invalid` | Any placeholder exempt | Exempt only when the placeholder is the whole value and of type `date` |
| `placeholder-type-invalid` | `text`, `date`, `money` | Adds `duration` |
| `duration-invalid-unit` | `{{duration:}}` only | Also a `type=duration` placeholder's `unit` |
| `anchor-misplaced` | Misplaced `{#id}` | Also `{when=...}`, repeated attributes, and an `#id` on an include-only paragraph (ignored) |
| `anchor-duplicate`, `def-duplicate-id`, `def-autogen-collision`, `attachment-id-duplicate`, `attachment-id-collision`, `attachment-anchor-duplicate`, `include-anchor-duplicate` | Any duplicate | Duplicates between declarations that can appear together |
| `anchor-autogen-collision` | Suffixes in document order | Headings that can never appear together do not collide (§5.5) |
| `include-heading-skip` | Combined document | Also under every combination of answers deciding which conditional includes are present |

### Migration from 0.1

- **Two currencies on one blank.** If `{{placeholder: fee, type=money, currency=EUR}}` and
  `{{placeholder: fee, type=money, currency=USD}}` both appear, pick one currency or use two ids.
- **Placeholders in frontmatter.** Write a date field's placeholder as the whole value with
  `type=date` (`effective_date: "{{placeholder: effective-date, type=date}}"`). Move any
  placeholder out of file paths, attachment ids, language codes, and `field_types`.
- **Blanks next to punctuation.** Separate a blank from `&`, `<`, `\`, `!`, `]`, emphasis markers,
  or a link target with a space or ordinary punctuation (§15.7.3 lists what is allowed).
- **Anchored include lines.** Move an anchor on an `{{include:}}`-only paragraph to a heading
  inside the fragment, and point `{{ref:}}` there.
- **Section citations.** References to "§15"–"§18" of 0.1 are now §16–§19.
- **Declared version.** Documents MAY declare `legaldown: "0.2"`; 0.1 documents that pass the
  points above remain valid unchanged.

### Files touched

- `spec/legaldown-spec.md` — new §15 Templates; new §16.12 and §17.6; updates across §1.3, §3,
  §4–§8, §10–§14, §16–§17, §19; sections 15–18 renumbered 16–19; version 0.2
- `llm/legaldown-spec-llm.md` — new Templates section; directives, identifiers, validation summary,
  and "Not in the language" updated
- `fixtures/` — rule fixtures for every new rule id, `assembly/` cases, `verify.py`,
  `coverage.json`, README
- `examples/advanced/` — `template/` reworked as a full template with an answers set and a
  conditional LegalDown attachment; the other advanced examples declare `legaldown: "0.2"`;
  `examples/README.md`
- `README.md`, `CONTRIBUTING.md` — templates overview, version, section numbers, fixture guidance
- `proposals/templates.md` — the design proposal
- `.gitattributes`, `.gitignore` — YAML normalized to LF; Python caches ignored

---

## [0.1] — 2026-08-14

First published version of the LegalDown specification. Everything below is new.

### The format

- **Document model (§2, §4).** UTF-8 plain text with the `.lgd`, `.legaldown`, or `.legal.md`
  extension: optional YAML frontmatter followed by a body of CommonMark. Heading levels 1–5 define
  the provision hierarchy; content before the first heading is an unnumbered preamble.
- **Metadata (§3).** Parties are organized under named **sides**, each holding one or more party
  objects typed `legal_entity` or `natural_person`, with representatives, identification numbers,
  and addresses. Also: `document_type` (`contract`, `unilateral_act`, `collective_act`),
  `effective_date`, `governing_law`, `language`, `translations`, `authoritative`, `amends`,
  `supersedes`, `attachments`, `field_types`, and an optional `legaldown` version declaration.
  Unknown fields are ignored, so organizations can carry their own metadata.
- **Identifiers and anchors (§5).** Stable `{#id}` anchors on headings, list items, and top-level
  paragraphs, in one shared anchor namespace with attachment ids. Identifiers omitted on headings
  are auto-generated by a **fully deterministic** algorithm, so independent implementations produce
  the same id for the same text.
- **Cross-references (§6).** `{{ref:}}` resolves to the section number generated at render time —
  never written in source — and hyperlinks to its target. `{{attach:}}` references declared
  attachments.
- **Definitions (§7).** A term is written in quotation marks with `{{def:}}` immediately after it,
  anywhere in the document — in a definitions article or inline at first use. `{{term:}}` references
  it, optionally with a `label` for grammatical inflection. Eight quotation-mark pairs are accepted,
  covering the major Western legal languages.
- **Directives (§10, §11).** A formal grammar with quoted values, escaping, and defined recognition
  contexts, plus the typed field specs: `{{date:}}`, `{{money:}}`, `{{duration:}}`, `{{party:}}`,
  `{{side:}}`, `{{field:}}`, and `{{placeholder:}}` for fillable blanks in templates.
- **Composition (§12).** `{{include:}}` splices body-only fragments; attachments are declared in
  frontmatter and rendered after the main body. Both use the same fragment model.
- **Rendering (§13).** Numbering schemes, list enumeration, style templates, and the resolution
  rules for every directive — including the bracketed failure markers (`[BROKEN REF: …]`,
  `[UNDEFINED: …]`) that keep an unresolved reference visible instead of silent.
- **Bilingual documents (§14).** One file per language linked by `translations`, with
  `authoritative` marking the primary. A translation is a secondary document: identifiers originate
  in the primary and are mirrored explicitly.
- **Validation (§15).** 98 checks across structure, references, definitions, field specs, metadata,
  bilingual sets, amendments, attachments, and includes — each with a severity (Error / Warning /
  Info) and a **stable rule id** that implementations report and users can filter on.
- **Conformance levels (§16).** Core (parse and validate one document), Rendering (Core plus
  rendered output), Full (Rendering plus all multi-file processing). An implementation must never
  silently skip a check it cannot perform.
- **Roadmap (§18).** Deliberate deferrals are recorded in the specification itself, so their
  absence reads as a decision rather than an oversight.

### Repository

- [`spec/legaldown-spec.md`](spec/legaldown-spec.md) — the specification.
- [`llm/legaldown-spec-llm.md`](llm/legaldown-spec-llm.md) — a condensed reference for language
  models reading or authoring LegalDown.
- [`examples/`](examples) — working documents in two tiers: the specification's own examples, and
  an advanced tier exercising every feature, with a table mapping each feature to a live example.
- [`fixtures/`](fixtures) — the conformance corpus: one case per validation rule paired with the
  diagnostic a conforming validator must produce, plus a self-check script.
- [`CONTRIBUTING.md`](CONTRIBUTING.md) — design commitments, the pull request checklist, and how to
  propose a change.

### Known limitations

Recorded in §18 and deferred to a later version: qualified cross-document references for
amendments, a `{{meta:}}` directive for inserting frontmatter values into body text, structured
`adopted_by` for collective acts, template-generated attachment labels, a structured signature
model, template-supplied reference label words, and a machine-readable export format.

[Unreleased]: https://github.com/ForLegalAI/LegalDown/compare/v0.3...HEAD
[0.3]: https://github.com/ForLegalAI/LegalDown/releases/tag/v0.3
[0.2]: https://github.com/ForLegalAI/LegalDown/releases/tag/v0.2
[0.1]: https://github.com/ForLegalAI/LegalDown/releases/tag/v0.1
