<div align="center">

# LegalDown 📄

### Markdown for Legal Documents

**Write contracts in plain text. Render to PDF or DOCX. Track changes with Git.**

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

🔢 **Never write section numbers.** There are no hardcoded numbers in LegalDown
source. Move, add, or remove sections freely — all numbering and cross-references
update automatically when you render.

🎨 **Content and presentation are separate.** Write the document once. Render
it to PDF, DOCX, or HTML using any style template you want. Change fonts, margins,
and numbering style without ever touching the document text.

✅ **Errors are caught before you send.** Broken cross-references, undefined
terms, and structural mistakes are validated automatically. The document
either passes or it tells you exactly what is wrong and where.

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

# Definitions {#definitions}

"Confidential Information" {{def: confidential-info}} means any non-public information disclosed
by the {{term: discloser}} to the {{term: recipient}}, whether orally or in writing, that is designated
as confidential or that reasonably should be understood to be confidential.

# Confidentiality Obligations {#confidentiality}

The {{term: recipient}} shall protect the
{{term: confidential-info}} using at least the same degree of care it uses
for its own confidential information.

# Exceptions {#confidentiality-exceptions}

The obligations in Section {{ref: confidentiality}} do not apply to information
that was publicly known at the time of disclosure.
```

This source renders automatically as a professionally formatted document with:

- 🔢 Section numbers generated (1., 1.1, 2., 2.1, 2.2...) according to your chosen style
- 🔗 "Confidential Information" linked to its definition wherever `{{term:}}` appears (with optional custom display text via `label`)
- 📌 "Section 2" printed and hyperlinked for `Section {{ref: confidentiality}}`
- 🎨 Professional typography and layout applied from a style template

The source file itself remains clean, readable, and numbering-free. To try it,
render the example with [`legaldown-render`](https://github.com/ForLegalAI/legaldown-render)
(see Tools below).

---

### Core Concepts 🧠

**Headings define structure.** The Markdown heading hierarchy directly maps
to the legal document structure. The document title lives in frontmatter.
`#` is a top-level provision. `##`, `###` and deeper are nested provisions.
Heading levels must not skip — no jumping from `#` to `###`.
Underlining a text with `---` does not make a heading: it is an Error, because
a signature line or a rule would otherwise become an article by accident.

**Identifiers make references stable.** Add `{#payment-terms}` after any
heading to give it a stable identifier. Cross-references use this identifier,
not the section number, so they never break when sections move. Anchors also
work below headings — at the end of a list item or paragraph — so clause-level
references like "Section 4.2(b)" stay stable too, and reorder just as safely.

**Cross-references always resolve.** Write `Section {{ref: payment-terms}}` in
your text. The renderer looks up the section and prints its number: "Section 5"
(or whatever number it is). Rearrange the document and it
just works.

**Definitions are tracked.** Declare a defined term by writing it in quotes
and placing `{{def: id}}` right after it — in a Definitions section or inline
at first use — then reference it anywhere with `{{term: id}}`. An optional
`label` parameter — `{{term: id, label=Custom Text}}` — lets you display a
different form of the term (e.g., a grammatically inflected form).
The renderer validates that every referenced term is actually defined,
links it back to its definition, and formats it consistently throughout
the document.

**Parties are listed once.** A YAML block at the top of the file, the frontmatter,
gives the full name, address, and representatives of each party. The text prints
the name with `{{party: acme}}` and gives the party its role as a defined term,
as in `{{party: acme}} (the "Provider" {{def: provider}})`. Everyone listed signs,
except a party marked `signs: false`, such as the addressee of a notice. Terms that
bind the parties, such as the governing law, still belong in the text.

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
document's language: "30 dnů" in a Czech contract. Invoice numbers and other
identifiers are ordinary text.

**Numbering is never in the source.** This is worth repeating. Section
numbers, list enumeration (a), (b), (i), (ii), and cross-reference text
like "Section 3.2" are all generated at render time. The source file
contains none of them. The one exception is text you quote in a block quote,
which is reproduced exactly as written.

