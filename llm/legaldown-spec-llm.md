# LegalDown Spec — LLM Reference

LegalDown is a plain-text markup language for legal documents, including contracts, unilateral acts, and collective acts. It is based on CommonMark 0.31.2 plus GFM tables (no other GFM extension), with legal-specific directives and some restrictions. This document is a condensed technical reference for reading, understanding, and generating LegalDown documents.

This reference covers the current draft, which corrects **v0.2** (templates are §15 of the specification). Full specification: [`spec/legaldown-spec.md`](../spec/legaldown-spec.md). Working documents: [`examples/`](../examples) (simple and advanced tiers, with a feature-coverage table). Conformance corpus: [`fixtures/`](../fixtures) (cases for the validation rules with their expected diagnostics).

## File Format

- Extension: `.lgd` or `.legaldown` (`.legal.md` for Markdown tooling compatibility)
- Encoding: UTF-8, without a byte order mark
- Line endings: LF preferred, CRLF accepted
- File-reference paths (includes, attachments, `amends.file`, `supersedes.file`, `translations`, images) must be **relative** and carry no URI scheme (`https://`, `file://` count as absolute → Error; remote resources are never fetched). When a document root is configured, paths must also resolve inside it (escaping it is an Error); there is **no default root**, so without configuration `../shared/x.lgd` is fine. Both checks are lexical (Core level); existence checks are Full, and with a root a file is read only if it still lies inside after symbolic links are followed. Separate folders with `/`, never `\` (Error); paths are used as written (`%20` is not a space)

## Document Structure

A document has two parts in order:

1. **Frontmatter** (optional) — YAML metadata block delimited by `---`
2. **Body** (required) — LegalDown markup

## Frontmatter

YAML block at the top of the file:

```yaml
---
legaldown: "0.2"                        # OPTIONAL: spec version targeted
title: Document Title                    # REQUIRED
subtitle: Optional Subtitle             # OPTIONAL
version: 1.0                            # OPTIONAL
document_type: contract                 # OPTIONAL: contract | unilateral_act | collective_act
effective_date: 2026-02-01              # OPTIONAL, YYYY-MM-DD
field_types:                            # OPTIONAL: custom {{field:}} type declarations
  invoice-id: Invoice identifier
  case-number: Court case reference number
sides:                                  # RECOMMENDED
  - name: providers
    label: Providers                    # OPTIONAL
    parties:
      - name: acme-corporation          # REQUIRED, unique identifier
        label: Acme                     # OPTIONAL
        type: legal_entity              # REQUIRED
        legal_name: Acme Corporation    # REQUIRED
        identification_number: ID-123   # RECOMMENDED for legal_entity
        address: Full Address           # RECOMMENDED
        representatives:                # RECOMMENDED for legal_entity
          - name: Person Name           # REQUIRED
            title: Role Title           # OPTIONAL
  - name: clients
    parties:
      - name: john-novak
        type: natural_person
        legal_name: John Novak
        date_of_birth: 1985-03-15       # OPTIONAL; may be printed
        address: Full Address
governing_law: Jurisdiction             # OPTIONAL
language: en                            # RECOMMENDED, ISO 639-1
translations:                           # OPTIONAL
  fr: document-fr.lgd
authoritative: en                       # OPTIONAL, ISO 639-1; the version that prevails, as the body says; leave out if all are equally authentic
adopted_by: Board of Directors          # OPTIONAL
adoption_date: 2026-03-15               # OPTIONAL, YYYY-MM-DD
supersedes: Prior policy v1             # OPTIONAL: string, or {title, file} object (file existence checked at Full; never loaded)
amends:                                  # OPTIONAL: amendment metadata
  title: Original Document Title         # REQUIRED when amends is present
  file: ../original/document.lgd         # OPTIONAL: relative path to original
attachments:                             # OPTIONAL: array of attachment objects
  - id: schedule-a                       # REQUIRED: unique identifier
    title: "Schedule A: Service Description"  # REQUIRED: rendered verbatim
    file: attachments/service-description.lgd # REQUIRED: relative path
  - id: exhibit-1
    title: "Exhibit 1: Prior Agreements"
    file: attachments/prior-agreements.pdf
    when: personal-data                  # OPTIONAL, templates only: condition (see Templates); quote it when it starts with ! — when: "!schedule"
questions:                               # OPTIONAL, templates only: block style required (see Templates)
  personal-data:
    type: boolean
    prompt: Will personal data be processed?
  forum:
    type: choice                         # text | date | money | duration | boolean | choice
    prompt: How are disputes resolved?   # RECOMMENDED, in the document's language
    choices:                             # REQUIRED for choice: value id → label, at least two; ids — like question ids and undeclared placeholder ids — must not be yes/no/on/off/true/false/y/n/null
      courts: State courts
      arbitration: ICC arbitration
    default: courts                      # OPTIONAL; must be a valid answer (see Templates)
