<div align="center">

# LegalDown 📄

### Markdown for Legal Documents

**Write contracts in plain text. Render to Word or HTML. Track changes with Git.**

LegalDown is an open specification that extends Markdown with legal-specific constructs —
structured sections, cross-references, defined terms, and party references —
so legal documents are human-readable, machine-parseable, and AI-friendly.

[Specification](spec/legaldown-spec.md) · [Templates](spec/legaldown-templates.md) · [Examples](examples) · [LLM Reference](llm/legaldown-spec-llm.md) · [Discussions](../../discussions)

</div>

---

### The Problem

Legal documents live in Word files — a mess of hidden formatting, inconsistent structure, and binary noise. This makes them hard to version-control, hard for AI to process, and fragile to edit. Move one section and half your cross-references break.

### The Fix

A LegalDown document is a **plain text file** you can read in any editor, diff with Git, and feed directly to an LLM. Write once, render anywhere — all section numbering, cross-references, and defined-term links are generated automatically at render time.

---

### Why LegalDown? 🤔

LegalDown is built on a few core ideas:

📝 **Write in plain text.** Documents are readable in any text editor without
proprietary software, plugins, or compatibility concerns. If you can read
this README, you can read a LegalDown document.

🔢 **Never write section numbers.** Move, add, or remove sections freely — the
numbers and the cross-references within the document update when you render.

🎨 **Content and presentation are separate.** Write the document once. Render
it to Word or HTML using any style template you want. Change fonts, margins,
and numbering style without ever touching the document text.

✅ **Errors are caught before you send.** Broken cross-references, undefined
terms, and structural mistakes are validated automatically. A message
says what is wrong and where. What a contract means, and terms you write in plain words,
remain yours to check.

🔀 **Built for version control.** Plain text works naturally with Git. Every
change is tracked, every version is recoverable, and comparing two versions
produces a meaningful, readable diff — not a corrupted Track Changes mess.

✂️ **Simpler by design.** LegalDown encourages clearer, shorter legal documents.
The format does not try to replicate every complexity found in traditional
legal drafting - it forces legal drafting to simplify. Standardized structure makes documents easier to read,
compare, and negotiate.

---

### A Simple Example

Below is a short excerpt from a non-disclosure agreement written in LegalDown:

```markdown
---
title: Non-Disclosure Agreement
parties:
  - id: acme
    legal_name: Acme Corporation
    identification_number: DE-12345678
    address: 123 Main Street, Dover, DE 19901
    representatives:
      - name: John Smith
        title: Chief Executive Officer
  - id: beta
    legal_name: Beta Industries Inc.
    identification_number: TX-87654321
    address: 456 Oak Avenue, Austin, TX 78701
    representatives:
      - name: Jane Doe
        title: General Counsel
language: en
---

This Agreement between {{party: acme}} (the "Discloser" {{def: discloser}}) and {{party: beta}}
(the "Recipient" {{def: recipient}}) takes effect on {{date: 2026-02-01}} and is governed by the laws of Delaware.

# Definitions

"Confidential Information" {{def: confidential-info}} means any non-public information disclosed
by the {{term: discloser}} to the {{term: recipient}}, whether orally or in writing, that is designated
as confidential or that reasonably should be understood to be confidential.

# Confidentiality Obligations {#confidentiality}

The Recipient shall protect the {{term: confidential-info}} using at least the same
degree of care it uses for its own confidential information.

# Exceptions

The obligations in Section {{ref: confidentiality}} do not apply to information
that was publicly known at the time of disclosure.
```

This source renders automatically as a professionally formatted document with:

- 🔢 Section numbers generated from the headings: 1., 2., and 3. here, and 1.1 for a `##` heading. Paragraphs have no numbers unless your style gives them some
- 🔗 "Confidential Information" linked to its definition where `{{term:}}` stands
- 📌 "Section 2" printed and hyperlinked for `Section {{ref: confidentiality}}`
- 🎨 Professional typography and layout applied from a style template

The source file itself remains clean, readable, and numbering-free.

---

### Core Concepts 🧠

**Headings define structure.** The Markdown heading hierarchy directly maps
to the legal document structure. The document title lives in frontmatter.
`#` is a top-level provision. `##`, `###` and deeper are nested provisions.
Heading levels must not skip — no jumping from `#` to `###`.
Underlining a text with `---` does not make a heading: it is an Error, because
a signature line or a rule would otherwise become an article by accident.

**Identifiers make references stable.** Add `{#payment-terms}` to a heading that
something refers to. Cross-references use this identifier, not the section number,
so they never break when sections move. It also works at the end of a list item, so
that "Section 4.2(b)" stays right too. To refer to a paragraph, make it a list item or
a subsection. Headings that nothing refers to need no identifier.

