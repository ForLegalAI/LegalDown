# LegalDown Templates
## Version 0.2 DRAFT

**Revision:** 2026-12-26 — change history in [CHANGELOG.md](../CHANGELOG.md)

This document is a part of the [LegalDown Specification](legaldown-spec.md) and has the same version. It defines templates, drafting notes, and assembly. Its sections have the letter T (§T3); a section without it (§5.2) is one of the main document. The words of §1.5 have the same meaning here.

---

## T1. Overview

### T1.1 Parts of a Template

A **template** is a LegalDown document that is filled in and tailored to produce other documents. Besides fillable blanks (`{{placeholder:}}`, §10.7), templates use:

- **Questions** (§T2) — frontmatter declarations of what the person filling the template is asked
- **Conditions** (§T3–§T4) — sections, list items, paragraphs, included files, and attachments that are present only for certain answers
- **Inline choices** (§T5) — a phrase inside a sentence that varies with an answer
- **Drafting notes** (§T6) — guidance for the person using the template, never part of the finished document
- **Assembly** (§T7) — the deterministic transformation of a template and a set of answers into an ordinary LegalDown document
- **The final check** (§16.12) — a validation option that rejects anything left unfinished

A template is not a separate file format; §15 defines when a document is a template, a draft, or final. Assembly turns a template into a draft; a draft whose blanks are all filled is final. All rendering (§13) takes place **after** assembly.

Two design constraints keep templates simple and safe:

- **Conditions attach only to whole structural units** — never to an arbitrary span of text. The single inline construct, `{{choose:}}`, selects between plain-text phrases and cannot contain structure.
- **A condition is a single test of a single answer.** There are no `and`/`or` operators. Nesting one conditional unit inside another requires both conditions; alternatives (§T4) cover choice among several variants.

Together with the absence of hardcoded numbers (§1.2), these constraints make the following property hold: **a template that validates without Errors assembles into a document without Errors for every valid answers set** (§T7.4).

### T1.2 What Is Different in a Template

Every rule of the main document applies to templates, with these differences:

| In every document | In a template |
|---|---|
| A marker holds an identifier (§5.2, §5.7) | It can also hold a condition: `{#id when=...}`, or `{when=...}` alone, which may also stand in the preamble and after an `{{include:}}` (§T3) |
| Identifiers of sections, items, paragraphs, definitions, and attachments are unique (§5.6) | Only those that can appear together must differ (§T4). This applies to `anchor-duplicate`, `def-duplicate-id`, `def-autogen-collision`, `attachment-id-duplicate`, and `attachment-id-collision` |
| A heading receives no automatic identifier where another heading or an explicit identifier has the same one (§5.5) | Only headings and identifiers that can appear together with it count |
| After a change, a reference points to the same place as before (§5.8) | A new alternative (§T4) may join its targets. Where the references also point to an alternative, the tool writes the old identifier explicitly at the changed heading or definition, instead of changing the references |
| A definition imported from an earlier document is present (§7.5) | It is present for every answer |
| A placeholder without `type` is a `text`, and its id is free (§10.7) | It has the type of its question, and some words are not allowed as its id (§T2) |
| `attachments` may be written in any form of YAML (§3.9) | In block style, each entry beginning with `- id:` (§T2) |
| An unknown parameter draws a Warning (§11.2) | In `{{choose:}}`, an Error (§T5) |
| Sections are numbered (§13.1) | After assembly; in the template view, as §T8 defines |
| `ref-ambiguous` is checked (§13.3) | Only after assembly |

---

## T2. Questions

The OPTIONAL frontmatter key `questions` is a map from question id to question declaration:

```yaml
questions:
  fee:
    type: money
    prompt: Fixed fee, excluding VAT
  non-solicit:
    type: boolean
    prompt: Include a non-solicitation covenant?
    default: true
  forum:
    type: choice
    prompt: How are disputes resolved?
    choices:
      courts: State courts
      arbitration: ICC arbitration
    default: courts
```

**Question fields:**

| Field | Status | Description |
|---|---|---|
| `type` | REQUIRED | `text`, `date`, `money`, `duration`, `boolean`, or `choice` |
| `prompt` | RECOMMENDED | The question as presented to the person filling the template — plain text in the document's `language` |
| `default` | OPTIONAL | The answer used when the answers set omits this question. It MUST meet every requirement assembly places on an answer (§T7.1, §T7.2 step 1) — including agreement with a currency or unit fixed by the question's placeholders — so that a template never fails assembly on its own default |
| `choices` | REQUIRED for `choice`; MUST NOT appear otherwise | Map of value id → label, with at least two entries. Value ids follow the identifier format (§5.2); labels are non-empty plain text in the document's `language`. Map order is presentation order |

**Rules:**

- Question ids follow the identifier format (§5.2)
- Question ids, choice value ids, and — in a template — the ids of undeclared placeholders MUST NOT be `y`, `n`, `yes`, `no`, `on`, `off`, `true`, `false`, or `null`. LegalDown reads them as text (§3.1), but other programs that write or read answers sets may turn them into booleans or null
- `questions` MUST be written in YAML block style (one key per line), because assembly edits frontmatter line by line (§T7.2). The same applies to `attachments` in a template: block style, with each entry beginning `- id:`
- `questions` is a structural field: `{{placeholder:}}` MUST NOT appear anywhere inside it (§3.10)
- Other fields on a question declaration are permitted and MUST be ignored. A placeholder MUST NOT stand in them (§3.10)