---

### Document Structure at a Glance 🗂️

The text after each `←` explains the line and is not part of the syntax.

```
# Top-level Provision {#identifier}      ← Article / Section
## Subsection                            ← Nested provision
### Further detail                       ← Deeper nesting (up to 5 levels)

- provision text {#item-id}              ← Anchor a list item (clause-level reference target)

"Defined Term" {{def: term-id}} means... ← Declare a defined term (term in quotes, tag after)

{{term: term-id}}                        ← Use a defined term
{{term: term-id, label=Alt Text}}        ← Use a defined term with custom display text
{{ref: identifier}}                      ← Cross-reference a section
{{date: 2026-06-01}}                     ← Inline date value
{{money: 10000 CZK}}                     ← Inline monetary amount
{{text: 2*3*4 m}}                        ← Text printed exactly as written
{{placeholder: governing-law}}          ← Inline fillable blank (type from its declared question, else `text`)
{{placeholder: fee, type=money, currency=EUR}} ← Typed inline blank
# Clause {#id when=question}             ← Optional clause in a template (also q:value, !q)
{{choose: forum, courts=..., arbitration=...}} ← Inline phrase chosen by a template answer
> [!DRAFTING]                            ← Drafting note: guidance, removed on assembly
{{party: acme}}                          ← Full name of a party
{{duration: 30 days}}                    ← Inline duration (second … year, always in English)
Schedule {{attach: pricing}}             ← Print the number of an attachment: Schedule B
{{include: clauses/late-payment.lgd}}    ← Insert a clause from another file
```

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

Working documents live in [`examples/`](examples) — a simple tier mirroring the
specification's own examples, and an advanced tier exercising the full feature
surface, with a table mapping every feature to a live example.

Implementers should also see [`fixtures/`](fixtures), the conformance corpus:
cases for the validation rules, paired with the diagnostics a conforming validator
must produce, plus template assembly cases pinning the exact output a conforming
assembler must generate.

| Version | Status | Document |
|---------|--------|----------|
| Unreleased | 🚧 DRAFT — current: corrects v0.2, see the [changelog](CHANGELOG.md) | [spec/legaldown-spec.md](spec/legaldown-spec.md), [spec/legaldown-templates.md](spec/legaldown-templates.md) |
| [v0.2](../../releases/tag/v0.2) | Latest release: adds templates (§15) | [spec/legaldown-spec.md @ v0.2](../../blob/v0.2/spec/legaldown-spec.md) |
| [v0.1](../../releases/tag/v0.1) | Previous draft | [spec/legaldown-spec.md @ v0.1](../../blob/v0.1/spec/legaldown-spec.md) |

The specification is in early draft. It is not yet stable and may change
before v1.0. Do not build production tooling against a draft version without
following this repository for changes.

---

### Project Status 🚀

LegalDown is in early draft stage. Current priorities:

- [x] Complete the v0.1 specification text
- [x] Publish reference examples for common document types
- [x] Publish the validation fixtures corpus (conformance test suite)
- [x] Tag v0.1
- [x] Specify the template language — questions, conditions, inline choices, drafting notes, assembly (§15)
- [x] Publish template assembly cases in the conformance corpus
- [x] Tag v0.2
- [ ] Gather community feedback on v0.2, especially template assembly (§T7)

This repository holds the specification, examples, and conformance fixtures
only. Implementations verify themselves against [`fixtures/`](fixtures).

---

### Tools 🛠️

The reference implementations are developed in separate repositories:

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

This repository, except the examples, is released under
Creative Commons Attribution 4.0 International (CC BY 4.0).

The documents in [`examples/`](examples) are released under CC0 1.0: use them
in your own contracts without attribution. See [LICENSE](LICENSE).

These licenses do not govern software implementations of the specification.
Parsers, renderers, editors, and other tools implementing LegalDown
may be released under any license their authors choose.