**Cross-references always resolve.** Write `Section {{ref: payment-terms}}` in
your text. The renderer looks up the section and prints its number: "Section 5"
(or whatever number it is). Rearrange the document and it
just works.

**Definitions are tracked.** Declare a defined term by writing it in double quotation marks
and placing `{{def: id}}` right after it — in a Definitions section or inline
at first use. `{{term: id}}` prints the term, links it to its definition, and is an
Error if there is no such definition. Another grammatical form is written
`{{term: id, label=Custom Text}}`.

**Mark what matters, and write the rest.** A contract in LegalDown should read like a
contract. Mark a defined term once in each file, at its first use after the definition,
and write "the Provider" or "the Services" after that. (If your style highlights defined
terms, mark every use.) Use directives for references and for exact dates, amounts, and
periods. Everything else is ordinary text.

**Parties are listed once.** A YAML block at the top of the file, the frontmatter, gives
the full name, address, and representatives of each party. They are printed in a block
under the title, so do not repeat them in the text. The text prints the name with
`{{party: acme}}` and gives the party its role as a defined term, as in `{{party: acme}}
(the "Provider" {{def: provider}})`. Everyone listed signs, except a party marked
`signs: false`, such as the addressee of a notice. The renderer makes the signature
blocks, if its style has them; write the place and date of signing in the text. Terms
that bind the parties, such as the governing law, still belong in the text.

**Schedules are files of their own.** List each one in the frontmatter, and print its
number with `Schedule {{attach: schedule-a}}`:

```yaml
attachments:
  - id: schedule-a                       # different from the identifier of every section
    number: A
    title: "Schedule A: Service Levels"  # contains the number; in quotation marks because of the colon
    file: attachments/service-levels.lgd
```

The file holds only the text, without frontmatter, and its headings begin with `##`.
A PDF can be attached in the same way.

**Placeholders stay inline.** Write `{{placeholder: closing-date}}` or
`{{placeholder: fee, type=money, currency=EUR}}` directly in the text when a
document needs a fillable blank. No frontmatter declaration is required.

**Templates carry their own logic.** A template declares the questions it asks
under `questions` in frontmatter, marks optional or alternative clauses with a
condition on the anchor — `# Non-Solicitation {#non-solicit when=non-solicit}`
— varies a phrase inline with `{{choose:}}`, and leaves guidance for the
drafter in `> [!DRAFTING]` notes. Assembly with a set of answers produces an
ordinary LegalDown document, byte for byte the same in every tool. A template
that validates is guaranteed to assemble into a valid document for every valid
set of answers.

**Values read like text.** Write `{{money: 12500 USD}}` and `{{duration: 30 days}}`,
always with a currency code or an English unit. They print in the format of the
document's language: "4 hodiny" in a Czech contract. Another grammatical form, such as
"do 4 hodin", is written as text. Invoice numbers and other
identifiers are ordinary text.

**Numbering is never in the source.** This is worth repeating. Section
numbers, list enumeration (a), (b), (i), (ii), and cross-reference text
like "Section 3.2" are all generated at render time. The source file
contains none of them. There are two exceptions: text you quote in a block quote,
which is reproduced exactly as written, and the `number` you give an attachment.
References to another document are plain words too: an amendment names "Section 2 (Fees)" of the agreement in plain words, and nothing updates it.

---

### Document Structure at a Glance 🗂️

The text after each `←` explains the line and is not part of the syntax.

```
# Top-level Provision {#identifier}      ← Article / Section; identifier only if referred to
## Subsection                            ← Nested provision (up to 5 levels)
- provision text {#item-id}              ← List item, printed as (a), (b), (c)

{{party: acme}}                          ← Full name of a party
"Defined Term" {{def: term-id}} means... ← Declare a defined term
{{term: term-id}}                        ← Use it; add label=... for another form
Section {{ref: identifier}}              ← Number of a section or list item
Schedule {{attach: pricing}}             ← Number of an attachment
{{date: 2026-06-01}}                     ← Date
{{money: 10000 CZK}}                     ← Amount
{{duration: 30 days}}                    ← Period, with an English unit in every language
{{placeholder: fee, type=money}}         ← Blank to be filled in
{{text: 2*3*4 m}}                        ← Text printed exactly as written
{{include: clauses/late-payment.lgd}}    ← Insert a clause from another file

# Clause {when=question}                 ← Template: optional clause
{{choose: question, a=..., b=...}}       ← Template: phrase chosen by an answer
> [!DRAFTING]                            ← Template: note for the person who fills it in
```

---

### Writing with AI 🤖