**Blanks and decisions.** Question types fall into two groups:

- **Value questions** — `text`, `date`, `money`, `duration` — are filled through `{{placeholder:}}`. A placeholder id **is** a question id: when `questions` declares a value question with the same id as a placeholder, the declaration applies to every occurrence of that placeholder, also in frontmatter (§3.10), and each is a use of the question. The placeholder's effective type is then the declared type, and its inline `type` MAY be omitted; if written, it MUST equal the declared type. Declaring a value question is OPTIONAL — an undeclared placeholder behaves exactly as §10.7 defines, and for assembly it is an implicit value question of its effective type, with no prompt and no default
- **Decision questions** — `boolean`, `choice` — are used only by conditions (§T3) and `{{choose:}}` (§T5). They MUST be declared before they can be used, because both constructs depend on the set of possible answers. A `{{placeholder:}}` MUST NOT use a decision question's id

All occurrences of a placeholder id that fix a `currency` or `unit` fix the same one (§10.7), so an answer can always satisfy them.

Question ids share the placeholder namespace (§5.6).

---

## T3. Conditions

**Syntax.** The marker that carries anchors (§5.2, §5.7) MAY also carry a condition:

```markdown
# Non-Solicitation {#non-solicit when=non-solicit}

- processing of personal data under {{attach: dpa}} {#scope-data when=personal-data}

The Client may terminate for convenience on thirty days' notice. {when=!fixed-term}
```

```ebnf
marker    ::= "{" attribute ( ws+ attribute )* "}"
attribute ::= "#" identifier | "when=" condition
condition ::= [ "!" ] identifier [ ":" identifier ]
```

- Each attribute appears at most once in a marker; writing `#id` first is RECOMMENDED. A marker that repeats an attribute, or that carries `#id` where no anchor is allowed (in the preamble, §4.4, or after an `{{include:}}`, §12.1), is not a marker but literal text. It draws `anchor-misplaced` (§16.2), or `condition-invalid` instead when it holds `when=`. After an `{{include:}}`, `include-not-alone` (§16.11) takes the place of `anchor-misplaced`
- A unit has at most one marker. A marker is likewise literal text, with the same diagnostics, when it follows other marker syntax directly or after only spaces, tabs, or a line break, or when it has no text before it in its heading, paragraph, or list item. In `The fee is fixed. {#fee} {when=fixed}`, neither part is a marker; write `{#fee when=fixed}`
- A condition that does not take effect is an Error (`condition-invalid`, §T10), not a Warning: the text would be present for every answer, with `{when=...}` printed in it. This covers marker syntax holding `when=` that is not a marker under the rules above, that stands outside the positions listed below, or that belongs to the first item of a list with which the item around it begins, on the same line (`- - text`) or on the next; without that item, the text after it could leave the list. It covers a condition on an item of a list whose items do not all begin in the same column (a nested list is a list of its own): without the item, the next could become part of the one before it. It also covers a condition on a paragraph or list item that would begin with a link reference definition (§8.7) once its `when=` is deleted (§T7.2 step 3), as `[Note]: TBC {when=draft}` would; write `\[`. Finally, it covers a paragraph or list item in which text, but no letter (Unicode category L or M; those of a directive or comment count as well), stands on the line before a marker holding only `when=`, as in `=== {when=fixed}` or `2024 {when=fixed}`: without the marker, some such lines are an underline or an empty list item
- For that rule, text from an unescaped `{` to the next `}` in the same block, or to the end of the block where none follows, holds `when=` if it contains the word `when`, in any letter case, followed by `=` or `:`, with or without spaces between them. A mistyped marker is therefore reported: `{when = fixed}`, `{When=fixed}`, `{when: fixed}`, `{#fee, when=fixed}`, `{fee when=fixed}`. Directives (`{{...}}`), a brace escaped as `\{`, and the contexts of §11.4 are excluded
- `{#id}` alone is the anchor marker of §5.2 and §5.7, unchanged
- A marker holding only `when=` makes the unit conditional without creating an anchor; on a heading, the section identifier is then auto-generated as usual (§5.3)
- A condition contains no whitespace, quoting, or words, so it reads identically in every document language

**Meaning.** A condition is one test of one decision question:

| Condition | True when |
|---|---|
| `q` | Boolean question `q` is `true` |
| `!q` | Boolean question `q` is `false` |
| `q:v` | Choice question `q` is `v` |
| `!q:v` | Choice question `q` is any value other than `v` |

The identifier MUST be a declared decision question (§T2). The `:v` form MUST be used with a `choice` question and `v` MUST be one of its declared value ids; the bare form MUST be used with a `boolean` question.

**Conditional units.** A condition MAY appear in these positions only:

| Unit | Marker position | Included or removed together |
|---|---|---|
| Section | After the heading text (§5.2) | The heading and the whole section — all content and subsections up to the next heading of the same or a higher level in the same file, or the end of that file (see Presence below) |
| List item | End of the item's first paragraph (§5.7), also in the preamble | The item, including its nested blocks |
| Paragraph | End of a top-level paragraph (§5.7) or a preamble paragraph | The paragraph |
| Include | End of the paragraph of an `{{include:}}` (§12.1) | The whole included file |
| Attachment | A `when` field on the entry in `attachments` (§3.9), holding a condition as a YAML string — quoted when it begins with `!`, which YAML otherwise reads as a tag: `when: "!schedule"` | The attachment |

In the preamble (§4.4) and on an `{{include:}}`, the marker holds only `when=`, without `#id`.

Two versions of one attachment are two entries with the same `id` and `number`, different files, and conditions that exclude each other (§T4). An optional attachment SHOULD stand last, so that no number is missing when it is left out; where that is not possible, `number` and `title` MAY hold a placeholder (§3.10).

**Presence.** The **presence condition** of a unit is the set of conditions that must all be true for it to appear in an assembled document: its own condition, if any, together with the conditions of every unit enclosing it **in the file where it is written** — its ancestor sections and the list items it is nested in — and, for content of an included file, the presence condition of the paragraph holding its `{{include:}}` directive, or, for content of an attachment file, the attachment's condition. For this purpose a section extends to the next heading of the same or a higher level in its own file, or to the end of that file, and an `{{include:}}` paragraph counts as one paragraph of the including file, whatever the included file contains. A unit with an empty presence condition is always present. Directives and definitions are present when the unit containing them is present.

**Includes and attachment files in a template.** An included file in a template MAY contain placeholders and `{{choose:}}` directives, but MUST NOT contain conditions or drafting notes, so that assembly never has to change its structure (`template-fragment-invalid`, §T10). To make it conditional, put the condition on its `{{include:}}` paragraph, or on a section that contains that paragraph; to make an attachment conditional, use its `when` field. A LegalDown attachment file MAY contain conditions and drafting notes. As a file is used only once (§12.2), also where conditions exclude each other, every included file and every attachment has exactly one place and one presence condition.

**Heading hierarchy.** Removing any combination of conditional sections, items, paragraphs, and includes never breaks §4.1. A conditional section always takes its subsections and the includes in it with it, so the heading that follows a removed section is at the same level as the removed heading or higher, and included files only add levels below the heading above them (§12.2). The hierarchy is therefore checked once, on the template as written.

---

## T4. Alternatives and Reference Safety

**Mutual exclusion.** A presence condition is **satisfiable** if some combination of answers makes all its conditions true. This is decided per question: the conditions on a boolean question are satisfiable unless they include both `q` and `!q`; the conditions on a choice question are satisfiable if at least one declared value satisfies all of them. Two units are **mutually exclusive** when the union of their presence conditions is not satisfiable. Defaults (§T2) play no part: any answer is possible.

**Alternatives.** Every uniqueness requirement of this specification — section identifiers and item/paragraph anchors (§5.2, §5.6, §5.7), attachment ids (§3.9), definition identifiers (§7.2), and the collision handling of auto-generated identifiers (§5.5, §7.2) — applies only between declarations that are **not** mutually exclusive. Mutually exclusive declarations MAY share an identifier; they are **alternatives**, and a reference to the shared identifier resolves to whichever alternative is present after assembly. A section and an attachment that exclude each other may share an identifier too, but `{{ref:}}` finds only the one and `{{attach:}}` only the other:

```markdown
# Dispute Resolution {#disputes when=forum:courts}

Disputes are resolved exclusively by the courts of {{placeholder: forum-city}}.

# Dispute Resolution {#disputes when=forum:arbitration}

Disputes are finally settled under the ICC Rules by a sole arbitrator seated in
{{placeholder: forum-city}}.
```

**Reference safety.** Every `{{ref:}}`, `{{term:}}`, and `{{attach:}}` MUST resolve in every assembled document in which it is present. References inside drafting notes are exempt: assembly removes every note, so they never appear in an assembled document (they are still checked against the template as written, §T6). Only a declaration to which the directive can resolve counts: an attachment id for `{{attach:}}`, and any other anchor for `{{ref:}}` (§5.6). In a template, `ref-targets-attachment` is reported only where nothing but attachments has the identifier. A declaration **covers** a reference if, for each question, every answer that the presence condition of the reference allows is also allowed by the presence condition of the declaration. A condition says nothing about other questions, so all their answers are allowed. A reference is safe in each of these cases, and otherwise an Error (`condition-reference-unsafe`, §T10):

- one declaration of its identifier covers it
- there is one question for which, whichever of the answers that the reference allows is given, some declaration covers the reference. It may be a different declaration for each answer
- the reference can never be present (`condition-never-true`)

In the example above, an unconditional `{{ref: disputes}}` is safe, because `forum` has exactly the two values `courts` and `arbitration`, and each has its declaration. In a section with `when=!forum:courts`, the second declaration alone is enough. Where the alternatives depend on two questions together, such as `when=a`, `when=b`, and `when=!b` in a section with `when=!a`, give each its own identifier, or ask one `choice` question instead of the two.