tags: [tag1, tag2]                      # OPTIONAL
---
```

Frontmatter is optional as a block but recommended: without it the document is valid but untitled (validators warn). REQUIRED/RECOMMENDED/OPTIONAL statuses apply when frontmatter is present; frontmatter must be a YAML map between two `---` lines, without repeated keys, tags (`!x`), anchors (`&x`), or aliases (`*x`) (Error otherwise), `title` must be non-empty, date fields must be valid ISO 8601, and language codes valid ISO 639-1. A `{{placeholder:}}` value satisfies a required field's presence and is exempt from that field's format checks (the placeholder's own checks apply instead); it must stand in a quoted value (Error otherwise).

Every value is read as the text you write: `01234567`, `1.10`, and `no` stay as they are, with or without quotes. A field with nothing after the colon, or with an unquoted `null` or `~`, has no value. A field must have its form (Error otherwise): `sides`, `parties`, `representatives`, `attachments`, and `tags` are lists, `amends`, `translations`, `field_types`, and `questions` are maps, `supersedes` is a text or a map, and all others are texts. Put a text in quotation marks when it begins with a punctuation mark or symbol (such as `[`, `{`, `!`, `&`, `*`, `"`, `@`, `%`, `-`), contains `: ` or ` #`, or is the word `null`. Never begin a fragment, an attachment file, or a body without frontmatter with a `---` line; write `***`.

Frontmatter describes the document and may stay unprinted. Terms that bind the parties belong in the body: governing law, effective date, replacement of an earlier document, prevailing language. The fields then repeat them for tools.

### Sides and Parties

- `sides` is an array of side objects
- `field_types`, when present, is a map of `type-name: description` entries for custom `{{field:}}` directives
- Custom field type names use the same lowercase identifier format as side and party names and must not be `date`, `money`, `duration`, `party`, or `text` (reserved value-type names)
- Each side has a unique ASCII `name` (lowercase letter, then lowercase letters/digits/hyphens), optional `label`, and non-empty `parties` array
- Each party has a unique document-wide ASCII `name` (lowercase letter, then lowercase letters/digits/hyphens), optional `label`, `type`, and `legal_name`
- Party `type` is explicit: `natural_person` for an individual (also a trader), `legal_entity` for every other party (for a trust that cannot itself be a party, declare the trustee)
- A side is only a grouping: write in the body whether its parties are liable jointly
- A representative may be an entity; `title` can then say who signs for it
- Renderers should print a parties block (full names, numbers, addresses, representatives) before the preamble; a style template may leave it out where the preamble gives these details. Include no more personal data than identification needs
- Unknown party fields are allowed and must be ignored by implementations
- Display fallback: side `label` → `name` with hyphens replaced by spaces and each word capitalized (`disclosing-parties` → "Disclosing Parties"; no pluralization — provide a `label`); party `label` → `legal_name`
- `identification_number` is the reserved field for a registration/national ID — RECOMMENDED for `legal_entity`, OPTIONAL for `natural_person` (not every individual has one); prefer it over a custom field when present
- Template/draft frontmatter MAY use `{{placeholder:}}` as a **quoted** string in value fields (e.g. `legal_name: "{{placeholder: client-name}}"`), but NOT in identifier/structural fields (any `name`, `type`, `document_type`, `legaldown`, `sides`/`parties` structure, anything inside `questions`); same id in frontmatter and body means the same blank; in a date field (`effective_date`, `adoption_date`, `date_of_birth`) the placeholder must be the whole value and of type `date`; never in file paths (`attachments[].file`, `amends.file`, `supersedes.file`, `translations`), attachment `id`/`when`, language codes, or `field_types`

### Amendments

When `amends` is present in frontmatter, the document is an amendment to an existing document:

- `amends.title` (required): non-empty title of the original agreement, also in a second or later amendment
- `amends.file` (optional): relative path to the agreement or, if it was amended before, to its latest earlier amendment (`.lgd`, `.legaldown`, `.pdf`, `.docx`, etc.)
- If the latest earlier amendment is only a PDF or other format, `amends.file` may name the latest earlier LegalDown document instead. Then declare again every term that the skipped amendment introduced or changed (`"Fees" {{def: fees}} has the meaning given in the First Amendment.`)
- Name every earlier amendment in the text
- The amendment follows the same structure rules as any other LegalDown document
- An amendment MAY declare its own `{{def:}}` definitions for new terms

**Definition resolution in amendments:**

- Definitions of all earlier LegalDown documents along the `amends.file` chain, with their fragments and attachments, are imported; the latest wins. Use `{{term:}}` without redeclaring; a `{{def:}}` with the same id replaces the imported one (Warning)
- If the chain ends at a PDF or other format, or `file` is absent: give every `{{term:}}` that the amendment does not define a `label` (then Info only); without a `label` it is an Error, since there is no text to print
- Say in the text that terms not defined in the amendment have the meaning given in the agreement
- To introduce an imported term in quotation marks, write `(the "{{term: agreement}}")`, not a new `{{def:}}`

### Attachments

When `attachments` is present in frontmatter, the document has attached files (schedules, annexes, exhibits) that are integral parts of the document.

- Each attachment has `id` (required, unique identifier), `title` (required, rendered verbatim), and `file` (required, relative path)
- Attachment ids share the same namespace as section identifiers — collisions are not allowed
- The `title` is author-written; the renderer does not generate labels like "Schedule" or "Annex"
- `.lgd`, `.legaldown`, and `.legal.md` files: rendered inline after the main body, content validated like the main body, body-only format (must not contain frontmatter or level 1 heading). The title counts as the level 1 heading: start headings at `##`, and text before the first `##` may carry `{#id}` anchors. Each attachment numbers its own sections from 1
- Other file types (`.pdf`, `.docx`, etc.): not validated; the output shows a slip sheet with the title and file name in the declared position, unless the renderer can insert the file
- Attachments are rendered in declared order after the main body
- LegalDown attachment files inherit the parent document's context (definitions, field types, metadata)
- Section identifiers in attachment files must be unique across the entire combined document
- In a template, `when: <condition>` on an attachment entry makes the whole attachment conditional (see Templates)

## Heading Hierarchy

The text after `←` is an explanation, not syntax:

```
# Top-level Provision          ← Articles / Sections (level 1)
## Subsection                  ← Level 2
### Sub-subsection             ← Level 3
#### Level 4
##### Level 5
```

**Rules:**
- Heading levels must not skip (no `#` → `###` without `##`)
- Maximum depth is 5 (`#####`); `######` is an Error. Setext headings (`===`/`---` underlines) are valid and map to levels 1–2; ATX `#` style recommended
- Heading text must be plain text only — no numbering, no directives (including `{{choose:}}`), no Markdown formatting; only a trailing `{#id}` / `{#id when=...}` marker and comments may follow it; escapes and character references are allowed
- All section numbering is generated at render time — never write numbers in headings
- The first heading must be level 1 (Error). A heading inside a list item (`1. # Fees`) opens no section (Warning)
- Content before the first heading is a valid, unnumbered **preamble** — all directives allowed there (including `{{def:}}`), but no anchors and not referenceable; in a template, a preamble paragraph or list item may end with a `{when=...}` condition (no `#id`)

## Section Identifiers

Explicit identifier syntax appended to headings:

```markdown
# Payment Terms {#payment-terms}
```

**Identifier rules:**
- Lowercase ASCII letters (`a-z`), ASCII digits (`0-9`), and hyphens only
- Must start with a lowercase ASCII letter
- Must be unique within the document (template alternatives excepted — see Templates)
- Auto-generated if omitted, via a **fully deterministic** algorithm (identical output across implementations): Unicode NFKD + strip combining marks (`é`→`e`, `ř`→`r`) → apply the fixed transliteration table (`ß`→`ss`, `æ`→`ae`, `œ`→`oe`, `ø`→`o`, `đ`/`ð`→`d`, `þ`→`th`, `ł`→`l`, `ħ`→`h`, `ı`→`i` — exhaustive, no other mappings) → remove remaining non-ASCII (Cyrillic/Greek/CJK are removed, **not** romanized) → lowercase → spaces/tabs/underscores to hyphens → remove other characters → collapse hyphen runs → trim hyphens → truncate to 64 chars → trim trailing hyphen → use `section` if empty → prefix `section-` if not starting with a lowercase letter (prefix exempt from the 64-char cap — no re-truncation)
- If the removal step dropped letters or digits (non-transliterable script), validators warn and recommend an explicit identifier; removed punctuation and symbols (em dashes, curly apostrophes) do not warn. The same applies to auto-derived definition ids
- A heading whose automatic identifier is also that of another heading, or an explicit identifier anywhere in the document (attachment ids included), receives **none** (Warning): with two headings `Fees`, `{{ref: fees}}` is an Error. Give a heading that you refer to an explicit `{#id}` (in a template, headings whose conditions can never both hold do not count)
- **When you change a heading or defined term without an explicit identifier, its identifier changes. Update every `{{ref:}}` / `{{term:}}` to it in the same edit**, also in fragments, attachment files, translations (there also the explicit identifier), and amendments. Every reference must point to the same section or definition as before. Write the old identifier explicitly at the heading where it would otherwise lose it (you add a second heading with the same text) or where a template alternative shares it. After deleting a section or definition, do not point its references elsewhere unless asked, and make sure no other heading takes over its identifier: report the broken references. Check `label=` texts for the old wording. Name the files you could not check
- The trailing marker (`{#id}`, `{when=...}`) and comments are not part of the heading text the algorithm reads; the rest is read as written in the source (`&amp;` gives `amp`)

**Identifier scope:**
- Each section identifier must be unique within the document (template alternatives excepted)
- Cross-references resolve the exact identifier directly
- Dot-separated hierarchical paths are not used

**Item and paragraph anchors:** `{#id}` may also be placed at the very end of a list item's first paragraph (any list depth, but not in lists inside block quotes/tables) or at the very end of a top-level paragraph directly inside a section (neither of them before the first heading, except in an attachment file, whose title counts as one). Explicit only — never auto-generated. Same format/uniqueness rules; they join the anchor namespace and are targeted with plain `{{ref:}}`. Rendered designation = section number + item path or paragraph number (`3.1(a)`, `3.1(b)(ii)`, `5.2`; ordered list item 2: `3(2)`); when the style numbers paragraphs, an item's path begins with the paragraph before its list (`5.2(a)`). A list with a referenced item is always enumerated. A ref to a paragraph works only when the style template numbers paragraphs (off by default), otherwise it is an Error: prefer a subsection or list item as the target. Two lists in one section both start at (a), so a ref to an item in either is ambiguous (Warning) unless paragraphs are numbered: give each list its own subsection. A `{#id}`-like marker anywhere else is literal text (Warning — likely misplaced); one that holds `when=`, even mistyped (`{when = q}`, `{when: q}`), is an Error. In templates the same marker also carries conditions: `{#id when=q}` (see Templates).

**Identifier namespaces:** all identifiers share one format but live in separate namespaces — each directive resolves only against its own:
- **Anchor:** section identifiers + item/paragraph anchors + attachment ids share one namespace (collisions are Errors); `{{ref:}}` resolves section identifiers and item/paragraph anchors, `{{attach:}}` only attachment ids — a `{{ref:}}` targeting an attachment id is an Error (use `{{attach:}}`)
- **Definitions:** `{{def:}}` ids are unique among definitions only; a definition id may equal a section id (e.g., both `services`) — not a collision
- **Placeholders / questions:** own namespace; repeated placeholder ids = the same logical blank; a placeholder id equal to a `questions` key is that question; may coincide with any other identifier
- **Alternatives:** in a template, two anchors or definitions MAY share an id when their conditions can never both hold (see Templates)
- Side names, party names, and `field_types` keys are frontmatter namespaces with their own uniqueness rules
- Renderers disambiguate output anchors themselves (e.g., `def-services` vs `services`)

## Directives

All directives use `{{directive: argument}}` syntax. Case-sensitive, always lowercase. Must not span multiple lines.

**Shared syntax rules (all directives):**

- Form: `{{name: positional, param=value, ...}}` — at most one positional value, always first; named parameters are order-insensitive; the same parameter must not appear twice (Error); a parameter unknown to the directive is ignored with a Warning (except `{{choose:}}`, where it is an Error)
- No whitespace between `{{` and the name or between the name and `:`; whitespace after `:`, around commas, and before `}}` is syntax, not value content
- **Quoting:** any value may be wrapped in straight double quotes (`"`, U+0022) to include commas or `}}`: `label="Smith, Jones & Co."`, `{{field: "Smith, Jones & Co. v. Doe", type=case-name}}`. Inside quotes, `\"` = literal quote, `\\` = literal backslash. Unquoted values must not contain `,`, `}}`, or line breaks (leading/trailing whitespace trimmed); quoted and unquoted spellings parse to the same value. Straight quotes only — typographic quotes (`“ ” „ « »`) do not delimit values (validators warn when an unquoted value starts with one)
- Directives are recognized in body text (paragraphs, lists, table cells, block quotes) and in frontmatter only as quoted placeholder strings; they are **not** recognized inside code spans, code blocks, HTML comments or other raw HTML, nor in a link or image destination, title, or autolink (Warning)
- Text is read left to right, and whichever construct starts first wins: a backtick inside a directive value does not open a code span, and a directive inside a code span is literal
- In a table, write `|` as `\|`, also inside a directive or code span; an unescaped `|` always ends the cell. A row with more cells than the header is an Error, because the excess text would not be rendered
- Literal `{{` in text: escape the first brace — `\{{ref: x}}` renders as literal `{{ref: x}}` (CommonMark backslash escape)
- A `{{` followed by a name and `:` that cannot be completed as a directive on the same line is malformed (Error), and so is a directive with an unquoted comma in a `label` or `note`, or with a repeated parameter. It has no effect and renders as `[INVALID DIRECTIVE: name]`; a stray `{{` not followed by `name:` is literal text (Warning)
- A `label` never suppresses a failure marker — an unresolved target renders its bracketed marker (`[UNKNOWN PARTY:]`, `[UNKNOWN SIDE:]`, `[UNDEFINED:]`, …) even when a `label` was supplied (exception: a `{{term:}}` in an amendment of a PDF, or of a document without `file`)
- An unknown directive name is an Error and renders as `[UNKNOWN DIRECTIVE: name]` — it is never printed verbatim into output (pass-through exists only as an explicit non-default permissive mode). If the document declares a `legaldown` version newer than the implementation supports, validators downgrade the Error to a Warning (the directive may come from the newer version)

### Cross-References

```markdown
{{ref: identifier}}
```

Prints the section number only (e.g., "3.2"), linked to the target. The word before it is yours: `Section {{ref: identifier}}`.
Broken references render as `[BROKEN REF: identifier]`. Only section identifiers and item/paragraph anchors are valid targets — referencing an attachment id with `{{ref:}}` is an Error (use `{{attach:}}`). Under a style template with no section numbering ("None" scheme), refs render the target's heading text (for item/paragraph anchors: heading text + enumeration path, "Termination (a)"); a ref between the main body and an attachment, or between two attachments, adds the **target's** title in parentheses after the number — "Section {{ref: service-levels}}" renders as "Section 2 (Schedule A: Service Description)", and "Section 5 (Master Service Agreement)" when the target is in the main body. Do not write the title after such a ref yourself.

### Definitions

**Declare** a defined term by writing it in quotation marks and placing `{{def: id}}` immediately after it. The defined term is the text inside the quotes. The same syntax works in a Definitions section or inline at first use:

```markdown
"Term Name" {{def: term-id}} means ...

The Provider performs marketing services (the "Services" {{def: services}}).
```

**Rules:**

- `{{def:}}` MUST be on the same line as, and immediately preceded by, a quoted span (only optional spaces/tabs — no line break — in between); the term is the text inside the quotation marks
- Defined terms carry NO emphasis markers in source (`**bold**`); styling is applied by the renderer. The quotation marks are printed where the term is defined (a style template may leave them out), and not at a `{{term:}}` reference
- Accepted quotation pairs (a fixed set; double quotes recommended): `"…"` (U+0022), `“…”` (U+201C/D), `„…”`, `”…”`, `„…“`, `«…»`, `»…«`, `‘…’`, `‚…‘`, `‹…›`. The opening mark is the nearest valid one before the closing mark. Do not mix kinds (`„Services"` is an Error). Inside a term, use another pair, as in `« Contrat “Alpha” »`: `"Company "Alpha" Ltd."` is an Error. Write a single one with a backslash (`\"`). Single-quote forms are accepted; a term in them that holds an apostrophe draws a Warning
- Whitespace inside the marks is typographic, not part of the term: `« Services »` and `"Services"` both define the term `Services`. "Whitespace" means any Unicode `White_Space` character — including U+00A0 and U+202F, which French typography uses inside guillemets — not just ASCII space and tab
- The `id` follows section-identifier format rules and MUST be unique **among definitions** (definitions are their own namespace — a def id may equal a section id without conflict); it MAY be omitted and is then auto-derived from the term via the §5.3 slug algorithm (`"Services" {{def:}}` → `services`). Explicit ids are recommended and required to break slug collisions
- A `{{def:}}` MAY appear anywhere in the body — there is no required, single, or first-positioned Definitions section. A top "Definitions" heading is a recommended convention only
- Definitions MAY be introduced inside attachment files (they register document-wide terms)
- A definition records (id, term, location); no "definition text" is stored. A `{{term:}}` link targets the definition's location (the `{{def:}}` anchor); a generated glossary entry points to the section/clause containing it

**Reference** a defined term inline:

```markdown
{{term: term-id}}
{{term: term-id, label=Alternative Display Text}}
```

- `label` is optional; when present, displays that text instead of the defined term (only for grammatical forms of the term; authoring tools may generate the `label` automatically)
- Unquoted `label` values must not contain commas or `}}`; use the quoted form to include them (`label="Smith, Jones & Co."`)
- Undefined references render as `[UNDEFINED: id]`

### Date

```markdown
{{date: 2026-06-01}}
{{date: 2026-06-01, note=Execution date}}
```

Value must be valid ISO 8601 (`YYYY-MM-DD`). Optional `note` provides an automation-facing explanation and is not rendered.

### Money

```markdown
{{money: 10000, currency=USD}}
{{money: 500}}
{{money: 500, note=Estimated onboarding fee}}
{{money: 500, currency=EUR, note=Base monthly service fee}}
```

- Amount: non-negative numeric (period decimal separator), no grouping separators or symbols; renderers never round or alter the value (display separators/symbol/minor-unit padding come from the locale/style template)
- `currency`: ISO 4217 code; always give it. Without it a Warning is raised and the amount is printed alone (no style may add a currency); an unknown code is printed as written, with a Warning
- `note`: optional plain-text explanation for automation

### Party

```markdown
{{party: party-name}}
{{party: party-name, label=Display Text}}
{{party: party-name, note=Primary signing contact}}
{{party: party-name, label=Display Text, note=Primary signing contact}}
```

- `party-name`: lowercase ASCII identifier starting with a lowercase ASCII letter, then lowercase letters/digits/hyphens; resolves against `sides[].parties[].name`
- `label`: optional inline display override
- Without `label`, render the party `label` and fall back to `legal_name`
- If the `party-name` does not match any party in frontmatter, render as `[UNKNOWN PARTY: party-name]`
- `note`: optional plain-text explanation for automation

### Side

```markdown
{{side: side-name}}
{{side: side-name, label=the Clients}}
```

- Collective counterpart of `{{party:}}`: resolves against `sides[].name`
- Without `label`, renders the side's `label`, falling back to `name` with hyphens→spaces and each word capitalized
- Empty/malformed → `[INVALID SIDE: side-name]` (Error); unknown → `[UNKNOWN SIDE: side-name]` (Error)
- `note`: optional plain-text explanation for automation

### Duration

```markdown
{{duration: 30, unit=D}}
{{duration: 30, unit=D, note=Standard notice period}}
```

- Value: positive numeric; for `MO` and `Y` a whole number (write 1.5 years as `18, unit=MO`)
- `D` means calendar days; write business days as text ("ten business days"). Renderers never convert units
- The printed form has one grammatical case. Where a sentence needs another (Czech "do 4 hodin"), write the duration as text
- `unit` (required): `S` | `MIN` | `H` | `D` | `W` | `MO` | `Y` — bare `M` is invalid (Error with a hint: `MIN` for minutes, `MO` for months)
- `note`: optional plain-text explanation for automation

### Custom Field

```markdown
{{field: INV-2026-0042, type=invoice-id}}
{{field: 25 Cdo 1234/2025, type=case-number, note=Relevant precedent}}
```

- `value`: required raw value; preserved exactly (after unquoting) and rendered as-is; quote it (`"..."`) when it contains a comma or `}}`
- `type` (required): lowercase ASCII identifier starting with a letter, then lowercase letters/digits/hyphens
- If frontmatter `field_types` exists, undeclared custom field types should trigger a warning
- If `field_types` is absent entirely, any well-formed custom field type is accepted without warning
- `note`: optional plain-text explanation for automation

### Placeholder

```markdown
{{placeholder: governing-jurisdiction}}
{{placeholder: delivery-date, type=date}}
{{placeholder: fee, type=money, currency=EUR, note=Base monthly fee}}
```

- No separate declaration needed (a `questions` entry with the same id is optional and adds a prompt and default — see Templates); appears in document text, and MAY also appear as a quoted string value in frontmatter value fields (not identifier/structural fields) for templates and drafts
- `type`: optional; defaults to the type of the matching `questions` entry, else `text`. If both are given they must agree
- Supported types: `text` | `date` | `money` | `duration` (`{{placeholder: term, type=duration, unit=MO}}`, `unit` optional)
- A placeholder must not use a `boolean` or `choice` question's id — those are decisions (see Templates)
- Same placeholder id used multiple times means the same logical blank
- Repeated uses of the same placeholder id must keep the same effective type, and any that fix a `currency` or `unit` must fix the same one (Error)
- Render as a visible blank such as `[_____]`; if unavailable, fall back to `[TBD: id]`
- `note`: optional plain-text explanation for automation

### File Inclusion

```markdown
{{include: schedules/pricing.lgd}}
```

The directive must be alone in a top-level or preamble paragraph (one include per paragraph, blank lines between; only a `{when=...}` marker and comments may follow it): not in a sentence, list item, table, or block quote (Error). Paths in a fragment or attachment file (includes, images) are relative to that file. The target is a **body-only LegalDown fragment** — the same file model as attachment files: must be `.lgd`/`.legaldown`/`.legal.md`, no frontmatter, no level 1 heading (write the surrounding heading in the including document). Each file is parsed on its own, so lists never join across files; there is no heading re-basing — the combined document must not skip heading levels. A `{{def:}}` in a fragment registers a document-wide term; section ids must be unique across the combined document. Fragments may nest further `{{include:}}`s (not in templates — see Templates); circular chains are invalid. In a template, a paragraph holding only the `{{include:}}` may end with `{when=...}` to include or omit the whole fragment; the combined document must then keep a valid heading hierarchy under every combination of answers that decides which conditional includes are present. An include line takes `{when=...}` only, never `#id` (Error).

### Attachment Reference

```markdown
{{attach: attachment-id}}
{{attach: attachment-id, label=Schedule B}}
```

- Resolves to the attachment `title` from frontmatter; optional `label` overrides the displayed text (for mid-sentence references)
- Creates a hyperlink to the attachment (rendered section for LegalDown files, external file for others)
- If the id is not found, renders as `[UNKNOWN ATTACHMENT: id]`

## Text Formatting

Standard CommonMark:
- `**bold**` — emphasis (NOT used for defined terms; terms use quotes + `{{def:}}`, styled by the renderer)
- `*italic*`
- Lists (ordered and unordered) with blank lines before/after. Number ordered lists 1, 2, 3 (or all 1); numbers are replaced at render time. Items of unordered lists print as (a), (b), (c), so never write the letters
- **A paragraph must not begin with a number and a period followed by a space**: `31. prosince 2026` is a list item, and its number changes on rendering. Write `{{date: 2026-12-31}}` or `31\. prosince 2026`; likewise `\- 5 %`. Accidental-looking lists draw a Warning
- Tables (GFM pipe tables with header row)
- Block quotes (used for recitals/WHEREAS clauses and quoted text): reproduced as written, so list numbers inside them are kept and headings inside them are not sections; a block quote whose first line is `[!DRAFTING]` is a template drafting note (see Templates)
- HTML comments `<!-- ... -->` — stripped from rendered output. Put a comment on lines of its own or **after** the text it concerns, and always close it: text following a comment that begins a line, or an unclosed comment, is an Error, because Markdown and directives there are not read. Never put a comment on an unindented line between list items or table rows
- Horizontal rules `---` — for major document divisions, with a blank line before them (directly under text they make it a heading)
- Raw HTML other than comments: no effect, printed as written + Warning. Do not write blanks as `<Client name>`; use `{{placeholder:}}`, and write a literal `<` as `\<`
- Links `[text](url)` and autolinks `<https://…>` (a bare URL is plain text): rendered as hyperlinks (print style templates may show the URL visibly). The address must begin with `https:`, `http:`, `mailto:`, or `tel:`; otherwise only the text is printed (Warning)
- Link reference definitions (`[label]: url`): Error, because they are not rendered. Write links inline; where the line is text, escape the bracket: `\[Note]: TBC`
- Images `![alt](path)`: allowed; relative path under the document-root rule; alt text where the format has no images

## Bilingual Documents

Separate files per language with identical heading structure and section identifiers. Linked via `translations` and `authoritative` in frontmatter. Linked files must declare the same set of languages (each file's `language` + `translations` keys); structural or language-set mismatches are Errors. Attachments follow the same rules: same attachment ids in the same order, and the same headings and identifiers in LegalDown attachment files.

A translation is a **secondary** document: the **primary** is the linked file whose `language` equals `authoritative`. Without it, no version is declared to prevail. Identifiers originate in the primary and are mirrored **explicitly** into translations — every heading and `{{def:}}` in a translation file must carry an explicit id (its counterpart's id from the primary); auto-generation is never relied on in translation files. Updating a translation = mirror the primary's change under the same id + translate the text. Without `authoritative`, validators check symmetrically and warn on auto-generated ids in linked files.

## Templates

A **template** is a document that declares `questions`, uses `when=`, or contains `{{choose:}}`. Assembly with an **answers set** turns it into an ordinary document (a draft if blanks remain). Numbering happens after assembly.

**Questions** (frontmatter `questions`, block style): `text`/`date`/`money`/`duration` questions are blanks, filled by `{{placeholder:}}` with the same id — declaring them is optional (adds `prompt`, `default`). `boolean`/`choice` questions are decisions — they must be declared, and are used only by `when=` and `{{choose:}}`.

**Conditions** — `when=` on the anchor marker, one marker per unit (`{#id when=q}`, never `{#id} {when=q}`), one test per marker, no spaces or words; a `{when=...}` that is not a condition (wrong position, second marker, repeated attribute) is an Error, because the clause would always be present:

```markdown
# Non-Solicitation {#non-solicit when=non-solicit}

# Dispute Resolution {#disputes when=forum:arbitration}

- data processing item {#scope-data when=personal-data}

A conditional paragraph. {when=!fixed-term}
```

In this order: a section present when a boolean is true; a section present when a choice has that value; a list item; a paragraph present when a boolean is false. `!q:v` means that the choice is not `v`. Nothing but a comment may follow the marker on its line.

- Only whole units are conditional: a section (with all its subsections), a list item, a top-level paragraph (in the preamble both take `when=` only, no `#id`), a paragraph holding only `{{include:}}`, and an attachment (`attachments[].when`)
- Nested conditional units need **both** conditions — there is no `and`/`or`. Nesting is read in the file where a unit is written; fragment content inherits the condition of its `{{include:}}` paragraph
- **Includes in a template:** `{{include:}}` only in the template's own body (not in fragments or attachment files), each fragment included at most once, each LegalDown attachment file used by one `attachments` entry only and never also as a fragment; a fragment may hold placeholders and `{{choose:}}` but **no conditions or drafting notes**. Make a fragment conditional on its `{{include:}}` line or on a section around it
- All occurrences of one placeholder id that fix a `currency` or `unit` must fix the same one (in any document, not only templates)
- **Alternatives:** units whose conditions can never both hold MAY share an id; `{{ref:}}` resolves to whichever survives. Two `# Dispute Resolution {#disputes when=forum:...}` sections, one per choice value, make an unconditional `{{ref: disputes}}` valid
- Every `{{ref:}}`/`{{term:}}`/`{{attach:}}` must resolve under every combination of answers where it is present (Error otherwise); references inside drafting notes are exempt, since notes never reach the output

**Inline choice** — a plain-text phrase chosen by a decision; every possible answer must be listed (`""` = no text):

```markdown
{{choose: forum, courts="any competent court", arbitration="any competent court or an emergency arbitrator"}}
{{choose: vat, true=", plus VAT", false=""}}
```

Phrases are plain text — no directives or formatting inside. Not allowed in headings or frontmatter.

**Where text blanks and choices may sit** (in any document with placeholders — templates, their fragments and attachment files, and drafts): ordinary punctuation around them is fine (`„{{placeholder: name}}“`, `{{placeholder: rate}}%`). Errors:
- inside the quoted term of a `{{def:}}` (the term must not vary)
- directly after `]`, or directly before `` ` ``, `[`, or `|` (put a space before a cell's `|`)
- touching `*` or `_`, except to begin or end a whole emphasis that has a space, punctuation, or line start before it and a space, punctuation, or line end after it: `**{{placeholder: name}}**`, `(„**{{placeholder: name}}**“)`, and `**No. {{placeholder: number}}**,` are fine, `**Notice:**{{placeholder: x}}` is not; a `{{choose:}}` with an empty phrase never touches them
- in a paragraph or cell after an unfinished construct: a `{`, `` ` ``, `](`, or `<` (unless a space follows it) that is not part of a complete code span, link, or tag; directly after `&`, as in `AT&{{placeholder: x}}`
- inside a link destination or title, or in a paragraph that begins with `[label]:` (write `\[` if the bracket is text)
- in a table row that does not begin and end with `|`
- a `{{choose:}}` with an empty phrase standing alone on the first line of a paragraph, list item, or block quote, on a line with a marker, after a line that ends with `\`, or before a line of only `|`, `-`, and `:` — use `when=` to make a whole unit optional; or at the start of a line before `<` (such as a comment)

**Drafting notes** — guidance for the template user, removed on assembly; the marker is case-insensitive, directives inside are validated, `{{def:}}` inside is an Error; a note stands at the top level (not in a list or another quote), every line of it begins with `>`, and a blank line follows it, because a clause directly below would be deleted with the note (Error); separate a following block quote with an empty line, not a `>` line, or it becomes part of the note; a look-alike marker such as `[!DRAFT]` draws a Warning (it would be an ordinary quote):

```markdown
> [!DRAFTING]
> Twelve months is the firm's standard. Do not extend beyond twenty-four.
```

**Answers set** — a flat YAML/JSON map, read like frontmatter (values as written, no repeated keys; an empty value or `null` is no answer): `text` single-line string with no leading/trailing whitespace; `date` `YYYY-MM-DD`; `money` `{amount: 48000.00, currency: EUR}` (or the amount string when every placeholder for it fixes the same `currency`); `duration` `{value, unit}` (or the value when every placeholder fixes the same `unit`); `boolean` `true`/`false` in lower case (not `yes`); `choice` a value id. Unanswered questions take their `default`; blanks with neither stay as placeholders (the result is a draft), with their declared type written inline (`type=money`, …) since `questions` is removed. An undeclared placeholder is answered by its id like a declared one. Only decisions actually reached need an answer — one asked only inside an absent section or a drafting note does not.

**Assembly** first removes drafting notes, then removes absent units (one empty line takes the place of whatever is removed, nothing between items of the same list, and a `<!-- -->` line where two lists, or a list and an indented paragraph or code, would otherwise join), renumbers the remaining items of an ordered list that lost some, and strips `when=`, resolves `{{choose:}}`, turns answered placeholders into `{{date:}}`/`{{money:}}`/`{{duration:}}` or escaped text (every `{` and Markdown-significant character in inserted text is backslash-escaped, and if a filled line begins like a heading, list item, quote, rule, setext underline, code fence, table delimiter row, or drafting-note marker and the template line did not, it is escaped: before the first character, or for a numbered-list marker before its `.`/`)` — e.g. `1\. draft`; a line left empty by an empty phrase is deleted; the line keeps exactly the spaces at its start and end that the template line had), removes `questions`, and collapses blank lines — byte-identical across implementations. Removal works file by file: a section ends at the next heading of the same or a higher level in its own file, and an `{{include:}}` paragraph is one paragraph whatever its fragment holds. Include fragments and LegalDown attachment files are assembled with the same answers; each one whose include line or attachment entry remains is written (as an empty file if nothing is left), and non-LegalDown attachments are left untouched. Templates with includes, LegalDown attachments, or `translations` need a Full implementation. A draft (placeholders, no questions/conditions/choices) is filled by the same procedure — all steps apply, so its drafting notes are removed too. A question's `default` must itself be a valid answer. Output keeps the template's relative layout so paths to PDFs, images, and translations still resolve; a translation group is assembled together with one answers set. The optional **final** validation option (offered by validators and renderers as a job setting) rejects any remaining placeholder, drafting note, or template construct. A template with Errors is refused, and the assembled document is validated: if it has an Error, the assembly has failed.

**Bilingual templates:** every conditional list item and ordinary paragraph needs an explicit `{#id}` so it can be matched across languages (for every id — section, item/paragraph anchor, attachment — the set of conditions on the units carrying it must match, alternatives included; conditional units of the preamble and include lines, which take no anchor, match in order); linked files share question ids, types, choice value ids, defaults (a `text` default is translated, but must be present in every language or in none), placeholder ids with their types and fixed currency/unit, conditions (each `{{def:}}` present under the same conditions in every language), and `{{choose:}}` parameter names; only prompts, labels, `text` defaults, notes, and phrases are translated. One answers set assembles every language.

## Not in the language

These do not exist. Do not invent syntax for them — if a document needs one, express it in ordinary body text or frontmatter.

- **No signature block markup.** Renderers generate signature blocks from frontmatter; generation and layout are implementation-defined
- **No `{{meta:}}`** or any directive that inserts a frontmatter value into body text — write the value, or use `{{date:}}` / `{{placeholder:}}`
- **No cross-document references.** `{{ref:}}` resolves only within the current document (plus its includes and attachments); an amendment cites the original's provisions as literal text
- **No section-scoped definitions, no definition "kinds", no paired `{{def:}}…{{/def}}` form, no `{{lang:}}` blocks** (bilingual documents are separate files)
- **No document-level locale or default currency**, and no numbering-scheme field in frontmatter — all presentation lives in the style template
- **No export or interchange format** — the source file is the canonical machine-readable representation
- **No template logic beyond single-test conditions** — no `and`/`or`, no `{{if:}}…{{endif}}` spans, no loops, no computed values, no conditions on text/money/date answers, no directives inside `{{choose:}}` phrases, no conditional parties or table rows

## Validation Summary

Every check in the specification carries a stable **rule id** (`heading-skip`, `ref-broken`, `include-cycle`, …) that validators report with each diagnostic; message wording is implementation-defined. The lists below group the checks by severity.

**Errors** (must fix):
- Skipped heading levels, or a first heading that is not level 1, counted after inclusion (in a template: under any combination of answers deciding which conditional includes are present)
- Heading depth beyond level 5
- Unknown directive name (renders as `[UNKNOWN DIRECTIVE: name]`)
- Absolute, URI-scheme, backslash, or root-escaping file-reference path (root check only when a root is configured)
- Duplicate explicit anchors (section identifiers, item/paragraph anchors — one shared namespace), also across included fragments and attachment files — except template alternatives whose conditions can never both hold
- Malformed identifiers: section, item and paragraph anchors, definition ids, attachment ids
- A directive or Markdown formatting in a heading
- Malformed directive after a `{{name:` opener (grammar violation, including an unterminated quoted value; renders as `[INVALID DIRECTIVE: name]`)
- Duplicate named parameter in a directive
- `{{def:}}` not immediately preceded by a recognized quoted span, or by one that is empty or has nested marks of the same kind or mixed marks
- An automatic definition identifier (omitted id) that equals that of another definition
- Broken `{{ref:}}` or `{{term:}}` targets
- `{{ref:}}` targeting an attachment id (attachments are referenced with `{{attach:}}`)
- `{{ref:}}` to a paragraph anchor when the style template does not number paragraphs (the default)
- Duplicate `{{def:}}` identifiers (within the definitions namespace)
- Invalid `document_type`, side names, party names, or party `type` values
- Too few sides for the selected `document_type`: a contract has at least two, an act at least one (checked only when `sides` is present)
- Missing `issuer` side for `unilateral_act` or `collective_act` (checked only when `sides` is present)
- Heading or `{{def:}}` without an explicit identifier in a translation file (non-authoritative linked file)
- Invalid `{{date:}}`, `{{money:}}`, or `{{duration:}}` values, or an invalid `unit` on a `type=duration` placeholder
- `{{party:}}` `party-name` is empty, malformed, or does not match any party declared in frontmatter
- `{{side:}}` `side-name` is empty, malformed, or does not match any side declared in frontmatter
- `field_types` keys that are malformed or collide with the reserved value-type names (`date`, `money`, `duration`, `party`, `text`)
- Missing or malformed `type` on `{{field:}}`
- Invalid `{{placeholder:}}` identifiers, a `type` other than `text`, `date`, `money`, or `duration`, or repeated uses with inconsistent types or with different fixed currencies/units
- `{{placeholder:}}` in a frontmatter identifier, structural, or format-checked field (any side or party `name`, party `type`, `document_type`, `legaldown`, `sides`/`parties` structure, anything inside `questions`, file paths, attachment `id`/`when`, language codes, `field_types`), or in a value without quotation marks — a representative's `name` and `title` are display values and MAY hold placeholders
- Frontmatter that is not a valid YAML map, has no closing `---`, or uses repeated keys, tags, anchors, or aliases
- A frontmatter field of the wrong form, such as `title: [Name]`
- Missing or empty `title` when frontmatter is present
- Invalid `effective_date`, `adoption_date`, or `date_of_birth` (not a valid `YYYY-MM-DD` date; placeholders exempt)
- Missing or empty required field: side `name` or `parties`; party `name`, `type`, or `legal_name`; attachment `id`, `title`, or `file`; representative `name`
- Missing image file
- A directive (`{{name:`) inside a `label` or `note`
- Two sides or two parties with the same `name`
- Translation file that does not exist at its declared path
- `{{include:}}` that is not alone in a top-level or preamble paragraph
- Include target missing, not a LegalDown file, or part of a circular include chain
- Included fragment contains frontmatter or a level 1 heading
- Mismatched bilingual structure (heading hierarchy, section ids, definition ids, or declared language sets)
- `amends.title` is empty or missing when `amends` is present
- `amends.file` path does not exist when specified
- `supersedes.title` is empty or missing when `supersedes` uses the object form
- `supersedes.file` path does not exist when specified (Full level)
- `amends.file` chain that returns to a document already in it
- Attachment `id` is not unique across document
- Attachment `id` collides with a section identifier or item/paragraph anchor
- Attachment `file` path does not exist
- LegalDown attachment file contains frontmatter
- LegalDown attachment file contains level 1 heading
- Section identifiers in attachment files are not unique across entire combined document
- `{{attach:}}` references undeclared attachment id
- Malformed `questions` entry (bad id, unknown type, `choice` with fewer than two choices, a question, choice value, or undeclared placeholder id that YAML reads as a boolean/null, a `default` that would not be a valid answer, `questions` or a template's `attachments` not in block style)
- Placeholder type contradicting its declared question, or a placeholder using a `boolean`/`choice` question
- `when=` naming an undeclared question, the wrong form for its type, or an undeclared value
- `{{ref:}}`/`{{term:}}`/`{{attach:}}` that may point to an absent unit where the reference is present
- `{{choose:}}` on a non-decision question, not listing exactly every possible answer, or placed in a heading or frontmatter
- Unclosed comment, or text after a comment on a line that begins with the comment
- Link reference definition (`[label]: destination`)
- Table row with more cells than the header row
- Drafting note inside a list item or another block quote, or with a line that does not begin with `>`
- `{{def:}}` inside a drafting note; a `{{placeholder:}}` or `{{choose:}}` inside a defined term's quotes, inside a link/image destination or title, or next to Markdown it could complete or break (see Templates)
- Linked templates with different questions, non-text defaults, a `text` default present in one language but not another, placeholder types/currencies/units, conditions, or `{{choose:}}` parameter names — or a conditional item or ordinary paragraph without an explicit anchor to match it by (units of the preamble and include lines excepted: they match in order)
- In a template: `{{include:}}` outside the template's own body, a fragment included twice, an attachment file used by two entries or also as a fragment, or a fragment holding a condition or a drafting note
- Assembly: an answers set that cannot be read or repeats a key; a needed decision with no answer and no default; an answer of the wrong form, disagreeing with a currency/unit fixed by its placeholder, or a text answer with `{{` used in frontmatter
- Under the final option: a remaining placeholder, `questions` key, condition, `{{choose:}}`, or drafting note, also in include fragments and LegalDown attachment files; or such a file that the tool did not read (`check-not-performed`)

**Warnings** (should fix):
- Hardcoded numbering in headings
- Circular definitions (scoped to each definition's containing paragraph)
- Raw HTML other than comments in body (printed as plain text)
- Named parameter not defined for the directive (ignored for rendering)
- Stray `{{` in body text that is not followed by a directive name and `:`, or a directive inside a link or image destination or title, or an autolink
- Link address that does not begin with `https:`, `http:`, `mailto:`, or `tel:`
- Unquoted directive value beginning with a typographic quotation mark (auto-curled quote)
- `{#id}`-like marker outside an anchor position (likely misplaced), after another marker, or repeating an attribute
- List that looks accidental: directly after paragraph text without a blank line; followed by an unindented text line; a list with one item (unless nested); an ordered list not numbered 1, 2, 3… (or all 1); an item that begins with another list (`31. 12. 2026`) or contains a heading
- Block quote starting with an alert-like marker (`[!...]`) other than `[!DRAFTING]` — a mistyped drafting note would reach the finished document
- A check that was not performed (`check-not-performed`): tools that do not read includes, attachments, or other linked files report this instead of an Error when the missing file could change the result (for example a `{{ref:}}` into an attachment). It is not a mistake in the document
- Rendered output in which something is left out (`content-not-rendered`), shown for example as `[NOT PROCESSED: include path]`
- `{{ref:}}` whose printed number fits two places, such as item (a) of two lists in one section
- A heading that receives no automatic identifier because another heading or an explicit identifier has the same one (a reference to it is an Error)
- Auto-generated section or definition identifier lost non-transliterable letters or digits (removed punctuation does not warn; explicit id recommended)
- Emphasis markers (`**`, `__`, `*`, `_`) inside or around the quotation marks of a defined term
- Defined term in single quotation marks that holds an apostrophe or another single mark
- Declared definitions never referenced
- Linked translations: an item or paragraph anchor that stands in a different place, such as item (a) in one language and item (b) in the other
- Missing `currency` on `{{money:}}`
- Undeclared `{{field:}}` type when `field_types` frontmatter is present
- Attachment declared but never referenced via `{{attach:}}`
- Document has no frontmatter
- `sides` absent while frontmatter is present — `document_type` structural constraints cannot be verified (single warning; the per-rule Errors apply only when `sides` is present; a document with no frontmatter draws only the no-frontmatter warning)
- Invalid ISO 639-1 code in `language`, `authoritative`, or `translations` keys; `authoritative` not among the document's languages
- Auto-generated identifiers in bilingual linked files when `authoritative` is absent, so that there is no primary
- Declared `legaldown` spec version newer than the implementation supports (implementations must not fail on an unknown version)
- Unknown currency on `{{money:}}` or `{{placeholder: ..., type=money}}`
- Amendment declares `{{def:}}` with the id of an imported definition
- Declared question never used; conditional unit that can never appear (its condition contradicts an enclosing one)
- Assembly: answer for an id that is neither a question nor a placeholder

**Info** (suggestions):
- `{{term:}}` with a `label` in an amendment whose original is not a LegalDown file or has no `file`, so the term cannot be looked up
- Definition used before its declaration point in the document

## Minimal Example

```markdown
---
title: Non-Disclosure Agreement
document_type: contract
sides:
  - name: disclosers
    label: Disclosing Parties
    parties:
      - name: acme
        label: Acme
        type: legal_entity
        legal_name: Acme Corporation
        identification_number: DE-12345678
        address: 123 Main Street, Dover, DE 19901
        representatives:
          - name: John Smith
            title: Chief Executive Officer
  - name: recipients
    label: Receiving Parties
    parties:
      - name: beta
        label: Beta
        type: legal_entity
        legal_name: Beta Industries Inc.
        identification_number: TX-87654321
        address: 456 Oak Avenue, Austin, TX 78701
        representatives:
          - name: Jane Doe
            title: General Counsel
effective_date: 2026-02-01
governing_law: Delaware
language: en
---

This Non-Disclosure Agreement (this "Agreement" {{def: agreement}}) is entered into
between {{party: acme}} and {{party: beta}}. It is governed by the laws of Delaware.

# Definitions {#definitions}

"Confidential Information" {{def: confidential-info}} means any non-public information disclosed
by {{party: acme}} to {{party: beta}}, whether orally or in writing, that is designated as confidential.

"Effective Date" {{def: effective-date}} means {{date: 2026-02-01}}.

# Confidentiality Obligations {#confidentiality}

{{party: beta, label=The Receiving Party}} shall protect the
{{term: confidential-info}} using at least the same degree of care it uses
for its own confidential information.

# Term and Termination {#term}

The {{term: agreement}} commences on the {{term: effective-date}} and continues
until {{date: 2028-02-01}} unless earlier terminated by either party upon
{{duration: 30, unit=D}} written notice.
```