Give the model the short [LLM reference](llm/legaldown-spec-llm.md), about 2,500 words with
the syntax, advice, and complete samples, and describe the document you need. Then read the
result as you would any draft, and check it: `python tools/reader.py contract.lgd` in this
repository follows the current draft of the specification, though it knows only some of the
rules (it needs `pip install markdown-it-py pyyaml`). The released validator still follows v0.2 (see Tools below).

---

### File Format 📁

LegalDown files use the `.lgd` extension (short for LegalDown). The
alternative `.legaldown` extension is also supported, and `.legal.md` is
accepted for compatibility with Markdown tooling. Files must be UTF-8
encoded.

---

### Specification 📖

The specification has two parts:

- [`spec/legaldown-spec.md`](spec/legaldown-spec.md) — documents: structure, frontmatter,
  all directives, included files and attachments, rendering, languages, validation, and
  what a tool can claim to do
- [`spec/legaldown-templates.md`](spec/legaldown-templates.md) — templates: questions,
  conditions, choices, drafting notes, and assembly. You need it only for
  templates and drafting notes, or to build tools

Working documents live in [`examples/`](examples) — simple ones to start with, and
advanced ones that use every feature, with a table that says where to find each.

Implementers should also see [`fixtures/`](fixtures), the conformance corpus:
cases for the validation rules, paired with the diagnostics a conforming validator
must produce, plus template assembly cases pinning the exact output a conforming
assembler must generate.

| Version | Status | Document |
|---------|--------|----------|
| Unreleased | 🚧 DRAFT — current: simpler than v0.2 and not compatible with it, see the [overview in the changelog](CHANGELOG.md) | [spec/legaldown-spec.md](spec/legaldown-spec.md), [spec/legaldown-templates.md](spec/legaldown-templates.md) |
| [v0.2](../../releases/tag/v0.2) | Latest release: adds templates | [spec/legaldown-spec.md @ v0.2](../../blob/v0.2/spec/legaldown-spec.md) |
| [v0.1](../../releases/tag/v0.1) | Previous draft | [spec/legaldown-spec.md @ v0.1](../../blob/v0.1/spec/legaldown-spec.md) |

The specification is in early draft. It is not yet stable and may change
before v1.0. Do not build production tooling against a draft version without
following this repository for changes.

---

### Project Status 🚀

LegalDown is in early draft stage. Current priorities:

- [ ] Update the released validator and renderer to the current draft
- [ ] Release it as v0.3
- [ ] Gather community feedback, especially on template assembly (§T7)

This repository holds the specification, examples, conformance fixtures, and two
small scripts in [`tools/`](tools). Implementations verify themselves against [`fixtures/`](fixtures).

---

### Tools 🛠️

The reference implementations are developed in separate repositories. The released versions
follow v0.2, so they report Errors in the new forms of the current draft, such as the sample
above. [`examples/` at v0.2](../../tree/v0.2/examples) has documents that they read.

To bring a document of v0.2 to the current draft, use `tools/migrate.py`. It keeps the wording and names
what you must decide. The released tools cannot read the result, so first see the
[overview in the changelog](CHANGELOG.md).

| Package | What it does | Capabilities (§17.1) |
|---|---|---|
| [`legaldown-validator`](https://github.com/ForLegalAI/legaldown-validator) | Parses, validates, and serializes documents, and assembles templates. Gives the `legaldown` command and Python API | Validate and Assemble, one file |
| [`legaldown-render`](https://github.com/ForLegalAI/legaldown-render) | Renders documents to HTML, DOCX, and plain text, with numbering, cross-references, defined terms, and formatted values. Built on the validator. PDF is planned | Render, one file |

```bash
pip install legaldown-validator   # legaldown validate contract.lgd
pip install legaldown-render      # legaldown-render contract.lgd -o contract.html
```

Watch this repository and follow [Discussions](../../discussions) to stay
informed.

---

### Contributing 🤝

LegalDown is an open standard. Contributions are welcome at any level.

💬 **Have a question about the spec?**
Open a [Discussion](../../discussions). This is the right place for
questions, ideas, and broader conversations.

🐛 **Found an error or ambiguity?**
Open an [Issue](../../issues). Describe what is unclear and what you
expected.

🛠️ **Want to propose a change?**
Start in [Discussions](../../discussions) first to gather feedback, then
submit a pull request against the documents in [`spec/`](spec).
Please read [CONTRIBUTING.md](CONTRIBUTING.md) before submitting.

---

### License

This repository, except the examples and samples, is released under
Creative Commons Attribution 4.0 International (CC BY 4.0).

The documents in [`examples/`](examples) and the samples in this README and in the
[LLM reference](llm/legaldown-spec-llm.md) are released under CC0 1.0: use them in
your own contracts without attribution. See [LICENSE](LICENSE).

These licenses do not govern software implementations of the specification.
Parsers, renderers, editors, and other tools implementing LegalDown
may be released under any license their authors choose.