**Terms in plain words.** These checks see only directives. Where a definition has a condition, authors SHOULD mark every use of its term outside that condition with `{{term:}}`. The check then reports each use that can remain without the definition; "the Deposit" in plain words would remain unnoticed.

---

## T5. Inline Choices

The `{{choose:}}` directive selects a plain-text phrase according to the answer to a decision question.

**Syntax:**

```markdown
{{choose: question-id, value-id=text, value-id=text, ...}}
{{choose: question-id, true=text, false=text}}
```

**Examples:**

```markdown
Nothing in Section {{ref: disputes}} prevents interim relief from
{{choose: forum, courts="a competent court", arbitration="a competent court or an emergency arbitrator"}}.

The fee is payable within thirty days of invoice{{choose: vat, true=", plus VAT", false=""}}.
```

**Rules:**

- The positional value MUST be the id of a declared decision question (§T2)
- For a `choice` question, the named parameters are its value ids; for a `boolean` question, they are `true` and `false`
- The directive MUST list **every** possible answer, and MUST NOT list any other parameter — for `{{choose:}}`, an undefined parameter is an Error (`choose-invalid`) rather than the general Warning of §11.2. An empty value (`""`) produces no text. Because every answer must be listed, adding a value to a `choice` question makes each `{{choose:}}` that does not cover it invalid, so no phrase can go missing unnoticed
- Values are plain text, in the document's `language`, and follow §11.3 — quote them when they contain a comma. They are inserted as literal text, so Markdown characters in a value render as written (§T7.3). They MUST NOT hold a character that a `text` answer must not hold (§T7.1; `choose-invalid`), and so no directive. A variant that needs a defined term, a reference, or a blank is written as a conditional unit instead (§T3–§T4)
- `{{choose:}}` is recognized wherever directives are recognized in body text (§11.4). It MUST NOT appear in headings (§4.2), or in frontmatter, where it is recognized like a placeholder, so not in a comment, and reported as `choose-invalid`
- Like a `{{placeholder:}}`, it MUST NOT stand inside the quoted term of a `{{def:}}` (§7.2; `def-term-variable`), or in the two places that §10.7 names (`insertion-boundary`)
- A paragraph, also in a list item or block quote, MUST NOT consist only of `{{choose:}}` directives that can each be empty, apart from spaces, tabs, line breaks (also with a `\` before them), comments, and a marker (`insertion-boundary`, reported once, at the first of them). A `{{choose:}}` **can be empty** if it lists a phrase that is empty or holds only spaces. To make a whole paragraph or list item optional, use a condition (§T3)

Use a condition when a whole unit appears or disappears, and `{{choose:}}` when only words change.

---

## T6. Drafting Notes

A **drafting note** is guidance for the person using a template — when to use a clause, what may be negotiated, what must never change. It is written as a block quote whose first line is exactly `[!DRAFTING]` (letters in any case, as in GitHub-flavoured Markdown alerts):

```markdown
# Non-Solicitation {#non-solicit when=non-solicit}

> [!DRAFTING]
> Twelve months is the firm's standard. Do not extend beyond twenty-four months without
> partner approval.

For {{duration: 12 months}} after the engagement ends, neither party shall solicit ...
```

**Rules:**

- A drafting note is written in the document's `language` and MAY contain several paragraphs and inline formatting. Its extent is its block quote as CommonMark parses it
- A drafting note MUST stand at the top level of its file, not inside a list item or another block quote, and every line of it MUST begin with `>` (after at most three spaces). CommonMark also adds a line without `>` to a block quote when it directly follows the quote's paragraph text ("lazy continuation"), so a clause written there would become part of the note and be deleted with it. Either violation is an Error (`drafting-note-invalid`). Leave a blank line after a note; a note about a list item is written before the list
- A block quote that follows a drafting note, such as a recital, MUST be separated from it by an empty line without `>`. With a line holding only `>` between them, CommonMark reads one block quote, so the recital is part of the note and is deleted with it. No validator can detect this, because a note may have several paragraphs
- A block quote whose first line looks like an alert marker — `[!` followed by letters and `]` — but is not `[!DRAFTING]` is an ordinary quote; validators MUST emit a Warning (`drafting-note-unrecognized`), since a mistyped marker would otherwise leak guidance into the finished document
- Drafting notes MAY appear in templates and drafts — in a template, not inside an included file (§T3). Assembly removes them first, before resolving anything else (§T7.2); the final check rejects any that remain (§16.12)
- Directives inside a drafting note are recognized and validated, so that a `{{ref:}}` in a note cannot go stale unnoticed. A `{{def:}}` MUST NOT appear inside a drafting note, because assembly would remove the definition
- Drafting notes are not conditional units, carry no anchors, and are never numbered
- `[!DRAFTING]` is a fixed keyword, like a directive name, and is never rendered as written: renderers label the note using text from the style template (§13.7), so the label follows the document's language

HTML comments (§8.6) keep their role: notes to whoever edits the source, never rendered. Drafting notes address whoever uses the template, and are rendered while it is in use. The `[!DRAFTING]` form follows the alert syntax of GitHub-flavoured Markdown, so ordinary Markdown viewers display a drafting note as a quote.

---

## T7. Assembly

**Assembly** transforms a template and an **answers set** into a LegalDown document with no template constructs. A draft (§15) is filled by the same procedure: every step applies, and those with nothing to act on change nothing (so a draft's drafting notes are removed and its blank lines collapsed, exactly as for a template). It is a source-to-source transformation: its output is ordinary LegalDown, which can be validated, diffed, negotiated, and rendered like any other document. Assemble is a capability of its own (§17.1).

### T7.1 Answers Set

An answers set is a YAML or JSON map from question id to answer. It is read like the content of frontmatter (§3.1), and a first line `---` and a last line `---` or `...` are ignored: values are used as written, a question without a value has no answer, and tags, anchors, aliases, and repeated keys are not allowed. JSON is read in the same way, so that the number `48000.00` keeps its zeros; a text is safer there, because many programs change numbers when they write JSON. A file that breaks these rules is an Error (`answer-invalid`, §T10), and nothing is assembled.

```yaml
fee: 48000.00 EUR
non-solicit: true
forum: arbitration
forum-city: Vienna
effective-date: 2026-10-01
```

| Type | Answer |
|---|---|
| `text` | A non-empty text on one line, without leading or trailing whitespace (a space or any other character of Unicode category Zs, such as the no-break space U+00A0), and without the characters named below |
| `date` | An ISO 8601 calendar date (`YYYY-MM-DD`) |
| `money` | The value of a `{{money:}}` (§10.3), such as `48000.00 EUR`, with a recognized currency; or the number alone when every placeholder for the question fixes the same `currency` |
| `duration` | The value of a `{{duration:}}` (§10.5), such as `6 months`; or the number alone when every placeholder for the question fixes the same `unit`, if the number is valid with that unit |
| `boolean` | `true` or `false`, in lower case |
| `choice` | One of the question's declared value ids |

A `text` answer MUST NOT hold `` ` ``, `<`, `>`, `{`, `}`, `|`, or a control character (Unicode category Cc, which includes the tab), a line or paragraph separator (U+2028, U+2029), or a code that is no character and that YAML does not allow (U+FFFE, U+FFFF, or half of a surrogate pair). They could complete something that stands before the blank, end a table cell, or begin a directive. All other characters are allowed. An address such as `Jan Novák <jan@example.com>` is written `Jan Novák, jan@example.com`. The diagnostic SHOULD name the character.

A `default` in a question declaration takes the same form. An amount in either also draws `money-amount-ambiguous` where §10.3 says so. Answers keyed by an id that is neither a declared question nor a placeholder id in the template, its included files, or its attachment files are reported (`answer-unknown`, §T10) and ignored. One answers set serves every language version of a template (§14). A `text` answer is inserted as given into each of them, so it suits names, addresses, and numbers, and not text that has to be translated.

### T7.2 Procedure

An implementation MUST refuse to assemble a template that has Errors (§16, §T10). Given a template with no Errors and an answers set, it MUST produce its output by applying the following steps to the template and, with the same answers set, to each of its included files (§12.2) and LegalDown attachment files (§12.4). Steps 2–7 work file by file, using the extents and presence conditions of §T3; only step 8 looks at the combined document. Each included file whose `{{include:}}` paragraph remains after step 2, and each LegalDown attachment file whose entry remains, is written to an output file at the same relative path; the others produce no output, and where the output is written is implementation-defined. Non-LegalDown attachment files (§3.9) are not assembly output: they are referenced unchanged. Output keeps the template's relative layout, so that every relative path in it — to non-LegalDown attachments, images, amended documents, and linked translations — resolves as it did from the template. An implementation MUST NOT write outside the output location: where a path such as `../shared/terms.lgd` would lead out of it, the implementation places the whole layout deeper inside, or refuses. An implementation that writes the output away from the template SHOULD place copies of those files at the same relative paths. A translation group (§14) is assembled together: every linked template, with the same answers set, into the same output location. Frontmatter steps apply to the template's frontmatter. Assembling a template that has included files, LegalDown attachment files, or `translations` (whose linked templates are assembled with it) reads other files; §17.1 says when an implementation must refuse it.

Two terms are used below. A **blank line** is a line that is empty or holds only spaces and tabs. An **empty line** is one that holds nothing but its line ending. Assembly keeps a byte order mark and the ending of every line it keeps; a line it adds ends like the first line of the same file. A frontmatter **entry** is a line together with every following line that is blank, a YAML comment line (its first non-space character is `#`), or indented more deeply than it, excluding blank and comment lines at its end — for example, the `questions:` line with the whole map beneath it, or one `- id:` item of `attachments` with its fields. Frontmatter edits are made entry by entry, which is why §T2 requires `questions` and `attachments` in YAML block style.

1. **Answers.** Every question — declared, or implicit (an undeclared placeholder, §T2) — takes its answer from the answers set, or else from its declaration's `default`. All answers are validated before any output is produced. An answer of the wrong form for its question's type (§T7.1), or one that disagrees with a currency or unit fixed by a placeholder, is an Error (`answer-invalid`). A decision question is **needed** when a condition or `{{choose:}}` that uses it lies in a unit whose enclosing conditions are all true and outside any drafting note — so a question asked only inside an absent section, or only inside a drafting note, needs no answer; a needed decision question with neither an answer nor a `default` is an Error (`answer-missing`). Either Error stops assembly.
2. **Removal.** Delete every drafting note — its whole extent (§T6). Then evaluate the presence condition of every conditional unit and remove each unit that is absent, with everything it contains. A removed unit's lines run from its first line through its last non-blank line; for a section, through the last non-blank line before the next heading of the same or a higher level in the same file, or the end of that file. What is left in their place is stated below. A removed `{{include:}}` paragraph is removed like any paragraph, and its file produces no output. A removed attachment's entry is deleted from `attachments`; if no attachment remains, the `attachments` entry itself is deleted.

   A **run** is a longest sequence of deleted drafting notes and removed units with nothing but blank lines between them; those blank lines are deleted with it. Let *A* be the last non-blank line before the run and *B* the first non-blank line after it, both read as they stand in the template. The first case that applies decides what takes the place of the run:

   - **Nothing**, where *B* begins an item of a list that *A* belongs to, directly or through a nested list
   - **A separator**, where *B* could otherwise become part of what stands before the run: *A* belongs to a list that *B* does not belong to, and *B* begins with a space, a tab, or a list-item marker: `-`, `+`, or `*`, or one to nine ASCII digits and `.` or `)`, and then a space, a tab, or the end of the line. An empty line, the line `<!-- -->`, and an empty line are inserted. The comment is indented like the first line of the least indented note or unit in the run (in columns, as CommonMark counts them), with spaces. It is not rendered (§8.6), and it keeps two lists apart, so that the items of the second are not numbered on from the first
   - **One empty line**, in every other case. Without it, a `---` that follows a removed item could become the underline of the text before the item (§4.1)

   When some but not all items of an ordered list are removed, the remaining items are renumbered in source: the first remaining item is given the number of the first item of the list, with the digits written in the template, the second remaining item that of the second item, and so on. A list numbered 1, 2, 3 that loses its first item becomes 1, 2; a list numbered 1, 1, 1 becomes 1, 1. A number with fewer digits than the one it replaces is filled with leading zeros to the same width (`10.` becomes `09.`), so that the item's content keeps its column; where the number would have more digits, the item keeps its own. Without this step, a list could begin with `2.` or skip a number, and draw `list-suspicious` (§8.2). Each nested list is treated separately.
3. **Markers.** In every remaining marker, delete the `when=` attribute together with the whitespace that separated it from the other attribute. A marker left empty (`{}`) is deleted together with the spaces and tabs between it and the text before it; at the start of a line, the indentation stays. If that leaves the line blank or holding only comments, a `\` that ends the line before it and is not itself escaped is deleted, and so is the line itself if it is blank. On every remaining attachment, delete its `when` entry.
4. **Choices.** Replace each remaining `{{choose:}}` with the phrase listed for the answer, inserted as §T7.3 defines.
5. **Blanks.** Replace each remaining `{{placeholder:}}` whose question has an answer (step 1):
   - in the body — `text` by the answer, inserted as §T7.3 defines; `date` by `{{date: YYYY-MM-DD}}`; `money` by `{{money: NUMBER CODE}}`; `duration` by `{{duration: NUMBER UNIT}}`: the number as the answer writes it, one space, and the currency or unit from the answer or else from the placeholder. The unit is written in the singular when the number is exactly `1`, and in the plural otherwise
   - in frontmatter — the directive text inside the quoted scalar is replaced by the answer as plain text: `text` as written; `date` as `YYYY-MM-DD`; `money` as `NUMBER CODE`; `duration` as `NUMBER UNIT`, formed in the same way. The result is escaped for the enclosing YAML scalar: in a double-quoted scalar, `\` and `"` become `\\` and `\"`; in a single-quoted scalar, `'` becomes `''`

   Placeholders without an answer stay, and the output is a draft (§15); because step 6 deletes `questions`, each one whose type came from its declaration gets that type written inline — `, type=TYPE` inserted directly after its id, unless a `type` is already written — so that it keeps its type, and with it any `currency` or `unit` parameter, in the draft.
6. **Questions.** Delete the `questions` entry.
7. **Blank lines.** In each output file, outside code blocks and raw HTML blocks, replace each longest sequence of blank lines in the body with a single empty line that has the line ending of the first of them, and end the file with exactly one line break. An output file left with no non-blank line is written as an empty file (zero bytes).
8. **Output check.** Validate the assembled document, with every output file, as a validator does, for the files covered by the claim to Assemble (§17.1), without the final option (§16.12), and report the diagnostics under their normal rule ids. Files that assembly leaves unchanged, such as non-LegalDown attachments and images, are resolved from the template's location. If the output has an Error, assembly has failed: the implementation MUST report the failure and MUST NOT present the output as an assembled document. It MAY make the output available for diagnosis, clearly marked as failed. For a translation group, an Error in one language version fails the whole group. This step changes nothing in the output.

No other byte of the template changes. Two conforming implementations therefore produce byte-identical output from the same template and answers set. Only for a character that one of them does not know, because it uses an older version of Unicode, can one insert a text as it is and the other as `{{text: "…"}}` (§T7.3). Both print the same.

### T7.3 Inserting Text

A phrase of a `{{choose:}}`, and the answer of a `{{placeholder:}}` whose effective type is `text`, is literal text: the assembled document prints it exactly as written. Placeholders of other types are replaced by directives.

**How text is inserted.** A text is inserted as it is if all of the following conditions hold, and otherwise as `{{text: "…"}}`, with `\"` for `"` and `\\` for `\`. So ordinary names, addresses, and amounts stay plain, and only unusual text appears in a directive. Each blank and choice is judged in the text as it stands after step 3, before any of them is filled. "Directly before" and "directly after" it stand the characters written there, also those of a directive or comment. A line is a line of the file, with its list and quote markers and without its line ending. A space is U+0020. Letters are the characters of the Unicode categories L and M, digits those of category N.

A directive or comment is one that §11.4 recognizes; text that looks like one, after a backslash or in a code span, is ordinary text. Only where a condition says so are directives and comments not counted. Everywhere else, their characters count like any others, so a line that holds a directive holds letters.

- **Before it.** In its paragraph or table cell, no `[`, `<`, or `{` stands before it, and no `&` stands between it and the last space or line ending before it, or the start of the paragraph or cell. Directives and comments do not count here
- **Characters.** The text holds only letters, digits, spaces, and `, . : ' ’ ( ) / % § $ € £ @ # & + - – —`, and at least one letter or digit
- **Start of a line.** The text begins with a letter, or a letter or `|` stands anywhere before it on its line
- **Bold and italics.** No `*` or `_` stands directly before or after it
- **End.** If the text ends with a space, a letter or digit stands directly after it. If the text holds an `&` after its last space, a space, `,`, `.`, `)`, the end of the line, or the end of the emphasis that the text fills stands directly after it

A text that **fills an emphasis**, as in `**{{placeholder: name}}**`, needs neither "Start of a line" nor "Bold and italics". It fills one if all of the following hold:

- the same run of `*`, or of `_`, stands directly before and directly after it
- the first run stands at the start of the line, or directly after a space or `(`
- the second run stands at the end of the line, or directly before a space, `,`, `.`, `;`, `:`, or `)`
- no other `*` or `_` stands before it in its paragraph or table cell, outside directives and comments
- the text neither begins nor ends with a space

An **empty phrase** is left out if all of the following hold, and otherwise inserted as `{{text: ""}}`:

- "Before it" holds, and a letter stands anywhere before it on its line
- the nearest character before it on the line that is not a space is a letter, a digit, or one of `, . ; : ( ) { }`
- the nearest character after it on the line that is not a space is one of these as well; or the line ends directly after it, and a letter, a digit, or one of `, . ; : )` stands directly before it

| Template text | Answer or phrase | Assembled text |
|---|---|---|
| `sold to {{placeholder: name}} in 2026` | `Smith & Co.` | `sold to Smith & Co. in 2026` |
| `**{{placeholder: name}}** (the` | `Novák s.r.o.` | `**Novák s.r.o.** (the` |
| `due on {{placeholder: day}}` | `31. 12. 2026` | `due on 31. 12. 2026` |
| `{{placeholder: day}}`, first on its line | `31. 12. 2026` | `{{text: "31. 12. 2026"}}` |
| `write to {{placeholder: mail}}` | `jan_novak@example.com` | `write to {{text: "jan_novak@example.com"}}` |
| `invoice{{choose: vat, true=", plus VAT", false=""}}.` | empty | `invoice.` |

### T7.4 The Assembly Guarantee (Non-Normative)

If a template has no Errors, no document assembled from it has Errors — read where the files it references resolve at the same relative paths as they did from the template (§T7.2). The guarantee covers the Errors of §16 and §T10 that depend on the document alone, provided that every check on the template was performed (§17.2). It does not cover the final option (§16.12), checks an implementation adds, or anything that depends on the style template (§13.7), which can change after assembly.

| Could fail after assembly | Prevented by |
|---|---|
| Skipped heading levels (§4.1) | Conditional sections always take their subsections with them, and every file keeps the hierarchy on its own (§12.2, §T3) |
| Broken `{{ref:}}`, `{{term:}}`, `{{attach:}}` | Reference safety (§T4) |
| Duplicate identifiers | Uniqueness between non-exclusive declarations (§T4) |
| Changed automatic identifiers | A heading keeps the identifier it has in the template. One that has none there may receive one, but no reference uses it (§5.5) |
| Text joined with its neighbors by a removal, such as an underline formed by a following `---` (§4.1) | What takes the place of a removed unit (§T7.2 step 2), and the column of list items (§T3) |
| Invalid dates, amounts, durations | Answer validation (§T7.2 step 1) |
| A missing phrase | `{{choose:}}` lists every answer (§T5) |
| Inserted text read as Markdown or directives | How text is inserted (§T7.3), and where a blank or choice may stand (§10.7, §T5) |
| A defined term or its identifier changed by an answer | `def-term-variable` (§7.2, §T5) |

The output check (§T7.2 step 8) is the safety net behind this guarantee. If it finds an Error, the implementation has a defect or this specification has a gap, and the case should be reported to its maintainers. It cannot find a fault that is not an Error in the output, such as text that became a list item by accident; preventing those is the task of the rules above.

Warnings may still appear — for example `def-unreferenced` when a term was used only in a removed section — because a Warning asks for review rather than signalling a broken document.

---

## T8. Rendering Templates

A renderer asked to render a template **with** an answers set assembles it first (§T7), including the output check (§T7.2 step 8), and renders the result. If the assembly fails, it reports the failure and does not render the output as a document. A renderer asked to render a template **without** answers produces a template view, in which:

- Every conditional unit MUST be marked visibly, together with its condition. The label and layout are implementation-defined and SHOULD come from the style template (§13.7) rather than fixed text, so that they follow the document's language
- Every `{{choose:}}` MUST show all of its phrases, in the order written. The RECOMMENDED form uses symbols only: `[a competent court / a competent court or an emergency arbitrator]`
- Drafting notes SHOULD be rendered in a visually distinct style (§T6)
- Placeholders render as defined in §13.5; renderers MAY display the question's `prompt`
- Numbering is implementation-defined; alternatives that share an identifier SHOULD share a number
- A `{{choose:}}` that is not malformed (§11.4) but violates §T5 renders as `[INVALID CHOICE: question-id]`, or `[INVALID CHOICE]` when the question id cannot be determined, and the validation Error is reported

A renderer MUST NOT resolve conditions or `{{choose:}}` without an answers set, and MUST NOT silently omit conditional content (§17.2).

---

## T9. Linked Templates

Linked translations (§14) that are templates MUST match in the following, so that one answers set assembles every language version to the same structure:

- They declare the same question ids, types, choice value ids, and `default` values. A `text` question's default is translated, so they need only agree on whether it has one
- They use the same placeholder ids, also in frontmatter, with the same effective types and fixed `currency` or `unit`
- They carry the same conditions on the same units. For every identifier (section identifier, item or paragraph anchor, attachment id), the set of conditions on the units that carry it is identical, which covers alternatives sharing an identifier (§T4). Every conditional list item and ordinary top-level paragraph MUST therefore carry an explicit anchor. Units that cannot carry one are compared in order: conditional paragraphs and list items of the preamble (§4.4), and conditional `{{include:}}` paragraphs (§12.1) within their section
- They declare each definition under the same conditions: for every definition identifier, the presence conditions (§T3) of its `{{def:}}` directives are the same
- They list the same parameter names in corresponding `{{choose:}}` directives

Only `prompt`, choice labels, `text` defaults, drafting notes, and `{{choose:}}` phrases are translated.

Where an item or paragraph anchor stands (`translation-position-mismatch`, §14.2) is compared before assembly, and alternatives that share an anchor (§T4) are compared where they carry the same condition.

---

## T10. Validation

These checks apply to every document (§15):

| ID | Check | Level |
|---|---|---|
| `question-invalid` | Each `questions` entry is well-formed; in a template, no `{{placeholder:}}` without an entry has one of the ids that §T2 excludes, such as `no`, and `questions` and `attachments` are in YAML block style (§T2) | Error |
| `question-unused` | Each declared question is used by a `{{placeholder:}}`, a condition, or a `{{choose:}}` | Warning |
| `placeholder-question-mismatch` | A placeholder's inline `type` equals the type of its declared question, and no placeholder uses a decision question's id (§T2) | Error |
| `condition-invalid` | Each condition names a declared decision question and value in the right form, no text holding `when=` fails to be a condition, and the items of a list with a conditional item begin in the same column (§T3) | Error |
| `condition-never-true` | Each conditional unit's presence condition is satisfiable (§T4); otherwise the unit can never appear | Warning |
| `condition-reference-unsafe` | Each `{{ref:}}`, `{{term:}}`, and `{{attach:}}` outside drafting notes resolves whenever it is present (§T4) | Error |
| `choose-invalid` | Each `{{choose:}}` names a declared decision question, lists exactly its possible answers, appears outside frontmatter, and has no phrase with a character that is not allowed (§T5) | Error |
| `drafting-note-invalid` | Each drafting note stands at the top level of its file, and every line of it begins with `>` (§T6) | Error |
| `drafting-note-def` | No `{{def:}}` appears inside a drafting note (§T6) | Error |
| `template-fragment-invalid` | No included file of a template contains a condition or a drafting note (§T3) | Error |
| `drafting-note-unrecognized` | A block quote whose first line looks like an alert marker (`[!` letters `]`) but is not `[!DRAFTING]` (§T6) | Warning |
| `translation-template-mismatch` | Linked templates match as §T9 requires | Error |

Assembly checks, reported only when a template or draft is assembled with an answers set:

| ID | Check | Level |
|---|---|---|
| `answer-missing` | Every needed decision question has an answer or a `default` (§T7.2) | Error |
| `answer-invalid` | The answers set can be read, and every answer has the form its question requires (§T7.1, §T7.2) | Error |
| `answer-unknown` | Every answer id is a declared question or a placeholder id of the template, its included files, or its attachment files | Warning |
