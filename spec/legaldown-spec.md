# LegalDown Specification
## Version 0.2 DRAFT

**Revision:** 2026-12-24 — change history in [CHANGELOG.md](../CHANGELOG.md)

---

## 1. Introduction

### 1.1 Purpose

LegalDown is a plain text markup language for authoring legal documents — including contracts, unilateral acts (notices, declarations, powers of attorney), and collective acts (internal regulations, bylaws, policies). It extends standard Markdown with legal-specific constructs enabling structured authoring, automated validation, intelligent rendering, and version control integration. LegalDown is the document format standard of the LeGit legal document management ecosystem, but is designed as an open, independent standard usable with any compatible tooling.

### 1.2 Design Principles

**Human-readable first.** Legal professionals must be able to read and edit LegalDown source files without specialized tools. A document in LegalDown should be immediately comprehensible to any lawyer opening it in a plain text editor.

**Separation of content and presentation.** Document structure, hierarchy, and content are defined independently of visual formatting, numbering, and styling. A LegalDown document contains no hardcoded section numbers. All numbering is generated at render time by the renderer according to a configurable scheme. This means sections can be freely added, removed, or reordered without any manual renumbering. Text quoted in a block quote is the one exception: it is reproduced as written, numbers included (§8.4).

**Machine-parseable.** Document structure must be unambiguous for automated processing, validation, transformation, and AI analysis.

**Simplicity through standardization.** LegalDown intentionally encourages simpler legal document structures. The format does not attempt to reproduce every complexity found in traditional legal drafting. Standardized templates and enforced structure make documents easier to read, compare, and review.

**Version control native.** Plain text format is optimized for meaningful diffs, intelligent merging, and collaborative editing through Git-based tooling.

**Minimal extensions.** LegalDown extends standard Markdown only where strictly necessary for legal-specific needs. Where standard Markdown constructs are sufficient, they are used unchanged.

**Open standard.** LegalDown is not proprietary. The specification is publicly available and any tooling may implement it.

### 1.3 Relationship to Standard Markdown

LegalDown is based on [CommonMark 0.31.2](https://spec.commonmark.org/0.31.2/), extended with the table syntax of [GitHub Flavored Markdown](https://github.github.com/gfm/#tables-extension-) (GFM), and no other GFM extension. Where this specification says "Markdown" or "standard Markdown", it means this combination. Implementations MUST parse the document body as these two specifications define, except where this specification states otherwise; the order in which Markdown and LegalDown constructs are recognized is defined in §11.4. LegalDown adds:

- YAML frontmatter for document metadata
- Section identifier syntax
- Cross-reference directives
- Definition declaration and reference directives
- Placeholder directives
- Template constructs — questions, conditions, inline choices, and drafting notes (Section 15)
- File inclusion directives
- Validation requirements for legal-specific constraints

LegalDown also restricts CommonMark, so not every CommonMark document is a valid LegalDown document, or renders in full:

- Headings have at most five levels and do not skip levels (§4.1), and heading text is plain text (§4.2)
- Raw HTML other than comments has no effect and is printed as written (§8.7)
- Link reference definitions are not allowed (§8.7)
- A table row has no more cells than the header row (§9.1)
- Image paths are relative file references, never URLs (§2.3)

Some constructs are parsed as CommonMark defines but given a legal meaning: list markers outside block quotes are replaced by legal enumeration at render time (§13.2), and a block quote that begins with `[!DRAFTING]` is a drafting note (§15.6).

### 1.4 Relationship to LeGit

LegalDown is the document format. LeGit is the Git-based legal document versioning and negotiation platform. LegalDown documents are the native format of LeGit repositories, but LegalDown can be used independently of LeGit with any compatible renderer or validator.

### 1.5 Conformance

Throughout this specification:

- **MUST** / **MUST NOT** — absolute requirement / prohibition
- **SHOULD** / **SHOULD NOT** — recommended but not mandatory
- **MAY** — optional feature

Implementations claiming LegalDown conformance MUST support all MUST requirements within the scope of their claimed conformance level — Core, Rendering, or Full (see Section 17).

---

## 2. File Format

### 2.1 Encoding and Extension

LegalDown documents:

- MUST be encoded in UTF-8. Implementations MUST refuse a document with any other encoding, and treat any other LegalDown file with it, such as a fragment or an attachment file, as missing. A byte order mark at the start of a file SHOULD NOT be written; implementations MUST ignore one that is present, so that the frontmatter after it is recognized
- MUST use the file extension `.lgd`, `.legaldown`, or, for compatibility with Markdown tooling, `.legal.md`, in any letter case
- SHOULD use Unix-style line endings (LF) but MAY use CRLF. A line ending is never part of the line's content, so both read the same

### 2.2 Document Sections

A LegalDown document consists of two parts in order:

1. **Frontmatter** (OPTIONAL) — YAML metadata block
2. **Body** (REQUIRED) — Document content in LegalDown markup

> **Note:** Signature blocks are NOT defined in LegalDown markup, and their generation is **implementation-defined** in this version of the specification. Renderers SHOULD generate signature blocks automatically from frontmatter — for contracts from all sides, for unilateral acts from the issuer side, for collective acts from the issuer side and `adopted_by` — but the content and layout of generated blocks (signing lines, representatives, dates, places, capacities) are left to the implementation and its style template (§13.7). Where an implementation generates signature blocks, party `legal_name` MUST appear on them (§3.6).

### 2.3 File References

LegalDown documents reference external files in several places: `{{include:}}` (§12), `attachments[].file` (§3.9), `amends.file` (§3.8), `supersedes.file` (§3.2), `translations` (§14), and image paths (§8.7). Each path is resolved from the folder of the file it is written in: a path in an include fragment or an attachment file starts from the folder of that fragment or attachment, not from that of the main document. Two paths name the same file when, each resolved from its folder, they are the same path, as `terms.lgd` and `parts/../terms.lgd` are. For the rules about cycles (`include-cycle`, `amends-cycle`), two paths also name the same file when they lead to the same file on disk, for example through a symbolic link. All such paths:

- MUST be relative paths. An absolute path, or any path beginning with a URI scheme (`https://`, `file://`, etc. — a scheme makes the target absolute regardless of filesystem syntax), is a validation Error. Remote resources are therefore never fetched while processing a document
- MUST separate folders with `/`. A path that contains a backslash or begins with a drive letter (`C:`) is the same Error (`path-not-relative`, §16.2), because it works on one operating system only. An image path is first read as Markdown reads it, so that `https&#58;//` is `https://`; but any backslash in its source is this Error, even one that Markdown reads as an escape
- Are otherwise used as written: `%20` is not read as a space. An image path with spaces is written in angle brackets, `![Plan](<site plan.png>)`
- MUST resolve to a location within the **document root** when one is configured. The document root is a boundary directory outside which no referenced file may be read; a path that escapes it (e.g., via `../` traversal) is a validation Error
- This specification defines **no default document root**: when none is configured, the containment check does not run, and paths such as `../shared/definitions.lgd` are valid. Implementations that process documents they do not control — hosted validators, renderers, and services — MUST support configuring a document root and SHOULD require one
- At Core (§17.2), these checks are made on the path as written, without opening anything. File **existence** checks remain Full-level (§17.4) per each feature's validation table
- With a document root, an implementation MUST NOT read a file, or report whether it exists, unless the file still lies inside the root after every symbolic link in its path and in the root is followed. Otherwise it reports `path-outside-root`

This is a safety boundary for hosted validators and renderers: a document must never be able to read files outside the tree it belongs to.

---

## 3. Metadata (Frontmatter)

### 3.1 Format

Documents SHOULD include YAML frontmatter as the first element, delimited by triple dashes:

```yaml
---
legaldown: "0.2"
title: Master Service Agreement
subtitle: Between Acme Corporation and Beta Industries Inc.
version: 1.0
document_type: contract
effective_date: 2026-02-01
field_types:
  invoice-id: Invoice identifier
  cadastral-id: Cadastral territory identifier
sides:
  - name: providers
    label: Providers
    parties:
      - name: acme-corporation
        label: Acme
        type: legal_entity
        legal_name: Acme Corporation
        identification_number: DE-12345678
        address: 123 Main Street, Dover, DE 19901
        representatives:
          - name: John Smith
            title: Chief Executive Officer
  - name: clients
    label: Clients
    parties:
      - name: beta-industries
        label: Beta
        type: legal_entity
        legal_name: Beta Industries Inc.
        identification_number: TX-87654321
        address: 456 Oak Avenue, Austin, TX 78701
        representatives:
          - name: Jane Doe
            title: General Counsel
      - name: gamma-solutions
        label: Gamma
        type: legal_entity
        legal_name: Gamma Solutions Ltd.
        identification_number: CA-11223344
        address: 789 Pine Road, San Jose, CA 95101
        representatives:
          - name: Bob Johnson
            title: Managing Director
governing_law: Delaware
language: en
tags:
  - SaaS
  - B2B
  - standard
---
```

**Reading the frontmatter:**

- A file whose first line is `---` begins with frontmatter, which ends at the next line that is `---`. Spaces and tabs after the dashes are ignored. This holds for every LegalDown file, so an include fragment or attachment file that begins with `---` breaks `include-has-frontmatter` or `attachment-has-frontmatter`. A file that is to begin with a thematic break writes it as `***`
- The content is a YAML 1.2 map; content that is empty or holds only comments is an empty map. Every value in it is a text, a list, or a map, and a text is read as it is written, after YAML's own quoting and line folding: `01234567` keeps its zero, `1.10` is not `1.1`, `no` is the language code for Norwegian, and quotation marks around such values are not needed. A field with nothing after the colon, or with an unquoted `null` or `~`, has no value. This is YAML's failsafe schema, with "no value" added
- Keys are texts, and MUST NOT be repeated within a map. Tags (`!name`), anchors (`&name`), and aliases (`*name`) MUST NOT be used
- Frontmatter that breaks any of these rules is an Error (`frontmatter-invalid-yaml`, §16.6), reported once, at the first line that breaks one; for a repeated key, that is the later key, and for a missing closing line, line 1. The file then has no readable metadata: validators MUST NOT report `frontmatter-absent` or any rule that needs a value from the frontmatter, such as `title-missing`, `party-unknown`, or a reference into an attachment file or an earlier document. An earlier document (§7.5) or a linked translation (§14) with this Error counts as not read (§17.5)
- A field defined in §3 takes a text, except that `sides`, `parties`, `representatives`, `attachments`, and `tags` are lists, `amends`, `translations`, `field_types`, and `questions` are maps, and `supersedes` is a text or a map. The entries of `tags` and the values of `translations` and `field_types` are texts, and the entries of the other lists are maps. Any other form, such as `title: [Name]`, is an Error (`metadata-form-invalid`, §16.6). The field then counts neither as present nor as missing: validators MUST NOT report a rule that needs its value, such as `party-unknown` where `sides` has the wrong form

### 3.2 Standard Metadata Fields

Frontmatter is OPTIONAL as a block (§2.2) but RECOMMENDED (§3.1). The Status column below applies **when frontmatter is present**: a document without frontmatter is valid, but has no title, parties, or other metadata, and validators MUST emit a Warning (§16.6).

**Frontmatter describes the document; it does not state its terms.** Renderers need not print most of its fields, so the parties may never see them. A term that is to bind them belongs in the body: the governing law, the date on which the document takes effect, the replacement of an earlier document, or the language version that prevails. The fields `governing_law`, `effective_date`, `supersedes`, and `authoritative` then repeat that term for tools, and SHOULD agree with the body. No rule compares the two.

| Field | Status | Description |
|---|---|---|
| `title` | REQUIRED | Document title |
| `subtitle` | OPTIONAL | Document subtitle |
| `version` | OPTIONAL | Document version identifier |
| `legaldown` | OPTIONAL | LegalDown specification version the document targets (e.g., `"0.2"`) |
| `document_type` | OPTIONAL | Document type. Valid values: `contract`, `unilateral_act`, `collective_act`. Default: `contract` |
| `effective_date` | OPTIONAL | Date on which the document takes effect, as stated in the body (`YYYY-MM-DD`) |
| `field_types` | OPTIONAL | Map of custom field type declarations for `{{field:}}` (type name → description) |
| `sides` | RECOMMENDED | Array of sides, each containing a non-empty `parties` array (see Section 3.3) |
| `governing_law` | OPTIONAL | Applicable law, as stated in the body |
| `language` | RECOMMENDED | Primary language (ISO 639-1) |
| `translations` | OPTIONAL | Map of translation files (see Section 14) |
| `authoritative` | OPTIONAL | Language of the version that prevails, as stated in the body (ISO 639-1); this version is also the primary document of a translation group (§14.2) |
| `adopted_by` | OPTIONAL | Body or authority that adopted the document |
| `adoption_date` | OPTIONAL | Adoption date (`YYYY-MM-DD`) |
| `supersedes` | OPTIONAL | Prior document or version superseded by this document — a plain string, or an object with the same fields as `amends` (§3.8) |
| `amends` | OPTIONAL | Object identifying the original document this document amends (see Section 3.8) |
| `attachments` | OPTIONAL | Array of attachment objects declaring documents attached to this document (see Section 3.9) |
| `questions` | OPTIONAL | Map of template question declarations (see Section 15.2) |
| `tags` | OPTIONAL | Classification tags array |

If `legaldown` is present, it declares the specification version the document was authored against. Implementations MUST emit a Warning when the declared version is newer than the version they implement (`0.10` is newer than `0.2`), and MUST NOT fail solely because the declared version is unknown. When the field is absent, implementations process the document under the version they implement. A newer declared version also softens unknown-directive handling — see §11.5.

If `supersedes` is present, it MAY be either a plain string describing the superseded document, or an object with the same fields as `amends` (`title` REQUIRED, `file` OPTIONAL — §3.8). In the object form, `supersedes.file` is a file reference governed by §2.3, and its existence is checked at the Full level (§17.4). Unlike `amends`, a superseded document is never loaded: it is a historical pointer, so no definitions are imported from it.

If `field_types` is present, it MUST be a YAML map where each entry is `type-name: description`.

- Each `type-name` MUST follow the identifier format `[a-z][a-z0-9-]*`
- Each description is plain text that describes the custom value type
- `type-name` values MUST NOT collide with the reserved value-type names `date`, `money`, `duration`, `party`, or `text` (the built-in field specs and placeholder types, reserved so a custom type can never be confused with them)
- If `field_types` is absent entirely, implementations MUST still accept all `{{field:}}` type names that follow the identifier format

### 3.3 Sides and Parties

Parties to a document are organized under **sides**. Each side is a named grouping that contains one or more parties acting together in the document. A contract has at least two sides (for example, "Providers" and "Clients"), and a unilateral or collective act has a side named `issuer` (§16.6).

A side is only a grouping, for display and for `{{side:}}` (§10.8). It does not say that its parties hold their rights or owe their duties jointly, or that one of them acts for the others. Where that is intended, the body says so.

**Side object:**

| Field | Status | Description |
|---|---|---|
| `name` | REQUIRED | ASCII identifier (`[a-z][a-z0-9-]*`), starting with a lowercase ASCII letter and then containing only lowercase ASCII letters, digits, or hyphens; unique across sides |
| `label` | OPTIONAL | Display name (free-form Unicode, any language) |
| `parties` | REQUIRED | Non-empty array of party objects |

```yaml
sides:
  - name: providers
    label: Providers
    parties:
      - name: acme-corporation
        label: Acme
        type: legal_entity
        legal_name: Acme Corporation
        identification_number: DE-12345678
        address: 123 Main Street, Dover, DE 19901
        representatives:
          - name: John Smith
            title: Chief Executive Officer
  - name: clients
    label: Clients
    parties:
      - name: beta-industries
        label: Beta
        type: legal_entity
        legal_name: Beta Industries Inc.
        identification_number: TX-87654321
        address: 456 Oak Avenue, Austin, TX 78701
      - name: john-novak
        type: natural_person
        legal_name: John Novak
        date_of_birth: 1985-03-15
        address: 456 Oak Avenue, Austin, TX 78701
```

**Side rules:**

- `sides` is an array of side objects
- Each side object MUST contain a unique `name`
- Each side object MAY contain a `label`
- Each side object MUST contain a `parties` array with at least one party object

### 3.4 Party Structure

Each party object describes an individual or organization that appears in the document's structured metadata.

**Universal party fields:**

| Field | Status | Description |
|---|---|---|
| `name` | REQUIRED | ASCII identifier (`[a-z][a-z0-9-]*`), starting with a lowercase ASCII letter and then containing only lowercase ASCII letters, digits, or hyphens; unique across ALL parties in the document |
| `label` | OPTIONAL | Display name (free-form Unicode) |
| `type` | REQUIRED | `natural_person` for an individual, also one who acts as a trader; `legal_entity` for every other party |
| `legal_name` | REQUIRED | Full legal name as it appears on official documents |
| `address` | RECOMMENDED | Address |

**Additional fields for `legal_entity`:**

| Field | Status | Description |
|---|---|---|
| `identification_number` | RECOMMENDED | Registration or identification number |
| `representatives` | RECOMMENDED | Array of representative objects (see Section 3.5) |

**Additional fields for `natural_person`:**

| Field | Status | Description |
|---|---|---|
| `date_of_birth` | OPTIONAL | Date of birth (`YYYY-MM-DD`) |

`legal_entity` does not say that the party has legal personality. Where the applicable law does not allow something to be a party itself, such as a trust that acts through its trustee, declare the person who contracts for it.

A `natural_person` MAY also include `identification_number` (OPTIONAL) when the individual has a registration or national identification number (national ID, birth number, passport, etc.). `identification_number` is the reserved field name for this value across **all** party types — prefer it over a custom field so tooling can locate the identifier consistently. It is never required for a natural person, since not every individual has such a number.

Include only the personal data that is needed to identify an individual. In many countries that is the date of birth, and in others the address is enough. What the frontmatter holds may be printed (§3.6), and it stays in the file and its version history.

Additional custom fields MAY be included on any party object. Implementations MUST ignore unknown party fields rather than failing. This allows organizations to include jurisdiction-specific information, tax identifiers, or any other relevant party metadata.

### 3.5 Representatives

Representatives are those who act on behalf of a party, such as its directors or the holder of a power of attorney. The `representatives` field is an array of representative objects, allowing multiple representatives per party. It is RECOMMENDED for `legal_entity` parties and MAY be used for any party where such information is relevant.

```yaml
representatives:
  - name: John Smith
    title: Chief Executive Officer
  - name: Jane Doe
    title: General Counsel
```

**Representative fields:**

| Field | Status | Description |
|---|---|---|
| `name` | REQUIRED | Full name of the representative |
| `title` | OPTIONAL | Title or role of the representative |

A representative may be an entity, as where a company is the director of another company. Its `name` is then the name of that entity, and `title` can say who signs for it: `title: "Director, represented by Jane Doe"`.

### 3.6 Rendering Rules

- Side `label` is used for display; if absent, renderers MUST derive a fallback from the `name` by replacing hyphens with spaces and capitalizing each word (`disclosing-parties` → "Disclosing Parties") — no pluralization or other language-dependent transformation is applied, so providing a `label` is RECOMMENDED
- Party `label` is used for display; if absent, renderers MUST fall back to `legal_name`
- Renderers SHOULD print a **parties block** between the title and the preamble. It gives, for each side, the display name of the side and, for each party, the `legal_name`, the party `label` where it differs (so that a reader learns who "Supplier" is), and those of the fields `identification_number`, `date_of_birth`, `address`, and `representatives` that are present. A style template MAY arrange the block differently or leave it out (§13.7)
- Where an implementation generates signature blocks (§2.2), party `legal_name` MUST appear on them
- `{{party: <party-name>}}` resolves against party `name` and renders `label`, falling back to `legal_name`

A parties block may look like this:

```
Providers
    Acme Corporation (Acme)
    Identification No.: DE-12345678
    Address: 123 Main Street, Dover, DE 19901
    Represented by: John Smith, Chief Executive Officer
```

`{{party:}}` prints only the short display name, so a document needs another place that identifies each party in full. Many contracts do that in the preamble. An author who writes the full details there SHOULD use a style template that leaves the block out, so that they are not printed twice; an author who relies on the block SHOULD make sure that the style template prints it.

### 3.7 Metadata Extensions

Additional metadata fields in frontmatter are permitted. Implementations MUST ignore unknown metadata fields rather than failing. This allows forward compatibility and custom extensions.

### 3.8 Amendments Metadata

When the `amends` key is present, the document is an amendment to an existing document.

The `amends` object has the following fields:

| Field | Status | Description |
|---|---|---|
| `title` | REQUIRED | Title of the agreement being amended |
| `file` | OPTIONAL | Relative path to the file of the agreement or, if it was amended before, of its latest earlier amendment (for one that is not a LegalDown file, see below) |

**Rules:**

- The `amends.title` field MUST be a non-empty string
- Amendments form a chain: the second amendment names the first in `amends.file`, and the first names the original agreement. `amends.title` is the title of the original agreement in each of them. Each document of the chain contributes its definitions (§7.5)
- Where the latest earlier amendment is not a LegalDown file, for example because only the signed PDF exists, `amends.file` MAY name the latest earlier document that is one. Tools then know the terms of that document, but not what the documents after it changed. For a term that one of those introduced or changed, the amendment MUST declare it again, as in `"Fees" {{def: fees}} has the meaning given in the First Amendment.`, or write it as ordinary text. For a changed term, the Warning `amend-def-override` (§16.8) is then expected
- The amendment SHOULD name every earlier amendment in its text, as in "the Agreement, as amended by the First Amendment dated 1 June 2026". The chain in the frontmatter does not replace this
- The file MAY be a LegalDown file (`.lgd`, `.legaldown`, `.legal.md`) or a non-LegalDown file (`.pdf`, `.docx`, etc.)
- The amendment document itself follows the same structure rules as any other LegalDown document — all existing features (headings, section identifiers, cross-references, definitions, field specs, etc.) work unchanged
- An amendment MAY declare its own definitions using `{{def:}}` for new terms introduced by the amendment
- **Referencing the original's provisions:** `{{ref:}}` resolves only within the amendment itself (§6); references to the original's sections are written as literal text (e.g., "Section 5.1 of the Agreement"), citing the original's **executed rendering**. Because rendered numbers depend on the style template and its numbering scheme (§13.1, §13.2), parties SHOULD keep the style template used for the executed original, so that such citations remain accurate. Qualified cross-document references are a Roadmap candidate (§19)

**Example:**

```yaml
---
title: First Amendment to Master Service Agreement
amends:
  title: Master Service Agreement
  file: ../original/msa.lgd
effective_date: 2026-06-01
sides:
  - name: providers
    label: Providers
    parties:
      - name: acme-corporation
        label: Acme
        type: legal_entity
        legal_name: Acme Corporation
        identification_number: DE-12345678
        address: 123 Main Street, Dover, DE 19901
        representatives:
          - name: John Smith
            title: Chief Executive Officer
  - name: clients
    label: Clients
    parties:
      - name: beta-industries
        label: Beta
        type: legal_entity
        legal_name: Beta Industries Inc.
        identification_number: TX-87654321
        address: 456 Oak Avenue, Austin, TX 78701
        representatives:
          - name: Jane Doe
            title: General Counsel
language: en
---
```

### 3.9 Attachments Metadata

The `attachments` key declares files that form an integral part of the document.

Each attachment object has the following fields:

| Field | Status | Description |
|---|---|---|
| `id` | REQUIRED | Identifier following standard identifier rules |
| `title` | REQUIRED | Full attachment title as it should appear in rendered output |
| `file` | REQUIRED | Relative path to the attachment file |
| `when` | OPTIONAL | In a template, the condition under which the attachment is present (§15.3) |

**Rules:**

- `attachments` is an OPTIONAL array in frontmatter
- Attachment ids MUST be unique within the document, except between alternatives in a template (§15.4)
- Attachment ids share the anchor namespace with section identifiers (§5.6) — collisions are not allowed, except between alternatives in a template (§15.4)
- In a template, `when` makes the attachment conditional (§15.3)
- The `title` is author-written and rendered verbatim — the renderer does not generate labels such as "Schedule" or "Annex" (to remain language-agnostic)
- The `file` path MAY point to a LegalDown file (`.lgd`, `.legaldown`, `.legal.md`) or a non-LegalDown file (`.pdf`, `.docx`, etc.)

**Two modes based on file type:**

| File type | Rendered inline | Content validated | Keeps order position |
|---|---|---|---|
| `.lgd` / `.legaldown` / `.legal.md` | Yes | Yes | Yes |
| Any other (`.pdf`, `.docx`, etc.) | Its content or a slip sheet (§13.8) | No | Yes |

**Example:**

```yaml
---
title: Master Service Agreement
attachments:
  - id: schedule-a
    title: "Schedule A: Service Description"
    file: attachments/service-description.lgd
  - id: schedule-b
    title: "Schedule B: Pricing"
    file: attachments/pricing.lgd
  - id: schedule-c
    title: "Schedule C: Technical Specifications"
    file: attachments/tech-specs.pdf
---
```

### 3.10 Placeholders in Frontmatter

Frontmatter value fields MAY use the `{{placeholder:}}` directive (§10.7) to mark unfilled values. The document is then a draft (§15.1).

```yaml
sides:
  - name: clients              # identifier — stays concrete
    parties:
      - name: client           # identifier — stays concrete
        type: legal_entity     # structural — stays concrete
        legal_name: "{{placeholder: client-legal-name}}"
        identification_number: "{{placeholder: client-id}}"
        address: "{{placeholder: client-address}}"
effective_date: "{{placeholder: effective-date, type=date}}"
```

**Rules:**

- A placeholder in frontmatter MUST stand in a value in single or double quotation marks, because YAML gives `{` and `: ` a meaning of their own. Without them, the frontmatter usually cannot be read, and `frontmatter-invalid-yaml` is the only Error (§3.1). Where it can still be read, as in a block text (`|`), the Error is `placeholder-in-structural-field` (§16.5)
- Placeholders MAY appear in **value** fields (for example `title`, `legal_name`, `address`, `identification_number`, `effective_date`, `governing_law`). A representative's `name` and `title` (§3.5) are display values, not identifiers, and MAY hold placeholders
- Placeholders MUST NOT appear in **identifier** or **structural** fields — any side or party `name` (these must satisfy the identifier format; a party `name` is additionally referenced by `{{party:}}`), party `type`, `document_type`, `legaldown`, the `sides`/`parties` array structure, or anywhere inside `questions` (§15.2) — nor in fields with a format of their own that a filled-in value could break: file paths (`attachments[].file`, `amends.file`, `supersedes.file`, `translations` values), attachment `id` and `when`, language codes (`language`, `authoritative`, `translations` keys), and `field_types`
- Type-specific placeholders follow §10.7 (for example `"{{placeholder: effective-date, type=date}}"`)
- In a date field (`effective_date`, `adoption_date`, a party's `date_of_birth`), a placeholder MUST be the field's entire value and MUST have effective type `date` — written inline, or declared as a `date` question (§15.2) — so that whatever fills it is a valid date
- A required field whose value is a placeholder satisfies that field's presence requirement
- A placeholder id used in both frontmatter and body refers to the same logical blank (§10.7)
- Renderers render frontmatter placeholders as a visible blank, consistent with §13.5 (for example `[_____]`, or `[TBD: id]` when no visual blank is available)

---

## 4. Document Structure

### 4.1 Heading Hierarchy

LegalDown uses Markdown heading syntax to define legal document hierarchy:

```
# Top-level Provision               (Level 1 — Articles / Sections)
## Second-level Provision            (Level 2 — Subsections)
### Third-level Provision            (Level 3)
#### Fourth-level Provision          (Level 4)
##### Fifth-level Provision          (Level 5)
```

**Rules:**

- Level 1 (`#`) represents top-level provisions (articles, sections). In an attachment file, the attachment's `title` takes the place of the level 1 heading, and headings start at `##` (§12.4)
- Only a heading that stands directly in the document opens a section, and "heading" in this specification means such a heading. One inside a list item or a block quote (§8.4) is formatted text: it neither begins nor ends a section, has no number and no identifier, and takes no marker, and no rule for headings applies to it. In a list item, as in `1. # Fees`, it is usually a mistake and draws `list-suspicious` (§8.2)
- The first heading MUST be level 1. In an attachment file, the title takes that place, and in a combined document the rule applies after inclusion (§12.2)
- Heading levels MUST NOT skip levels — jumping from `#` to `###` without an intervening `##` is invalid
- The maximum heading depth is 5 (`#####`); level 6 headings (`######`) are invalid
- Setext headings (text underlined with `===` or `---`) are valid CommonMark and are treated as level 1 and level 2 headings respectively — they participate in hierarchy, numbering, and identifier generation exactly like ATX headings; ATX (`#`) style is RECOMMENDED
- Heading text MUST NOT contain hardcoded section numbers — numbering is generated at render time
- Headings SHOULD be concise and descriptive

### 4.2 Heading Text

Heading text MUST be plain text. Backslash escapes, character references such as `&amp;`, and comments (§8.6) are allowed. Heading text MUST NOT contain:

- Hardcoded numbering ("1.", "1.1", "Article I"), which draws the Warning `heading-hardcoded-number` (§16.2)
- Directives of any kind (`{{ref:}}`, `{{placeholder:}}`, etc.), or Markdown formatting: emphasis, code spans, links, images, or raw HTML. Each such heading is an Error (`heading-not-plain`, §16.2), which for raw HTML replaces the Warning `raw-html`

A line break in a Setext heading (§4.1) is rendered as a space.

Section identifiers (anchors) in `{#id}` syntax are permitted after heading text (see Section 5); in a template, the same marker MAY carry a condition, `{#id when=...}` (§15.3). The marker is not part of the heading text.

### 4.3 Body Text

Between headings, the document body consists of standard Markdown paragraphs, lists, tables, and block elements. LegalDown-specific directives (`{{ref:}}`, `{{term:}}`, `{{def:}}` etc.) may appear within body text.

### 4.4 Preamble Content

Body content MAY appear before the first heading. Such content is the document's **preamble** — typically an introductory paragraph identifying the parties and the act (see the §18 examples).

- The preamble is valid and unnumbered — section numbering (§13.1) begins at the first heading
- All body-level directives are valid in the preamble, including `{{def:}}` declarations and field specs
- The preamble is not a section, so its paragraphs and list items cannot carry anchors (§5.7) and cannot be targeted by `{{ref:}}`; in a template they MAY carry a condition (§15.3)
- Renderers place the preamble after the title block and before the first numbered provision

---

## 5. Identifiers and Anchors

### 5.1 Purpose

Section identifiers (anchors) provide stable targets for cross-references that remain valid regardless of section numbering changes. Anchors MAY also be attached to list items and top-level paragraphs (§5.7), extending the same stability to clause-level references ("Section 4.2(b)") below heading level.

### 5.2 Explicit Identifiers

Any heading MAY include an explicit identifier:

```markdown
# Payment Terms {#payment-terms}
## Late Payment Fees {#payment-late-fees}
### Monthly Calculation {#payment-late-fees-monthly}
```

**Rules for identifiers:**

- Specified using `{#identifier}` syntax placed at the end of the heading text, usually after a space
- In a template, the marker MAY also carry a condition — `{#identifier when=...}`, or `{when=...}` alone — per the marker grammar of §15.3
- MUST be unique within the document, except between alternatives in a template (§15.4)
- MUST contain only lowercase ASCII letters (`a-z`), ASCII digits (`0-9`), and hyphens (`-`)
- MUST start with a lowercase ASCII letter

A marker with a badly formed identifier, such as `{#Late Fees}`, is still a marker. This holds for text from an unescaped `{#` to the next `}` wherever a marker with a valid identifier would be recognized (§11.4, §15.3), unless the text holds `when=` or a second `#`, for which §15.3 applies. The marker draws `anchor-format` (§16.2) and is not printed. It gives no identifier, so a heading receives an automatic one (§5.3), made without the marker.

### 5.3 Automatic Identifier Generation

If no explicit identifier is provided, implementations MUST auto-generate one using the following algorithm. The algorithm is **fully deterministic**: two conformant implementations MUST produce the identical identifier for the same input text. It is used for section identifiers and, via §7.2, for auto-derived definition identifiers.

1. Take the heading text as written in the source: the content of the heading as CommonMark delimits it, without the `#` characters or underline that make it a heading. Leave out comments (§8.6) and the marker (`{#id}`, `{when=...}`, §15.3), and count a line break in a Setext heading as a space
2. Apply Unicode NFKD normalization, then remove all combining marks (Unicode general category `Mn`). This reduces accented Latin letters to their ASCII base letter (e.g., `é` → `e`, `ř` → `r`, `ü` → `u`)
3. Replace each occurrence of a character in the **transliteration table** below with its ASCII replacement (running after normalization, so that decomposed forms such as `ǿ` → `ø` are caught by the table)
4. Remove every remaining non-ASCII character. No other transliteration or romanization is applied — text in scripts without an ASCII decomposition (Cyrillic, Greek, CJK, etc.) is removed, not romanized (see the warning rule below)
5. Convert to lowercase
6. Replace spaces, tabs, and underscores with hyphens
7. Remove all characters that are not ASCII letters (`a-z`), ASCII digits (`0-9`), or hyphens
8. Collapse each run of consecutive hyphens into a single hyphen
9. Remove leading and trailing hyphens
10. Truncate to a maximum of 64 characters
11. Remove any trailing hyphen left by truncation
12. If the result is empty, use `section` as the identifier
13. If the result does not start with a lowercase ASCII letter (e.g., starts with a digit), prefix with `section-`; like the §5.5 collision suffixes, the prefix is exempt from the step 10 maximum — implementations MUST NOT re-truncate after prefixing

**Transliteration table.** This table is exhaustive: implementations MUST apply exactly these mappings and MUST NOT apply additional ones. It covers the Latin-script letters that NFKD normalization cannot reduce to an ASCII base.

| Character | Replacement |
|---|---|
| `ß`, `ẞ` | `ss` |
| `æ`, `Æ` | `ae` |
| `œ`, `Œ` | `oe` |
| `ø`, `Ø` | `o` |
| `đ`, `Đ` | `d` |
| `ð`, `Ð` | `d` |
| `þ`, `Þ` | `th` |
| `ł`, `Ł` | `l` |
| `ħ`, `Ħ` | `h` |
| `ı` | `i` |

**Warning rule:** If step 4 removes at least one **letter or digit** (Unicode general categories `L*` or `N*`), validators MUST emit a Warning recommending an explicit identifier — the auto-generated identifier has lost information and may be empty or collide (§5.5). Removed punctuation and symbols (em dashes, typographic apostrophes and quotation marks, etc.) do not trigger the warning, and accented Latin text transliterates deterministically without triggering it — so ordinary professionally typeset Latin-script headings stay silent.

**Examples:**

- "Confidential Information & Trade Secrets" → `confidential-information-trade-secrets`
- "Définitions Générales" → `definitions-generales`
- "Smluvní pokuta" → `smluvni-pokuta`
- "Haftungsausschluß" → `haftungsausschluss`
- "Определения" → all characters removed → `section` (with a Warning recommending an explicit identifier)

### 5.4 Identifier Scope

Section identifiers are document-global. Each section MUST have a unique identifier within the document, whether the identifier is provided explicitly or auto-generated; the only exception is alternatives in a template (§15.4). Section identifiers share the anchor namespace with attachment ids (§3.9, §5.6).

Implementations MUST resolve cross-references by matching the referenced identifier directly. Implementations MUST NOT construct, require, or interpret hierarchical dot-separated paths based on heading nesting.

### 5.5 Duplicate Identifier Handling

An auto-generated identifier (§5.3) may already be **taken**: by an explicit anchor anywhere in the document — a section identifier, an item or paragraph anchor, or an attachment id — or by an earlier heading. Implementations MUST then:

1. Emit a validation Warning recommending that the author add an explicit identifier (`anchor-autogen-collision`, §16.2)
2. Append the lowest numeric suffix, starting with `-2`, that makes an identifier not yet taken

Headings without an explicit identifier are handled in document order: the body with its include fragments spliced in, then the attachment files in declared order. Suffixes are appended after the §5.3 algorithm completes and are exempt from the 64-character maximum. For example, the headings `Fees`, `Fees`, and `Fees 2` receive `fees`, `fees-2`, and `fees-2-2`.

In a template, an identifier does not count as taken when everything that carries it is mutually exclusive with the heading (§15.4).

### 5.6 Identifier Namespaces

All LegalDown identifiers share one format (§5.2) but live in separate **namespaces**. Uniqueness is enforced within a namespace; the same identifier text MAY appear in different namespaces without conflict, and each directive resolves only against its own namespace.

| Namespace | Members | Uniqueness | Resolved by |
|---|---|---|---|
| Anchor | Section identifiers (§5.2), item and paragraph anchors (§5.7), and attachment ids (§3.9) | Shared — unique across all | `{{ref:}}` (sections, items, paragraphs), `{{attach:}}` (attachment ids only) |
| Definition | `{{def:}}` identifiers (§7.2) | Unique among definitions | `{{term:}}` |
| Placeholder | `{{placeholder:}}` ids (§10.7) and `questions` ids (§15.2) | Repeated placeholder ids denote the same logical blank; `questions` keys are unique | `{{placeholder:}}`, conditions (§15.3), `{{choose:}}` (§15.5) |
| Side | Side `name` values (§3.3) | Unique among sides | `{{side:}}` |
| Party | Party `name` values (§3.4) | Unique among all parties | `{{party:}}` |
| Field type | `field_types` keys (§3.2) | Unique keys | `{{field:}}` `type` parameter |

**Rules:**

- Section identifiers, item and paragraph anchors (§5.7), and attachment ids share the anchor namespace because all are link targets in rendered output; collisions are Errors (§16.2, §16.10). In a template, uniqueness in the anchor and definition namespaces applies only between declarations that can appear together (§15.4). Within the shared namespace, the directives remain type-specific: `{{ref:}}` MUST resolve only against section identifiers and item/paragraph anchors, and `{{attach:}}` only against attachment ids. A `{{ref:}}` whose target is an attachment id is an Error (`ref-targets-attachment`, §16.3) and renders as `[BROKEN REF: id]`
- Definition identifiers are unique **among definitions only**. A definition identifier MAY equal a section identifier — this is common and benign (a "Services" section and a defined term "Services" both auto-generate `services`) and is not a collision
- Placeholder ids form their own namespace; a placeholder id MAY coincide with any other identifier without relation. Repeated use of the same placeholder id denotes the same logical blank (§10.7)
- Side names, party names, and field type names are frontmatter namespaces with their own uniqueness rules (§3.3, §3.4, §3.2); they are unrelated to body identifiers
- Renderers MUST keep generated link targets unambiguous in output formats with a single anchor space (e.g., HTML) — for example by prefixing definition anchors (`def-services`) so they cannot collide with section anchors (`services`). The disambiguation scheme is implementation-defined; the source format is unaffected

### 5.7 Item and Paragraph Anchors

An explicit identifier MAY also be attached below heading level (in a template, the same positions MAY carry a condition, §15.3). Only comments may follow it (§11.4):

- To a **list item** — placed at the very end of the item's first paragraph, before any nested blocks. Permitted at any list nesting depth, but not in lists inside block quotes or tables, and not before the first heading
- To a **top-level paragraph** — a paragraph directly inside a section (not inside a list, block quote, or table, and not before the first heading), placed at the very end of the paragraph

In an attachment file, the attachment's title is the first heading (§12.4), so both are permitted from the start of the file.

```markdown
# Suspension {#suspension}

Provider may suspend the Services if:

- payment is overdue by more than thirty (30) days {#suspension-overdue}
- Client breaches confidentiality {#suspension-breach}
  - and the breach is material {#suspension-breach-material}
```

**Rules:**

- Item and paragraph anchors follow the identifier format and uniqueness rules of §5.2 and join the anchor namespace (§5.6); `{{ref:}}` resolves them like any other anchor
- They are **never auto-generated** — automatic generation (§5.3) applies to headings only; anchors below heading level are always explicit and opt-in
- The anchor marker is source-only and MUST NOT appear in rendered output
- The rendered designation of an anchored item or paragraph is produced by the renderer under the active style template (§6.3, §13.2, §13.3) — the source never contains item letters or paragraph numbers
- A `{#id}`-like marker (text from an unescaped `{#` to the next `}` in the same block) — or a marker holding a condition, `{when=...}` (§15.3) — in any other position (mid-paragraph, after another marker, in a table cell, on a block quote, before the first heading — except a marker holding only `when=` on a preamble paragraph or list item in a template, §15.3) is not an anchor and is treated as literal text; validators MUST emit a Warning, since it usually indicates a misplaced anchor. One that holds `when=` is an Error instead (§15.3). Neither applies inside code spans, code blocks, HTML comments, or the other contexts of §11.4, where anchor markers are not recognized at all

---

## 6. Cross-References

### 6.1 Purpose

Cross-references create links between sections within a document. Because section numbers are generated at render time, cross-references use section identifiers rather than hardcoded numbers. The renderer resolves identifiers to actual section numbers in output.

### 6.2 Reference Syntax

```markdown
{{ref: identifier}}
```

**Examples:**

```markdown
As described in Section {{ref: definitions}}, terms have specific meanings.

Subject to Clause {{ref: liability-cap}}, Provider shall indemnify Client.

The payment schedule in Article {{ref: payment-schedule}} applies from the Effective Date.
```

**Rules:**

- The identifier MUST be a section identifier or an item/paragraph anchor (§5.7). `{{ref:}}` resolves against those members of the anchor namespace (§5.6); attachments are referenced with `{{attach:}}` (§6.4).

> **Note:** The word before a reference ("Section", "Article", "Clause") is ordinary body text chosen by the author, while the number comes from the render-time numbering scheme (§13.1). Changing the scheme can make the author's word read unconventionally — e.g., "Section I.A" under the legal outline scheme, where "Article I.A" is customary. Authors SHOULD choose wording compatible with the schemes the document will render under; a style-template-supplied reference label is a Roadmap candidate (§19).

### 6.3 Reference Rendering

Renderers MUST replace the reference with the designation of its target, such as "3.2" for a section, and link it to the target in formats that support links. For an **item or paragraph anchor** (§5.7), the designation continues with the item's path or the paragraph's number: "3.1(a)", "3.1(b)(ii)", "5.2". §13.3 defines all designations, including those between the main body and attachments, and what is rendered when a target is missing or has no number.

### 6.4 Attachment References

**Syntax:**

```markdown
{{attach: attachment-id}}
{{attach: attachment-id, label=text}}
```

**Examples:**

```markdown
Services are described in {{attach: schedule-a}}.

Pricing is set out in {{attach: schedule-b, label=Schedule B}}.

Technical requirements per {{attach: schedule-c}} shall apply.
```

**Rendering rules:**

- Resolves to the attachment `title` from frontmatter; the optional `label` parameter (plain text, §11.3 value rules) overrides the displayed text — useful mid-sentence, where the full title reads awkwardly
- Creates a hyperlink to the attachment in formats that support linking
- For LegalDown attachments — links to the rendered attachment section
- For non-LegalDown attachments — links to the place of the attachment in the output (§13.8), or to the file
- If the id is not found, insert `[UNKNOWN ATTACHMENT: id]` in output and emit a validation error

---

## 7. Definitions

### 7.1 Purpose

Defined terms are a fundamental feature of legal contracts. LegalDown provides structured syntax for declaring definitions and referencing them consistently throughout a document.

### 7.2 Definition Declaration

A definition is declared by placing the `{{def:}}` directive **immediately after the quoted term** being defined. The defined term is the text inside the quotation marks of the quoted span that the directive follows. The same syntax is used everywhere — whether the term is introduced in a dedicated Definitions section or inline at its first use.

```markdown
# Definitions {#definitions}

"Confidential Information" {{def: confidential-info}} means any non-public information disclosed by
one party to the other, including technical data, business plans, customer information, and any
other information designated as confidential.

"Services" {{def: services}} means the software development services described in Section
{{ref: scope-of-work}}.
```

The directive marks the preceding quoted span as a defined term, registers its identifier, and produces no visible output of its own; the spaces or tabs before it are not printed either. It MAY also appear inline at the point a term is first used:

```markdown
The Provider shall perform the marketing services described in this Article
(the "Services" {{def: services}}).
```

**Term extraction:**

- The defined term is the text inside the quotation marks of the quoted span that immediately precedes the directive, as it would be printed, with leading and trailing whitespace removed. Several languages set a space inside the marks — French typography writes `« Services »`, commonly with a narrow no-break space — so the spacing is typographic, not part of the term. Implementations MUST strip it: the term of `« Services »` is `Services`, identical to that of `"Services"`. In this section, **whitespace** means any character with the Unicode `White_Space` property, which includes U+0020, tab, U+00A0 (no-break space), and U+202F (narrow no-break space); stripping only ASCII space and tab is not conformant
- The directive MUST be on the same line as the quoted span; only optional spaces or tabs (no line break) may appear between the closing quotation mark and the directive. If any other character intervenes, the directive is not attached to that span. Emphasis markers directly after the closing mark, as in `**"Services"** {{def: services}}`, are the one exception
- A `{{def:}}` without a quoted span before it is an Error (`def-no-quoted-span`, §16.4) and declares nothing
- Defined terms MUST NOT carry emphasis markers in source, inside or around the quotation marks; they are not part of the term and draw the Warning `def-emphasis` (§16.4). How a defined term is displayed (bold, underline, small caps) is determined at render time by the style template (§13.7)
- The quotation marks are not part of the defined term. Where the term is defined, renderers print the quoted span as it is written, with its marks and the spacing inside them, so that `(the "Services" {{def: services}})` reads *(the "Services")*. A style template MAY leave the marks, and the spacing inside them, out there and show the definition by styling alone (§13.7). A `{{term:}}` displays the term without marks

**Accepted quotation marks:**

A quoted span is delimited by one of the pairs below. The set is fixed: it does not depend on the document's `language` or on configuration.

| Closing mark | Opening mark | Pairs | Code points (opening / closing) |
|---|---|---|---|
| `"` | `"` | `"…"` | U+0022 / U+0022 |
| `”` | `“`, `„`, or `”` | `“…”`, `„…”`, `”…”` | U+201C, U+201E, or U+201D / U+201D |
| `“` | `„` | `„…“` | U+201E / U+201C |
| `»` | `«` | `«…»` | U+00AB / U+00BB |
| `«` | `»` | `»…«` | U+00BB / U+00AB |
| `’` | `‘` | `‘…’` | U+2018 / U+2019 |
| `‘` | `‚` | `‚…‘` | U+201A / U+2018 |
| `›` | `‹` | `‹…›` | U+2039 / U+203A |

- The closing mark is the mark that the directive follows. The opening mark is the nearest one before it, on the same line and in the same table cell, that the table allows for this closing mark. In `„Fees” or ”Costs” {{def:}}`, the term is `Costs`
- A mark counts only in text that phase 4 of §11.4 leaves as ordinary text: not in a directive, code span, comment, HTML tag, autolink, or link destination or title, and not when written with a backslash (`\"`) or as a character reference (`&quot;`)
- The directive has no quoted span (`def-no-quoted-span`, §16.4) if there is no opening mark, if only whitespace stands between the marks, if the opening mark is `"` or `”` and directly follows, within its block or table cell, any character other than whitespace, `(`, `[`, `/`, `-`, `–`, `—`, `'`, `’`, `*`, or `_`, or if the text between them holds an odd number of the double marks `"`, `“`, `”`, `„`, `«`, `»`. The last two show that marks were nested or mixed, so that the term would be wrong: `"Company "Alpha" Ltd." {{def: company}}` would define `Ltd.`, and in `the "Fees" and the „Services" {{def: services}}`, the nearest `"` belongs to `"Fees"`. For quotation marks inside a term, use another pair, as in `« Contrat “Alpha” »`; write a single `"`, such as an inch mark, as `\"`. The diagnostic SHOULD name nested or mixed marks as a likely cause
- Double-quote forms are RECOMMENDED. Single-quote forms are accepted, but because the right single quotation mark (U+2019) also serves as an apostrophe, the wrong mark may be taken, as in `‘Fees’ and clients’ {{def:}}`; validators MUST emit a Warning (`def-single-quote-ambiguous`, §16.4) for a term in single marks that holds `‘` or `’`.

**Identifiers:**

- Definition identifiers follow the same format rules as section identifiers (§5.2) and MUST be unique among definitions within the document, except between alternatives in a template (§15.4). Definitions form their own namespace (§5.6): a definition identifier MAY equal a section identifier without conflict
- The identifier MAY be omitted; when omitted, implementations MUST auto-generate it from the defined term, as it would be printed, using the algorithm in §5.3 (e.g., `"Services" {{def:}}` → `services`)
- Explicit identifiers are RECOMMENDED for stability, and are REQUIRED to disambiguate when two different terms would auto-generate the same identifier

**Placement:**

- A `{{def:}}` MAY appear anywhere in the document body — in a dedicated Definitions section, or inline at the point a term is first used
- There is no required, single, or first-positioned Definitions section
- Authors MAY collect stipulative definitions under a conventional "Definitions" heading; this is RECOMMENDED for readability but not required
- Definitions MAY also be introduced inside attachment files (§12.4) and included fragments (§12.2); such definitions register document-wide terms

**Scope (for tooling):** A definition records its identifier, term text, and location. LegalDown does not store a separate "definition text." For purposes such as circular-reference detection and optional glossary previews, a definition's scope is the paragraph containing the `{{def:}}` directive. A `{{term:}}` link targets the definition's location (the `{{def:}}` anchor); a generated glossary entry points to the section or clause containing it.

### 7.3 Definition Reference

Defined terms are referenced using the `{{term:}}` directive:

```markdown
{{term: definition-id}}
{{term: definition-id, label=Custom Display Text}}
```

The optional `label` parameter specifies text to display in place of the defined term. This is useful when the defined term must appear in a grammatically inflected form (e.g., declension, conjugation, or other morphological variation required by the document's language). LegalDown does not encode morphological variants in the schema; supplying the correct inflected `label` is left to authoring tools, which MAY generate it automatically.

**Examples:**

```markdown
Each party shall protect the {{term: confidential-info}} from unauthorized disclosure.

Provider shall deliver the {{term: services}} in accordance with the agreed specifications.

Client may suspend any single {{term: services, label=Service}} on ten days' notice.
```

In the last example, the defined term is "Services", and the label prints its singular. A label SHOULD be a grammatical form of the defined term. Other words, such as `label=Hosted Services`, look like a different term that the document does not define.

**Rules:**

- The `label` parameter is OPTIONAL
- When `label` is present, renderers MUST display the label text instead of the defined term
- The `label` value is plain text and follows §11.3 (e.g., `label=Service`)

**Rendering:**

Renderers MUST:

1. Locate the definition by identifier
2. If a `label` parameter is provided, use the label text as the display text
3. Otherwise, use the defined term text — the text inside the quotation marks at the definition site, without the delimiting marks and without the whitespace they may enclose (§7.2)
4. Replace `{{term: id}}` (or `{{term: id, label=...}}`) with the display text
5. Create a hyperlink to the definition's location (the `{{def:}}` anchor) in formats that support hyperlinking
6. If the definition is not found, insert `[UNDEFINED: id]` and emit a validation error, except where §7.5 (amendments) or §17.5 (files not read) provides otherwise

### 7.4 Optional Automatic Term Recognition

Implementations MAY support automatic recognition of defined terms without explicit `{{term:}}` directives, linking any occurrence of a defined term's text to its definition automatically. When this is enabled:

- Implementations SHOULD make this behavior configurable
- The feature SHOULD be disabled by default to avoid false positives
- Explicit `{{term:}}` is RECOMMENDED for precision

### 7.5 Definition Resolution in Amendments

An amendment uses the terms of the agreement it amends without declaring them again. Its **earlier documents** are the file named in its `amends.file`, the file which that document names in its own `amends.file`, and so on. Together with the amendment they form the **chain**. A document that `amends.file` passes over (§3.8) is not part of it.

- The definitions of every earlier LegalDown document (`.lgd`, `.legaldown`, `.legal.md`) are **imported**, including those in its include fragments and LegalDown attachment files. Where several documents declare the same identifier, the latest document applies, and the amendment itself comes first. Within one earlier document, the first declaration applies
- Only definitions are imported. An earlier document is not validated again, its other identifiers do not join those of the amendment, and it is not rendered. A `{{term:}}` that resolves to an imported definition displays its term or the `label` as usual (§7.3), without a hyperlink. To introduce it in quotation marks, write them around the directive: `(the "{{term: agreement}}")`. They are ordinary text, which a style template does not remove
- A `{{def:}}` with the identifier of an imported definition replaces it. Validators MUST emit a Warning (`amend-def-override`, §16.8), so that this does not happen by accident
- A chain that returns to a document already in it is an Error (`amends-cycle`, §16.8)
- In a template, an imported definition counts as present under every combination of answers (§15.4)

**Files that were not read.** Where an earlier LegalDown document, or one of its include fragments or LegalDown attachment files, was not read, §17.5 applies to every `{{term:}}` whose identifier is not found, and the following paragraph does not.

**Terms that cannot be looked up.** The chain can end at a document whose definitions no tool can read: one in another format, such as PDF, or one that `amends` names only by `title`. A `{{term:}}` whose identifier is not found then depends on its `label`:

- With a `label`, the text to display is known. The renderer displays the label, and validators report `amend-term-unresolvable` (Info, §16.8) instead of `term-undefined`
- Without a `label`, there is nothing to display, so §7.3 applies: an Error (`term-undefined`) and `[UNDEFINED: id]`. Add a `label`, or write the term as ordinary text

Importing a definition lets tools check and display the term. Whether the term has the same meaning in the amendment is a legal question, which the amendment SHOULD answer in its text, as in "Terms not defined in this Amendment have the meaning given in the Agreement, as amended".

---

## 8. Text Formatting

### 8.1 Inline Formatting

All standard CommonMark inline formatting is supported:

- `**bold**` or `__bold__` — Bold text (used for emphasis)
- `*italic*` or `_italic_` — Italic text (used for emphasis)
- `` `code` `` — Monospace/code (used for technical specifications)

> **Note:** Defined terms are not marked with emphasis in source. A defined term is written in quotation marks followed by `{{def:}}` (see §7.2); its visual styling is applied by the renderer.

### 8.2 Lists

Unordered and ordered lists follow standard Markdown syntax.

**Unordered list:**
```markdown
Provider shall:

- perform the Services diligently
- maintain adequate professional insurance
- comply with all applicable laws and regulations
```

**Ordered list:**
```markdown
Termination shall proceed as follows:

1. The terminating party provides written notice
2. A cure period of thirty (30) days commences
3. If uncured, termination takes effect at period end
```

**Rules:**

- Lists SHOULD have a blank line before and after
- A nested list is indented to the start of the text of the item around it: two spaces under `- `, three under `1. `, four under `10. `
- Renderers SHOULD convert unordered lists to legal enumeration — (a), (b), (c); (i), (ii), (iii) — and MAY apply the same enumeration to ordered lists, per §13.2; ordered-list numbers in source are never authoritative (items are renumbered at render time). Lists inside block quotes are an exception to both: they are reproduced as written (§8.4)

**Accidental lists.** CommonMark reads a line that begins with a number and `.` or `)`, or with `-`, `+`, or `*`, followed by a space, as a list item. A paragraph that begins with a date written as `31. prosince 2026` is therefore a list, and because its number is replaced at render time, the date changes. Write such a date as a directive (`{{date: 2026-12-31}}`, §10.2), or escape the character that makes the line a list item: `31\. prosince 2026`, `\- 5 %`. Validators MUST emit a Warning (`list-suspicious`, §16.2) for a list outside block quotes in each of these cases:

- The list is not inside a list item and directly follows a line of paragraph text, with no blank line between them
- A line of text directly follows the text of an item and is indented less than that text, so that it becomes part of the item although it looks like a new paragraph
- A list that is not inside a list item has only one item, as in `- 5 % on signature`, which would lose its minus sign
- The numbers written in an ordered list are neither 1, 2, 3, … nor all 1 (leading zeros are ignored)
- The content of an item begins with another list, as in `31. 12. 2026`
- An item contains a heading (§4.1), as in `1. # Fees`, or as in a line of text in an item followed by an indented line of `---`

### 8.3 Nested Lists

```markdown
The following restrictions apply:

- Restriction A
  - Sub-restriction 1
  - Sub-restriction 2
- Restriction B
  - Sub-restriction 3
    - Further detail
```

Renderers SHOULD apply appropriate legal enumeration at each nesting level based on the active style template.

### 8.4 Block Quotes

Block quotes are used for recitals, WHEREAS clauses, preambles, and quoted text. In a template or draft, a block quote whose first line is `[!DRAFTING]` is a drafting note (§15.6).

```markdown
> WHEREAS, Provider possesses expertise in software development services; and
>
> WHEREAS, Client desires to engage Provider for certain technology services;
>
> NOW, THEREFORE, in consideration of the mutual covenants herein, the parties agree as follows:
```

**Quoted text is reproduced as written.** A block quote often holds words whose exact form matters, such as a clause of another agreement or a statute. Inside a block quote, at any depth, renderers MUST NOT apply the numbering and enumeration of §13:

- Each item of an ordered list keeps the number and the delimiter (`.` or `)`) written for it in source, even where CommonMark would number it differently
- Items of an unordered list are rendered with a bullet, not with legal enumeration
- A heading is formatted text, not a section (§4.1)

Directives inside a block quote are recognized and rendered as elsewhere (§11.4).

```markdown
Section 9 of the Original Agreement reads:

> 2. The Client may terminate this Agreement on thirty days' notice.
> 3. Notice is given in writing.
```

### 8.5 Horizontal Rules

Horizontal rules (`---`, with a blank line before them, since directly under text they turn it into a heading) MAY be used to visually separate major document divisions such as between the main agreement and schedules.

### 8.6 Comments

HTML-style comments are valid in LegalDown and MUST be stripped from all rendered output. They are notes to whoever edits the source; guidance meant for the user of a template is written as a drafting note (§15.6), which is rendered in template views:

```markdown
<!-- Internal note: this clause was revised on 2026-01-15 per partner review -->

# Limitation of Liability {#liability-limitations}
```

Close every comment, and write no text after a comment on a line that begins with it. CommonMark treats a line that begins with `<!--` (after at most three spaces) as the start of an HTML block, which runs to the end of the line holding the next `-->`, or, when there is none, to the end of the document or of the enclosing list item or block quote. Markdown and directives in that block are not read (§8.7), so a mistake in a comment can spoil a clause, or print a private note. Each of the following is a validation Error (`comment-malformed`, §16.2):

- An HTML block that begins with `<!--` holds anything other than comments and whitespace. In `<!-- reviewed --> The fee is due under {{ref: fees}}.`, the reference would not be resolved. This Error replaces the `raw-html` Warning (§8.7) for that block
- An HTML block that begins with `<!--` holds a comment that is not closed within the block. An unclosed `<!-- TODO` would take in everything after it
- A heading, paragraph, or table cell holds an unescaped `<!--`, outside a code span or directive, that no `-->` closes within that heading, paragraph, or cell. In `The cap is five million. <!-- too low?`, the note would be printed

`<!-->` and `<!--->` count as comments that are not closed. Renderers MUST print a comment that is not closed, like other raw HTML, so that no clause is lost.

Write a comment on lines of its own between paragraphs, or after the text it concerns, but never on an unindented line between the items of a list or the rows of a table, which it would divide: `The fee is due in advance. <!-- reviewed -->`. A literal `<!--` is written `\<!--`.

### 8.7 Inherited CommonMark Features

Because LegalDown is based on CommonMark (§1.3), documents may contain constructs to which this specification assigns no legal-drafting semantics. They are handled as follows:

- **Raw HTML** (inline or block), other than comments (§8.6): has no effect. Renderers MUST print it as plain text, exactly as written but without comments, and validators MUST emit a Warning (`raw-html`, §16.2). So nothing is lost where a drafter writes a blank as `<Client name>`, which Markdown reads as a tag; the tag itself is probably a mistake, and a literal `<` is best written `\<`. An HTML block, such as the lines from `<div>` to the next blank line, is printed as one piece of text, and neither Markdown nor directives in it are recognized. Text between two inline tags is ordinary text.
- **Links** (`[text](url)` and autolinks, `<https://example.com>`): the address MUST begin with `https:`, `http:`, `mailto:`, or `tel:`, in any letter case; an autolink MAY also be an e-mail address. The address is read as CommonMark does, after backslash escapes and character references. Renderers MUST render such links as hyperlinks in formats that support linking. For any other address, such as `javascript:…`, `//host/page`, or `terms.html`, they MUST print only the text, and validators MUST emit a Warning (`link-address-invalid`, §16.2); refer to other parts of the document with `{{ref:}}` and `{{attach:}}`. This keeps a document from running code or opening files on the reader's computer. In print-oriented output, style templates MAY additionally print the address of a hyperlink (e.g., in parentheses or a note). A bare URL without angle brackets is plain text, as in CommonMark.
- **Link reference definitions** (`[label]: destination`, possibly spread over several lines): an Error (`link-definition`, §16.2). CommonMark leaves a definition out of the output, so a line such as `[Note]: TBC`, meant as text, would disappear without notice. Write links inline, as `[text](url)`, and escape the bracket where the line is text: `\[Note]: TBC`. A line such as `[Note]: see the annex` is ordinary text, because what follows the colon is not a destination
- **Images** (`![alt](path)`): valid. The path follows the file-reference rules of §2.3; the image is rendered where the output format supports images and replaced by its alt text where it does not, or by `[NOT PROCESSED: image path]` where there is no alt text. A renderer that cannot load the file prints the same and emits the Warning `content-not-rendered` (§16.9). A missing image file is an Error (`image-file-missing`, §16.2), checked at the Full level (§17.4)

---

## 9. Tables

### 9.1 Standard Tables

LegalDown supports GFM tables (§1.3) for pricing schedules, comparison matrices, and structured data:

```markdown
| Service Tier | Monthly Volume | Unit Price |
|---|---|---|
| Standard | 0 – 1,000 units | $0.50 |
| Professional | 1,001 – 5,000 units | $0.40 |
| Enterprise | 5,000+ units | $0.30 |
```

**Rules:**

- Tables MUST include a header row
- A row MUST NOT have more cells than the header row; a violation is an Error (`table-excess-cells`, §16.2). GFM leaves the excess cells out of the output, so their text would disappear without notice. The usual cause is an unescaped `|` in the text of a cell. A row MAY have fewer cells; the missing ones are empty
- Alignment MAY be specified using colons in the separator row
- A `|` inside a cell is written `\|`, also within a directive or a code span; an unescaped `|` always ends the cell (§11.4)
- Renderers SHOULD format tables professionally in PDF and DOCX output

### 9.2 Table Limitations

Standard Markdown tables do not support merged cells or complex formatting. For complex tables, implementations MAY:

- Support extended table syntax as a documented extension
- Support inclusion of tables from external files via `{{include:}}`

---

## 10. Field Specs

### 10.1 Purpose

Field specs are typed inline directives that represent structured values — including dates, monetary amounts, pass-through custom values, and fillable placeholders — within the document text. They enable renderers to format values consistently according to locale and style template settings, and validators to verify that values are well-formed.

The **active locale** used for formatting (date order, decimal and grouping separators, etc.) is a render-time setting — part of the style template or renderer configuration (style templates list the locale among their settings, §13.7) — not a frontmatter field. LegalDown documents do not declare a formatting locale. The underlying value (ISO date, numeric amount) is stored canonically, so only its display varies by locale.

**Language of formatted values.** Month names, unit names, and every other word a renderer adds to a value MUST be in the document's `language`, when it is declared (§3.2). The locale chooses only the region and the format within that language, for example American or British date order in an English document. A renderer that is given a locale in another language MUST NOT use it: it warns the user and formats the value for the document's `language`. A renderer that does not support the document's `language` MUST NOT fall back to another language. It renders values in their canonical form — a date as `2026-06-01`, an amount as `10000 EUR`, a duration as `30 D` — and warns the user. These warnings concern the renderer and its settings, not the document, so they have no rule id.

All field specs MAY include an optional `note` parameter to provide a plain-text explanation of the value for automation or machine-processing purposes. The `note` value MUST NOT affect rendered output. It is plain text and follows §11.3.

The LegalDown source file is itself the canonical machine-readable representation of a document — the raw values of all field specs (and their `note` annotations) are always available by parsing the source. LegalDown defines no export or interchange format.

### 10.2 Date Directive

The `{{date:}}` directive represents a calendar date inline in document text.

**Syntax:**

```markdown
{{date: YYYY-MM-DD}}
{{date: YYYY-MM-DD, note=text}}
```

**Examples:**

```markdown
This Agreement shall terminate on {{date: 2026-06-01}}.

Provider shall deliver the final report no later than {{date: 2027-03-31, note=Final delivery deadline}}.
```

**Rules:**

- The date value MUST be in ISO 8601 format (`YYYY-MM-DD`)
- The date MUST be a valid calendar date (e.g., `2026-02-30` is invalid)
- Renderers MUST format the date according to the active locale or style template settings (e.g., "June 1, 2026", "1 June 2026", "2026-06-01")
- A style template SHOULD NOT by default use an all-numeric format in which readers of the document's language could confuse the day and the month, such as "02/03/2026" in English. Customary unambiguous formats, such as "1. 2. 2026" in Czech or German, are fine

### 10.3 Money Directive

The `{{money:}}` directive represents a monetary amount inline in document text.

**Syntax:**

```markdown
{{money: amount}}
{{money: amount, note=text}}
{{money: amount, currency=CODE}}
{{money: amount, currency=CODE, note=text}}
```

**Examples:**

```markdown
Provider shall pay a penalty of {{money: 10000, currency=USD}} for each day of delay.

The total contract value shall not exceed {{money: 1000000, currency=USD}}.

The monthly fee is {{money: 500, currency=EUR, note=Base monthly service fee}}.
```

**Rules:**

- The amount MUST be a non-negative number, written as digits, optionally followed by `.` and more digits (`10000`, `10000.50`); negative amounts are invalid — express reductions, credits, or deductions in the surrounding prose
- The amount MUST NOT include grouping separators, currency symbols, or whitespace
- Renderers MUST NOT round, truncate, or otherwise alter the numeric value. Display formatting — separators, currency symbol, and padding to the currency's conventional minor units (e.g., "10000" → "$10,000.00") — follows the active locale and style template settings per the formatting rule below
- The optional `currency` parameter specifies the currency using an ISO 4217 three-letter code in capitals (e.g., `USD`, `EUR`, `CZK`, `GBP`)
- If `currency` is omitted, validators MUST emit a Warning (`money-missing-currency`), and renderers MUST render the amount alone. A style template or renderer configuration MUST NOT supply a currency, because the same source would then state different debts under different styles. LegalDown defines no default currency: it is specified per `{{money:}}` directive
- If `currency` is not a recognized ISO 4217 code, validators MUST emit a Warning (`money-unknown-currency`), and renderers MUST render the amount followed by the code as written (e.g., "5,000 XBT"), without padding to minor units. The amount is never replaced by a failure marker
- Renderers MUST format the amount according to the active locale or style template settings (e.g., "$10,000.00", "USD 10,000.00", "€500.00")

### 10.4 Party Directive

The `{{party:}}` directive represents a reference to a party declared in frontmatter. It identifies a party by its `name` identifier and allows an optional inline display override for grammatical or stylistic inflection.

**Syntax:**

```markdown
{{party: party-name}}
{{party: party-name, label=text}}
{{party: party-name, note=text}}
{{party: party-name, label=text, note=text}}
```

**Examples:**

```markdown
The Company acts through {{party: acme-corporation, label=the Company}} under this Agreement.

Notices under this Agreement shall be delivered to {{party: beta-industries}}.

{{party: acme-corporation, label=the Company, note=Adopting entity}} may amend this Policy from time to time.
```

**Rules:**

- The `party-name` value MUST be a non-empty string matching the identifier format `[a-z][a-z0-9-]*` (a lowercase ASCII letter followed by zero or more lowercase ASCII letters, digits, or hyphens)
- The directive MUST resolve against a party `name` in the frontmatter `sides[].parties[]` arrays
- The optional `label` parameter specifies display text for rendering; if omitted, the renderer MUST use the party's `label` and fall back to `legal_name`. It SHOULD be a name or a role of the same party, because no rule notices a label that names another one
- The `label` value is plain text and follows §11.3 (e.g., `label="Smith, Jones & Co."`)
- Renderers MUST format the resolved party reference according to the active locale or style template settings

### 10.5 Duration Directive

The `{{duration:}}` directive represents a time duration inline in document text. It specifies a numeric value and a time unit.

**Syntax:**

```markdown
{{duration: value, unit=UNIT}}
{{duration: value, unit=UNIT, note=text}}
```

Where `UNIT` is one of: `S` (seconds), `MIN` (minutes), `H` (hours), `D` (days), `W` (weeks), `MO` (months), `Y` (years).

**Examples:**

```markdown
This Agreement shall remain in effect for {{duration: 12, unit=MO}}.

The notice period shall be {{duration: 30, unit=D}}.

The cure period shall be {{duration: 2, unit=W}}.

The service level response time shall not exceed {{duration: 4, unit=H, note=Critical incident response target}}.
```

**Rules:**

- The `value` MUST be a positive number in the form of an amount (§10.3); zero and negative values are not allowed
- With the units `MO` and `Y`, the value MUST be a whole number written without a decimal point. Write one and a half years as `{{duration: 18, unit=MO}}`
- `D` means calendar days. For business days, write the period as text ("ten business days"), and define the term
- Renderers MUST NOT convert a duration to another unit or change its value: 30 days is not 1 month, and 24 hours is not 1 day
- The `unit` parameter is REQUIRED and MUST be one of: `S`, `MIN`, `H`, `D`, `W`, `MO`, `Y`. The bare unit `M` is deliberately not defined — in ISO 8601 it can denote months or minutes; validators MUST reject it with a diagnostic suggesting `MIN` (minutes) or `MO` (months)
- A renderer cannot know the grammatical case that a sentence needs. Czech, for example, has "4 hodiny" but "do 4 hodin". Where the printed form does not fit, write the duration as ordinary text
- Renderers MUST format the duration according to the active locale or style template settings (e.g., "12 months", "30 days", "4 hours", "1 year")

### 10.6 Custom Field Directive

The `{{field:}}` directive represents a custom structured value inline in document text. It uses a caller-defined type name and passes the raw value through unchanged for rendering.

**Syntax:**

```markdown
{{field: value, type=type-name}}
{{field: value, type=type-name, note=text}}
```

**Examples:**

```markdown
The property {{field: CZ0100000001, type=cadastral-id}} is transferred...

Pursuant to {{field: 25 Cdo 1234/2025, type=case-number}}...

Invoice {{field: INV-2026-0042, type=invoice-id}} remains unpaid.
```

**Relationship to built-ins:**

| Directive | Formatting | Validation | Declaration needed |
|---|---|---|---|
| `{{date:}}` | Locale-aware | Built-in | No |
| `{{money:}}` | Locale-aware | Built-in | No |
| `{{duration:}}` | Locale-aware | Built-in | No |
| `{{field:}}` | Pass-through | By declaration | Optional (recommended when using `field_types`) |

**Rules:**

- The `value` is REQUIRED
- The `value` is the first positional parameter of the directive
- Because commas separate directive parameters and `}}` terminates the directive, an unquoted `value` MUST NOT contain a comma (`,`) or the sequence `}}`. A quoted `value` (§11.3) MAY contain both: `{{field: "Smith, Jones & Co. v. Doe", type=case-name}}`
- Optional spaces and tabs immediately after `{{field:` and optional spaces and tabs surrounding parameter separators are directive syntax and are not part of the `value`; so is the quoting of a quoted `value`
- After parsing (including removal of value quoting and application of the §11.3 escape sequences), implementations MUST preserve the resulting `value` exactly, with no further trimming, normalization, character escaping/unescaping, or locale-aware formatting
- The `type` parameter is REQUIRED and MUST follow the identifier format `[a-z][a-z0-9-]*`
- If frontmatter `field_types` is present, the `type` SHOULD match a declaration in `field_types`
- If `field_types` is absent entirely, implementations MUST accept any `type` value that follows the identifier format without emitting a warning
- Renderers MUST pass the parsed `value` through unchanged

### 10.7 Placeholder Directive

The `{{placeholder:}}` directive represents a fillable inline blank. Placeholders are declared directly where they are used and MUST NOT require any separate frontmatter declaration; a template MAY optionally declare a placeholder's id as a question to give it a prompt and default (§15.2). They appear in document text and MAY also appear as quoted string values in frontmatter (see §3.10).

**Syntax:**

```markdown
{{placeholder: placeholder-id}}
{{placeholder: placeholder-id, type=text}}
{{placeholder: placeholder-id, type=date}}
{{placeholder: placeholder-id, type=money, currency=EUR}}
{{placeholder: placeholder-id, type=duration, unit=MO}}
{{placeholder: placeholder-id, note=text}}
{{placeholder: placeholder-id, type=money, currency=EUR, note=text}}
```

**Examples:**

```markdown
The purchase price shall be {{placeholder: purchase-price, type=money}}.

Delivery by {{placeholder: delivery-date, type=date}}.

Governed by the laws of {{placeholder: governing-jurisdiction}}.
```

**Rules:**

- The `placeholder-id` value MUST be a non-empty string matching the identifier format `[a-z][a-z0-9-]*` (a lowercase ASCII letter followed by zero or more lowercase ASCII letters, digits, or hyphens)
- The `type` parameter is OPTIONAL; if omitted, implementations MUST treat it as the type declared for the placeholder's question (§15.2), or as `text` when no question is declared
- Implementations MUST support placeholder types `text`, `date`, `money`, and `duration`
- Additional type-specific parameters MAY be provided when defined for the selected `type`; for `type=money`, `currency` MAY be provided using an ISO 4217 three-letter code; for `type=duration`, `unit` MAY be provided using a unit from §10.5, and an invalid `unit` follows the `{{duration:}}` rule — `[INVALID DURATION UNIT: UNIT]` and a validation Error
- A placeholder id MAY equal the id of a value question declared in `questions` (§15.2); the declaration then supplies the placeholder's type and a prompt for the person filling it
- The `note` parameter is OPTIONAL and follows the general field spec rules in Section 10.1
- Multiple occurrences using the same `placeholder-id` refer to the same logical blank
- Placeholder ids form their own namespace (§5.6) — a `placeholder-id` MAY coincide with a section, attachment, or definition identifier without any relation between them
- All occurrences of the same `placeholder-id` MUST use the same effective `type`
- The occurrences of a `placeholder-id` that fix a `currency` (for `type=money`) or a `unit` (for `type=duration`) MUST all fix the same one, because one blank cannot hold two currencies or units; a conflict is an Error (`placeholder-type-inconsistent`)

### 10.8 Side Directive

The `{{side:}}` directive references a **side** declared in frontmatter (§3.3) — the collective grouping of parties — by its `name` identifier, with an optional inline display override. It is the collective counterpart of `{{party:}}` (§10.4).

**Syntax:**

```markdown
{{side: side-name}}
{{side: side-name, label=text}}
{{side: side-name, note=text}}
{{side: side-name, label=text, note=text}}
```

**Examples:**

```markdown
The {{side: clients, label=Clients}} shall be jointly and severally liable for the fees.

Notices to the {{side: providers}} shall be delivered to each of its parties.
```

**Rules:**

- The `side-name` value MUST be a non-empty string matching the identifier format `[a-z][a-z0-9-]*`
- The directive MUST resolve against a side `name` in the frontmatter `sides[]` array
- The optional `label` parameter specifies display text for rendering; if omitted, the renderer MUST use the side's `label`, falling back to the §3.6 derivation from `name` (hyphens replaced by spaces, each word capitalized)
- The `label` and `note` values are plain text and follow the value rules in §11.3

---

## 11. Directives

All LegalDown-specific extensions use double-brace directive syntax `{{directive: argument}}` to clearly distinguish them from standard Markdown and avoid ambiguity. This section defines the directive vocabulary (§11.1), the formal syntax shared by all directives (§11.2), value quoting (§11.3), and where directives are recognized (§11.4).

### 11.1 Core Directives

| Directive | Level | Purpose |
|---|---|---|
| `{{ref: id}}` | Core | Cross-reference to section |
| `{{def: id}}` | Core | Mark the preceding quoted term as a definition (`id` optional; auto-derived from the term when omitted) |
| `{{term: id}}` | Core | Reference a defined term |
| `{{term: id, label=text}}` | Core | Reference a defined term with custom display text |
| `{{date: YYYY-MM-DD}}` | Core | Inline date value |
| `{{money: amount}}` | Core | Inline monetary amount |
| `{{money: amount, currency=CODE}}` | Core | Inline monetary amount with currency |
| `{{party: party-name}}` | Core | Inline party reference by name |
| `{{party: party-name, label=text}}` | Core | Inline party reference with display text |
| `{{side: side-name}}` | Core | Inline side (collective) reference by name |
| `{{side: side-name, label=text}}` | Core | Inline side reference with display text |
| `{{duration: value, unit=UNIT}}` | Core | Inline time duration with unit |
| `{{field: value, type=type-name}}` | Core | Inline custom typed value with pass-through rendering |
| `{{placeholder: placeholder-id}}` | Core | Inline fillable blank (defaults to `type=text`) |
| `{{placeholder: placeholder-id, type=money, currency=CODE}}` | Core | Inline typed blank with type-specific parameters |
| `{{include: path}}` | Full | Include external file |
| `{{attach: id}}` | Core | Reference a declared attachment |
| `{{attach: id, label=text}}` | Core | Attachment reference with display text |
| `{{choose: question-id, value=text, ...}}` | Core | Inline choice between plain-text phrases by a template answer (§15.5) |

The **Level** column states the conformance level (Section 17) at which implementations MUST support the directive. `{{include:}}` expansion is a Full capability, and rendering the *content* of attachment files referenced via `{{attach:}}` is likewise Full (§17.4); resolving `{{attach:}}` to its declared `title` is Core. The column says nothing about documents: no directive is ever required to appear in a document — which directives to use is an authoring choice.

### 11.2 Formal Grammar

Every directive conforms to the following grammar (EBNF):

```ebnf
directive        ::= "{{" name ":" ws* [ argument ( ws* "," ws* argument )* ] ws* "}}"
name             ::= lowercase+
argument         ::= named-parameter | positional-value
named-parameter  ::= parameter-name "=" value
parameter-name   ::= lowercase ( lowercase | digit | "-" )*
positional-value ::= value
value            ::= quoted-value | unquoted-value
quoted-value     ::= '"' ( escape | quoted-char )* '"'
escape           ::= "\" ( '"' | "\" )
quoted-char      ::= any character except '"' and line breaks
unquoted-value   ::= any run of characters not containing ",", the sequence "}}",
                     or line breaks, and not beginning with '"'; leading and
                     trailing spaces and tabs are trimmed
ws               ::= " " | tab
lowercase        ::= "a" ... "z"
digit            ::= "0" ... "9"
```

**Rules:**

- No space or tab is permitted between `{{` and the name, or between the name and `:`. Spaces and tabs after the `:`, around commas, and before `}}` are optional directive syntax and never part of a value
- The entire directive MUST appear on a single line (§11.5)
- A directive takes **at most one positional value**, which MUST precede all named parameters
- An argument is a **named parameter** if and only if it begins with a `parameter-name` immediately followed by `=` (no intervening spaces or tabs); every other argument is positional. An unquoted positional value whose text would match that pattern MUST be written as a quoted value (§11.3) to avoid misinterpretation
- Named parameters are **order-insensitive**. The examples in this specification show a conventional order (type-specific parameters first, `note` last), which is RECOMMENDED for readability but not required
- A directive MUST NOT contain the same named parameter more than once — validators MUST report a duplicate as an Error
- A named parameter whose name is not defined for the directive MUST be ignored for rendering and reported as a validation Warning (consistent with §13.5, placeholder rule 7)
- Which arguments a directive requires or permits — and any constraints on their values beyond this grammar — are defined in that directive's own section (§6, §7, §10, §12, §15.5)

### 11.3 Value Quoting

Any positional value or named-parameter value MAY be enclosed in straight double quotes (U+0022). Quoting is part of directive syntax, not of the value: after parsing, a quoted and an unquoted spelling of the same value are indistinguishable, and all downstream rules (rendering, `{{field:}}` pass-through preservation) apply to the decoded value.

Quoting exists to carry characters that are otherwise directive syntax:

```markdown
{{field: "Smith, Jones & Co. v. Doe", type=case-name}}

{{party: sjc, label="Smith, Jones & Co."}}
```

**Rules:**

- An **unquoted** value MUST NOT contain a comma (`,`), the sequence `}}`, or a line break, and MUST NOT begin with `"`; its leading and trailing spaces and tabs are trimmed
- A value whose first character other than a space or tab is `"` MUST be parsed as a quoted value. If its closing quote is missing, the directive is malformed (§16.2) — it never falls back to an unquoted parse
- A **quoted** value MAY contain commas, the sequence `}}`, `=`, and leading or trailing spaces (all preserved exactly); it MUST NOT contain a line break
- Within a quoted value, `\"` denotes a literal double quote and `\\` denotes a literal backslash; the `escape` alternative is matched preferentially over `quoted-char`. A backslash followed by any other character is not an escape sequence — it is an ordinary `quoted-char` and is preserved as written (e.g., `{{field: "C:\Users\doe", type=path}}` is valid, and the value is `C:\Users\doe`)
- A quoted value MUST be terminated by a closing `"` on the same line, followed only by optional spaces and tabs and then `,` or `}}`; anything else makes the directive malformed (§16.2)
- A `label` or `note` is plain text: renderers print a `label` character for character, and `*` or `_` in it is not formatting. Neither may contain a directive; `{{` followed by a name and `:` in it is an Error (`note-invalid`, §16.5)
- Only the straight double quote (U+0022) delimits quoted values. Typographic quotation marks (`“ ” „ « »` etc.) are ordinary value characters — validators MUST emit a Warning when an unquoted value begins with one, since it usually means an editor auto-curled an intended quote

### 11.4 Recognition Contexts and Escaping

Directives are recognized in body text — paragraphs, list items, table cells, and block quotes — and in frontmatter only as specified in §3.10. In a heading (§4.2), an unescaped `{{` followed by a directive name and `:` is the Error `heading-not-plain` (§16.2), whether or not the directive is complete or known. No other rule about directives applies to it, and it has the effect and the extent of a malformed directive (below).

Directives are **not** recognized inside:

- Inline code spans (`` ` ``)
- Fenced or indented code blocks
- HTML comments (`<!-- -->`) — their content is stripped from output regardless (§8.6)
- Other raw HTML (§8.7) — an HTML block, or an inline tag itself, such as the attribute in `<a title="...">`; the text between two inline tags is ordinary text, where directives are recognized
- Link reference definitions, which are themselves an Error (§8.7)
- Autolinks, and link and image destinations and titles

In those contexts, directive-like text is literal text. In the contexts of the last item it would become part of a URL or title, so validators report it as `brace-stray` (§16.2), or, for a `{{placeholder:}}` or `{{choose:}}`, as the Error `insertion-boundary` (§15.7.3). The same exclusion applies to anchor and condition markers (`{#id}`, `{when=...}`, §5.2, §5.7, §15.3): such a marker appearing in one of these contexts is not an anchor or condition, does not enter the anchor namespace, and MUST NOT trigger the misplaced-anchor Warning of §16.2. Drafting notes (§15.6) are block quotes, so directives inside them are recognized.

**Processing order.** Markdown and LegalDown constructs can overlap: a backtick inside a directive value, a `|` inside a directive in a table. So that every implementation reads such text the same way, the result MUST be that of the following phases, applied to each file in this order, however an implementation is built:

1. **Frontmatter** is separated from the body (§3.1).
2. **Blocks.** The body is divided into blocks — headings, paragraphs, lists, block quotes, tables, code blocks, HTML blocks — as CommonMark and the GFM table extension define. Directives and markers are ordinary text in this phase: they never change which block a line belongs to.
3. **Table cells.** A table row is divided into cells at every `|` that is not directly preceded by a backslash, even inside a directive or a code span. In each resulting cell, every `\|` is then replaced by `|` before anything else in the cell is read, so in a table `{{field: "a\|b", type=code}}` has the value `a|b`. A backslash directly before a `|` always escapes it, however many backslashes precede it: `\\|` does not end a cell.
4. **Inline scan.** The text of each heading, paragraph, and table cell is read from left to right as CommonMark defines, with one addition: an unescaped `{{` followed by a directive name and `:` begins a directive. Among backslash escapes, code spans, HTML comments and tags, autolinks, and directives, **whichever starts first wins**, and the text it covers is not read again, so it can neither open nor close another construct. In ``{{field: a`b, type=code}} and `c` ``, the first backtick belongs to the directive and only `c` is a code span; in `` `{{ref: x}}` `` there is no directive. A backtick that opens no code span, because no matching backtick follows, is ordinary text. The destination and title of a link or image are found where CommonMark finds them, directly after the `]` that closes the link text, and directive-like text there counts as the characters it is written with. So `[rules](<https://example.com/{{ref: scope}}>)` is a link whose destination holds no directive, while `[rules](https://example.com/{{ref: scope}})` is not a link at all, because a destination without angle brackets cannot hold a space; its directive is recognized.
5. **Markers.** An anchor or condition marker (§5.2, §5.7, §15.3) is recognized at the end of its heading or paragraph (in a list item, of the item's first paragraph, §5.7), with or without a space before it, in text that phase 4 left as ordinary text. Comments after it are ignored, as in `The fee is fixed. {#fee} <!-- agreed -->`.
6. **Remaining inline constructs** — emphasis and character references — are resolved as CommonMark defines. For the emphasis rules, a directive counts as the characters it is written with, so it begins with the punctuation character `{` and ends with `}`.

A character reference never forms part of a directive or marker: `&#123;&#123;` is literal text.

**Escaping a literal `{{`:** LegalDown inherits CommonMark backslash escapes for punctuation, so escaping the first brace (`\{`) prevents the sequence from forming a directive opener — `\{{ref: x}}` renders as the literal text `{{ref: x}}`.

**Opener commitment:** In a recognized context, an unescaped `{{` immediately followed by a `name` and `:` begins a directive. The directive is **malformed**, which is an Error (`directive-malformed`, §16.2), if either:

- it cannot be completed according to the grammar (§11.2) on the same line (in a table, within the same cell), for example because a quoted value is not terminated. It then extends to the end of the line or cell, but not over a marker (§5.2, §5.7, §15.3) that ends its heading, paragraph, or list item; or
- it is complete, but has a positional value after another value or parameter, usually because of an unquoted comma, as in `{{party: sjc, label=Smith, Jones & Co.}}`; or it repeats a parameter, for which the Error is `directive-duplicate-param`. It then ends at its `}}`.

A malformed directive has no effect. It declares and uses nothing, no other rule about directives applies to it, and renderers MUST show `[INVALID DIRECTIVE: name]` in place of its whole extent. The rest of the document is checked as if the directive were not there: a term that it was to define is undefined.

In a recognized context, an unescaped `{{` **not** followed by a `name` and `:` is literal text; validators MUST emit a Warning, since stray double braces usually indicate a typo.

### 11.5 General Directive Rules

- Directives are case-sensitive — always lowercase
- Directives MUST NOT span multiple lines
- A `label` parameter (or any other display override) never suppresses a failure marker: when a directive's target cannot be resolved, the applicable bracketed marker and its validation diagnostic take precedence over the override, so a broken reference can never render as though it resolved. The one exception is a `{{term:}}` in an amendment whose earlier documents end at one that no tool can read, such as a PDF: there the label is displayed (§7.5)
- An unknown directive (well-formed per §11.2, but with a name this specification does not define) is a validation **Error**. Renderers MUST replace it with `[UNKNOWN DIRECTIVE: name]` — consistent with the other bracketed failure markers — and MUST NOT print the directive source verbatim into rendered output (a typo like `{{trem: services}}` must never leak into an executed document)
- Implementations MAY offer an explicit, non-default permissive mode that instead emits a Warning and passes unknown directives through as-is (forward compatibility with future directive names)
- When the document declares a `legaldown` version newer than the implementation supports (§3.2), validators SHOULD report unknown directives as Warnings rather than Errors — they may be constructs introduced by the newer version, and §3.2 promises processing does not fail solely on an unknown version; the `[UNKNOWN DIRECTIVE: name]` rendering marker still applies
- Implementations MUST NOT fail silently on unknown directives

---

## 12. File Inclusion

### 12.1 Syntax

File inclusion inserts the content of an external LegalDown fragment at the position of the directive. Include processing is a Full-level capability (§17.4).

```markdown
# Schedule A — Service Description {#schedule-a}

{{include: schedules/service-description.lgd}}

# Schedule B — Pricing {#schedule-b}

{{include: schedules/pricing.lgd}}
```

### 12.2 Include Fragments

Include targets use the same file model as LegalDown attachment files (§12.4): they are **body-only LegalDown fragments**, not standalone documents.

- The include target MUST be a LegalDown file (`.lgd`, `.legaldown`, or `.legal.md`); non-LegalDown files cannot be included
- The included fragment MUST NOT contain YAML frontmatter — the main document's frontmatter applies
- The included fragment MUST NOT contain a level 1 heading (`#`) — the author writes the surrounding heading in the including document, as in the §12.1 example
- An `{{include:}}` MUST be the only content of a top-level or preamble paragraph, apart from a marker (below) and comments (§8.6). In a sentence, list item, table, or block quote, or together with a second `{{include:}}` in one paragraph, it is an Error (`include-not-alone`, §16.11) and is not expanded; a renderer shows the marker of §17.5 in its place. Two includes that follow each other are separated by a blank line
- Every file is read on its own, as a complete Markdown text. The content of the fragment then takes the place of the paragraph, and the result is the **combined document**, on which sections, anchors, and numbering are based. A list, a code block, or any other construct therefore never continues from one file into the next: a list at the end of a fragment and a list after the `{{include:}}` are two lists
- Heading levels are **not** re-based. The combined document MUST satisfy the heading hierarchy rules (§4.1) — a fragment whose headings would skip a level at its insertion point is invalid, and so is one with headings in the preamble. Text after an `{{include:}}` belongs to the last section that the fragment opened
- A fragment MAY itself contain `{{include:}}` directives; circular includes MUST be detected across the entire include chain and rejected with an error — except in a template, where `{{include:}}` appears only in the template's own body (§15.3)
- The paragraph of an `{{include:}}` is replaced by its fragment, so it takes no anchor: a marker holding `#id` there is literal text, and the `{{include:}}` does not stand alone. In a template, the paragraph MAY carry a condition that includes or omits the whole fragment (§15.3); a template's fragments are further restricted by §15.3 (included once, no nested includes, conditions, or drafting notes, explicit heading identifiers)
- A `{{def:}}` inside an included fragment registers a document-wide term, exactly as in attachment files (§7.2, §12.4)
- Section identifiers in included fragments MUST be unique across the entire combined document, except between alternatives in a template (§15.4)
- Validation of the combined document (including all inclusions) is REQUIRED (§16.11)

### 12.3 Distinction from Attachments

| Aspect | `{{include:}}` | Attachments |
|---|---|---|
| Purpose | Content that takes the place of the directive's paragraph | Structurally distinct appendix to the document |
| Position in output | Where the directive appears in body | After main body, in declared order |
| Heading | Author writes it in body | Renderer generates from frontmatter `title` |
| Metadata | None | `id`, `title`, `file` in frontmatter |
| File model | Body-only fragment — no frontmatter, no `#` (§12.2) | Body-only fragment — no frontmatter, no `#` (§12.4) |
| Referenceable by | Section ids and item/paragraph anchors (§5.7) | `{{attach: id}}` directive |
| Non-LegalDown files | Not supported | Supported (content or slip sheet, §13.8) |

### 12.4 Attachment Files

LegalDown attachment files are body-only LegalDown content fragments included by a parent LegalDown document. They MUST NOT contain frontmatter. They MUST NOT contain a level 1 heading (`#`), because the renderer prints the `title` from frontmatter as the attachment's heading. They inherit the parent document's context — definitions, field types, metadata. An attachment file is not a standalone document, but its content is held to the same rules as the main body:

- For the heading hierarchy (§4.1), the attachment's `title` counts as its level 1 heading. It has no section identifier, because the attachment `id` identifies it; it takes no part in auto-generated identifiers (§5.5); and the rules for heading text do not apply to it. Headings in the file therefore start at `##`, and a `###` before the first `##` skips a level (`heading-skip`, §16.2)
- Everything in the file lies in a section, so an attachment has no preamble (§4.4): items and top-level paragraphs before the first `##` MAY carry anchors (§5.7)
- Every check of §16 that concerns body content applies to the file, and its diagnostics name the file and the line in it. Checks that compare identifiers or count uses work on the combined document. Reading the file is a Full capability (§17.4)
- Its sections are numbered on their own (§13.8)

**What attachment files can use:**

- All standard LegalDown body syntax, except standalone-document structure requirements (for example, frontmatter)
- `{{term:}}` referencing definitions declared in the main document
- `{{ref:}}` referencing sections in the main document or other attachments
- `{{attach:}}` referencing other attachments
- All field spec directives (`{{date:}}`, `{{money:}}`, `{{duration:}}`, `{{field:}}`, etc.)
- Their own section identifiers (validated for uniqueness across the entire combined document)

**Example attachment file (attachments/service-description.lgd):**

(assumes the parent document declares `{{def: services}}` and `{{def: business-hours}}` in its body)

```markdown
Provider shall deliver the following {{term: services}}:

- Platform hosting and maintenance
- Technical support during {{term: business-hours}}
- Monthly performance reporting

## Service Levels {#service-levels}

Provider shall maintain system uptime of 99.9% measured monthly.
Response time for critical issues shall not exceed {{duration: 4, unit=H}}.
```

**Non-LegalDown attachment files:**

- Declared in frontmatter identically to LegalDown attachments
- Referenceable via `{{attach: id}}`
- Occupy their declared position in the attachment order
- Validators check that the file exists but perform no content validation
- Renderers show that the attachment belongs to the document, as §13.8 defines

---

## 13. Rendering

### 13.1 Section Numbering

Because LegalDown source contains no hardcoded numbers, renderers MUST generate all section numbering at render time. Numbering MUST follow the heading hierarchy (`#`, `##`, `###`, etc.). A template is numbered after assembly (§15.7), or as the template view defines when rendered without answers (§15.8).

**Supported numbering schemes:**

| Heading level | Decimal (default) | Legal outline | Mixed | None |
|---|---|---|---|---|
| 1 | 1. | I. | 1. | — |
| 2 | 1.1 | A. | (a) | — |
| 3 | 1.1.1 | 1. | (i) | — |
| 4 | 1.1.1.1 | a. | (A) | — |
| 5 | 1.1.1.1.1 | (i) | (1) | — |
| Reference to a level 5 heading | 1.1.1.1.1 | I.A.1.a(i) | 1(a)(i)(A)(1) | The heading text |

Under the outline and mixed schemes, a heading shows only the last part of its number. A reference (§13.3) joins the parts of all levels, with a period between two parts that have no parentheses, and without a final period. Under the None scheme, headings have no number.

Numbering scheme MUST be configurable per render job and SHOULD be specifiable in the style template or renderer configuration file (§13.7). Default scheme is decimal.

### 13.2 List Enumeration

Renderers SHOULD convert Markdown lists to legal enumeration based on nesting level and the active style template. The default enumeration is:

| List level | Default enumeration |
|---|---|
| 1st level | (a), (b), (c) |
| 2nd level | (i), (ii), (iii) |
| 3rd level | (A), (B), (C) |
| 4th level | (1), (2), (3) |
| 5th level | (I), (II), (III) |

Deeper levels begin again with (a). After (z) come (aa), (ab), and so on, and headings with letters continue in the same way. Under the mixed scheme (§13.1), whose headings use the same sequence, a list continues where the heading of its section stops: in a section numbered 1(a), the first list level is (i). A list and the subsections of the same section then share their numbers, so a reference to one of them draws `ref-ambiguous` (§16.3).

Style templates MAY define different sequences per level (§13.7). This behavior MUST be configurable and MAY be disabled to preserve plain bullet points. A list that holds the target of a `{{ref:}}`, directly or in a nested list, MUST be enumerated even then, with the default enumeration, because the reference needs a designation.

This section does not apply to lists inside block quotes, which are reproduced as written (§8.4).

**Ordered lists.** Renderers MUST number the items of every ordered list 1, 2, 3, … at render time, whatever numbers the source holds (§1.2): a list written `3.`, `4.` is printed 1., 2. By default they keep Arabic numbers (1., 2., 3.); a style template MAY apply the enumeration of unordered lists to them.

**Paragraph numbering.** A style template MAY number the top-level paragraphs within each section, either as 5.1, 5.2, … or as (1), (2), …. Paragraph numbering is off by default. Together with item and paragraph anchors (§5.7), it lets `{{ref:}}` target untitled numbered provisions ("čl. 5 odst. 2" style) without fake headings.

**Section-qualified numbers.** Numbers of the form 5.1, 5.2, … consist of the section number, a period, and a count. A style template MAY use this form for top-level paragraphs or for first-level list items, but not for both. The count runs through the whole section, so a second list continues the numbers of the first; the list levels below start with (a), also under the mixed scheme. Two rules keep these numbers unique, the first under every scheme:

- In a section that has subsections, the numbers 5.1, 5.2, … belong to the subsections. There, paragraphs are numbered (1), (2), … instead, and first-level list items take the default enumeration above
- Where there is no section number, because the scheme is None or the text stands in an attachment without headings (§13.8), the count stands alone: 1, 2, …

The preamble is not a section (§4.4): its paragraphs are not numbered, and its list items take no section-qualified numbers.

### 13.3 Reference Resolution

When rendering `{{ref: id}}`:

1. Locate the target by its identifier
2. Determine the target's designation under the active numbering scheme and style template, as defined below
3. Replace the directive with the designation (e.g., "3.2")
4. Create a hyperlink to the target in formats supporting links
5. If the target is not found or has no designation, insert `[BROKEN REF: id]` and emit a validation Error (`ref-broken`, `ref-not-enumerated`, §16.3). A target that may lie in a file that was not read is treated as §17.5 defines

**Designations:**

| Target | Designation | Example |
|---|---|---|
| Section | Its number with the parts of all levels (§13.1); under the None scheme, its heading text | 3.1 · I.A · Termination |
| Paragraph | Its number: section-qualified, or in parentheses after the designation of the section | 5.2 · 5(2) · Termination 2 |
| List item | The designation of the paragraph or section that the list belongs to, then the marker of every item from the first list level down to the target, each in parentheses | 3.1(b)(ii) · 5.2(a) · 3(2) · Termination (a) |

- A list belongs to the last numbered paragraph before it that stands directly in the same section. Where paragraphs are not numbered, or none stands before the list, it belongs to the section
- The number of a section-qualified item is complete in itself: 5.2 for the item, 5.2(a) for an item nested in it
- How a reference prints a paragraph number and an item marker is a style template setting, so that a Czech style can print "5 odst. 2 písm. a)" and a German one "5 Abs. 2 lit. a". By default each stands in parentheses as in the table, for ordered lists too: item 2 of an ordered list in Section 3 is 3(2)
- Under the None scheme, the heading text and a space stand before everything else, including a count that stands alone (§13.2): Termination 2, Termination (2), Termination 2(a), Termination (a)

**A paragraph without a number has no designation.** When the active style template does not number paragraphs, a `{{ref:}}` to a paragraph is an Error (`ref-not-enumerated`). Rendering the section number instead would extend the reference from one paragraph to the whole section, and so change what the document says. Number the paragraphs, turn the paragraph into a subsection or a list item, or refer to the section.

**Ambiguous references.** Two lists in one section both begin with (a), so "Section 3(a)" can mean two items. Implementations MUST emit a Warning (`ref-ambiguous`, §16.3) for a `{{ref:}}` whose rendered designation is also that of another section, numbered paragraph, or list item, whether or not that place has an anchor. The answer depends on the style template: where paragraphs are numbered, the two items are 3.1(a) and 3.2(a), and nothing is ambiguous. The designation includes the title added to a reference between the main body and an attachment (below); without a title, only places in the same scope are compared. To resolve the ambiguity, join the lists, give one of them a subsection of its own, or number the paragraphs.

**References between the main body and attachments:** the main body and each attachment number their sections separately (§13.8), so a number alone would be ambiguous. When a reference and its target lie in different scopes, the renderer MUST add the target's scope in parentheses after the designation: the attachment's `title` when the target lies in an attachment, or the document's `title` when it lies in the main body. The number comes first, so that it follows the author's own word, and no word is generated:

| Source | Target | Rendered |
|---|---|---|
| `Section {{ref: service-levels}}` | Section 2 of an attachment | Section 2 (Schedule A: Service Description) |
| `item {{ref: hosting}}` | An item before the first heading of an attachment | item (a) (Schedule A: Service Description) |
| `Section {{ref: payment}}`, in an attachment | Section 5 of the main body | Section 5 (Master Service Agreement) |

Within the same scope, the plain designation is used. Because the title is added, authors SHOULD NOT write it after the reference as well.

### 13.4 Definition Resolution

`{{term: id}}` and `{{term: id, label=text}}` render as §7.3 defines, with the exceptions of §7.5 (amendments) and §17.5 (files not read).

### 13.5 Field Spec Resolution

When rendering `{{date: value}}` or `{{date: value, note=text}}`:

1. Validate the date value is a valid ISO 8601 date
2. Format the date according to the active locale or style template, in the document's language (§10.1)
3. Ignore any `note` parameter for rendered output
4. Replace the directive with the formatted date text
5. If the date is invalid, insert `[INVALID DATE: value]` and emit a validation error

When rendering `{{money: amount}}`, `{{money: amount, note=text}}`, `{{money: amount, currency=CODE}}`, or `{{money: amount, currency=CODE, note=text}}`:

1. Validate the amount is a valid, non-negative numeric value
2. If a `currency` parameter is provided, validate it is a recognized ISO 4217 code; if none is provided, emit a validation warning and render the amount alone
3. Format the amount according to the active locale or style template, including the currency symbol or code
4. Ignore any `note` parameter for rendered output
5. Replace the directive with the formatted monetary value
6. If the amount is invalid, insert `[INVALID AMOUNT: amount]` and emit a validation error
7. If the currency code is unrecognized, render the amount followed by the code as written, and emit a validation warning (§10.3)

When rendering `{{party: party-name}}`, `{{party: party-name, note=text}}`, `{{party: party-name, label=text}}`, or `{{party: party-name, label=text, note=text}}`:

1. If the `party-name` value is empty or malformed, insert `[INVALID PARTY: party-name]` and emit a validation error
2. If the `party-name` does not match any party declared in frontmatter, insert `[UNKNOWN PARTY: party-name]` and emit a validation error. Steps 1 and 2 take precedence over any `label`: a `label` never suppresses a failure marker, so an unresolved reference can never render as if it were fine
3. If a `label` parameter is provided, use it as the display text
4. If no `label` is provided, use the party's `label` field as the display text, falling back to `legal_name` if `label` is absent
5. Format the display text according to the active locale or style template
6. Ignore any `note` parameter for rendered output
7. Replace the directive with the formatted party reference text

When rendering `{{side: side-name}}`, `{{side: side-name, note=text}}`, `{{side: side-name, label=text}}`, or `{{side: side-name, label=text, note=text}}`:

1. If the `side-name` value is empty or malformed, insert `[INVALID SIDE: side-name]` and emit a validation error
2. If the `side-name` does not match any side declared in frontmatter, insert `[UNKNOWN SIDE: side-name]` and emit a validation error. Steps 1 and 2 take precedence over any `label`: a `label` never suppresses a failure marker, so an unresolved reference can never render as if it were fine
3. If a `label` parameter is provided, use it as the display text
4. If no `label` is provided, use the side's `label` field as the display text, falling back to the §3.6 derivation from `name` if `label` is absent
5. Format the display text according to the active locale or style template
6. Ignore any `note` parameter for rendered output
7. Replace the directive with the formatted side reference text

When rendering `{{duration: value, unit=UNIT}}` or `{{duration: value, unit=UNIT, note=text}}`:

1. Validate the value is a positive numeric value, and a whole number for `MO` and `Y`
2. Validate the `unit` parameter is one of: `S`, `MIN`, `H`, `D`, `W`, `MO`, `Y` (a bare `M` is rejected with a diagnostic suggesting `MIN` or `MO`, §10.5)
3. Format the duration according to the active locale or style template, in the document's language (§10.1) and without converting the unit (e.g., "12 months", "30 days", "1 year")
4. Ignore any `note` parameter for rendered output
5. Replace the directive with the formatted duration text
6. If the value is invalid, insert `[INVALID DURATION: value]` and emit a validation error
7. If the unit is missing or unrecognized, insert `[INVALID DURATION UNIT: UNIT]` and emit a validation error

When rendering `{{field: value, type=type-name}}` or `{{field: value, type=type-name, note=text}}`:

1. Validate the `type` parameter value matches the identifier format
2. If `field_types` is present, check whether the `type` value is declared there
3. Ignore any `note` parameter for rendered output
4. Replace the directive with the raw `value` exactly as provided
5. If the `type` parameter is missing or malformed, insert `[INVALID FIELD]` or `[INVALID FIELD: value]` when the `value` can be determined, and emit a validation error
6. If `field_types` is present and the `type` value is not declared, keep rendering the raw `value` and emit a validation warning

When rendering `{{placeholder: id}}` or `{{placeholder: id, ...}}`:

1. Validate the `id` value and determine the effective `type` — when `type` is omitted, the type of the declared question (§15.2), else `text`
2. Validate any type-specific parameters provided for the effective `type`
3. Treat repeated occurrences of the same `id` as the same logical blank
4. Ignore any `note` parameter for rendered output
5. Replace the directive with a visible blank marker according to renderer settings, such as `[_____]`
6. If the renderer cannot emit a visual blank, it MUST fall back to `[TBD: id]`
7. If a type-specific parameter name is not defined for the effective `type`, implementations MUST ignore that parameter for rendered output and emit a validation warning
8. If a type-specific parameter value is invalid, unrecognized, or a required type-specific parameter is missing, implementations MUST apply the rendering fallback and validation severity defined for that type-specific rule when such a rule exists; for example, for `type=money`, an unrecognized `currency` does not change the blank marker of step 5 and emits a validation warning, consistent with `{{money: ...}}`; for `type=duration`, an unrecognized `unit` MUST render as `[INVALID DURATION UNIT: UNIT]` and emit a validation error, consistent with `{{duration: ...}}`
9. If no type-specific fallback is defined for an invalid, unrecognized, or missing required type-specific parameter, insert `[INVALID PLACEHOLDER]` or `[INVALID PLACEHOLDER: id]` when the `id` can be determined, and emit a validation error
10. If the `id` is malformed, the `type` is unsupported, or repeated occurrences use inconsistent types, insert `[INVALID PLACEHOLDER]` or `[INVALID PLACEHOLDER: id]` when the `id` can be determined, and emit a validation error

### 13.6 Output Formats

Implementations SHOULD support:

| Format | Status | Notes |
|---|---|---|
| PDF | RECOMMENDED | Primary legal format, styled per style template |
| DOCX | RECOMMENDED | Compatibility with law firm workflows |
| HTML | RECOMMENDED | Web viewing with interactive hyperlinks |
| Plain text | OPTIONAL | Stripped output for comparison |

Text that comes from the document, its frontmatter, or an answers set MUST be escaped for the output format, and for any format used on the way to it. A file path that is written into the output as an address is percent-encoded, so that it still names the same file. A party named `<b>Acme</b>` is printed with these characters, and nothing in a document can become code in the output.

### 13.7 Style Templates

Renderers SHOULD support external style templates specifying:

- Font family, size, and weight per heading level
- Page layout (margins, headers, footers, page numbers)
- Section numbering scheme
- List enumeration scheme
- Paragraph numbering within sections (off by default)
- How a reference prints paragraph numbers and item markers (§13.3)
- Styling of defined terms, and whether quotation marks are printed where a term is defined (they are by default, §7.2)
- Table formatting
- Paragraph spacing and indentation
- Cover page format
- Parties block: its layout, its words (such as "Represented by") in the document's language, and whether it is printed (§3.6)
- Signature block layout (generation is implementation-defined, §2.2)
- Locale for value formatting (date order, number and decimal separators, currency display) — within the document's language, and never a default currency (§10.1, §10.3)
- Labels for template views — drafting notes and conditional units (§15.6, §15.8) — so that they follow the document's language

Style templates SHOULD be defined in a separate configuration file (e.g., YAML or JSON) completely independent of document content. The same LegalDown source SHOULD render correctly with any compatible style template.

### 13.8 Attachment Rendering

Attachments are rendered after the main document body, in the order declared in frontmatter.

**Rendering rules:**

- The renderer outputs the attachment `title` as the attachment heading — verbatim, with no generated labels
- A separator (e.g., horizontal rule, page break) SHOULD be inserted before each attachment
- **Numbering restarts in every attachment.** The `title` is not numbered. The `##` headings of an attachment are numbered as the level 1 headings of the main body are (1, 2, 3, …), its `###` headings as level 2 headings (1.1, 1.2, …), and so on. The main body and other attachments have no effect on these numbers
- Text before the first heading of an attachment has no section number, so the designation of an item or paragraph there is its path or number alone, such as "(a)". For §13.2, the attachment counts there as a section, and its `##` headings as the subsections, once its includes are spliced in
- **A non-LegalDown attachment is part of the document, so its absence MUST NOT go unnoticed.** In its declared position, the renderer inserts the file's content, if it can, or a **slip sheet**: a page or block that shows, below the title, the last component of the `file` path, and no generated words, which could be in the wrong language. A style template MAY turn slip sheets off; the renderer MUST then emit the Warning `content-not-rendered` (§16.9), which names each attachment left out of the output
- Where the content of a LegalDown attachment is not read, §17.5 says what stands in its place

---

## 14. Bilingual Documents

### 14.1 Overview

LegalDown supports bilingual and multilingual contracts via **separate files** — one document per language, with metadata linking them.

A translation is a **secondary document** derived from a **primary document**, unless all versions are equally authentic (§14.2): structure and identifiers originate in the primary and are mirrored into each translation; only the text is translated (§14.2).

### 14.2 Separate File Approach

Maintain separate LegalDown documents per language with identical heading structure and section identifiers:

**contract-en.lgd:**
```yaml
---
title: Service Agreement
language: en
translations:
  fr: contract-fr.lgd
authoritative: en
---

# Definitions {#definitions}

"Confidential Information" {{def: confidential-info}} means any non-public information...
```

**contract-fr.lgd:**
```yaml
---
title: Accord de service
language: fr
translations:
  en: contract-en.lgd
authoritative: en
---

# Définitions {#definitions}

« Information confidentielle » {{def: confidential-info}} désigne toute information non publique...
```

**Rules for the separate file approach:**

- Linked translation files MUST have identical heading hierarchy
- Linked translation files MUST use identical section identifiers
- An item or paragraph anchor used in several linked files SHOULD stand in the same place in each, since a party may cite "Section 3(b)" from any language version. The place of a paragraph is its section and its position among the top-level paragraphs there. The place of a list item is its section, the position of its outermost list among the top-level lists there, and the position of each item on the way down to it. Validators MUST emit a Warning (`translation-position-mismatch`, §16.7) where the places differ. In a template, they are compared before assembly, and alternatives that share an anchor (§15.4) are compared where they carry the same condition
- Validators MUST check structural consistency between linked files
- These rules cover attachments too. Linked files MUST declare the same attachment ids in the same order. Where the attachments under one id are LegalDown files in both languages, they are compared like the documents themselves. Titles and file paths may differ by language
- Linked templates (§15) MUST match in the following, so that one answers set assembles every language version to the same state, draft or final:
  - They declare the same question ids, types, choice value ids, and `default` values. A `text` question's default is translated, so they need only agree on whether it has one
  - They use the same placeholder ids, with the same effective types and fixed `currency` or `unit`
  - They carry the same conditions on the same units. For every identifier (section identifier, item or paragraph anchor, attachment id), the set of conditions on the units that carry it is identical, which covers alternatives sharing an identifier (§15.4). Every conditional list item and ordinary top-level paragraph MUST therefore carry an explicit anchor. Units that cannot carry one are compared in order: conditional paragraphs and list items of the preamble (§4.4), and conditional `{{include:}}` paragraphs (§12.2) within their section
  - They declare each definition under the same conditions: for every definition identifier, the presence conditions (§15.3) of its `{{def:}}` directives are the same
  - They list the same parameter names in corresponding `{{choose:}}` directives

  Only `prompt`, choice labels, `text` defaults, drafting notes, and `{{choose:}}` phrases are translated
- Cross-references resolve to section numbers (same in both versions)

**Primary and translations:**

- The **primary** document is the linked file whose `language` equals the declared `authoritative` language. `authoritative` therefore names the version that prevails, and the body says so too (§3.2)
- Without `authoritative`, no version is declared to prevail, and implementations MUST NOT treat one as if it did. This is right where all versions are equally authentic. In that case every heading and `{{def:}}` in every version SHOULD carry an explicit identifier, because there is no primary to take it from
- Identifiers originate in the primary — including any auto-generated there (§5.3 is deterministic, so tooling can compute them) — and are mirrored into each translation **explicitly**. Updating a translation means mirroring the primary's structural change under the same identifier and translating the text
- In a translation file and its LegalDown attachment files, every heading and every `{{def:}}` MUST therefore carry an explicit identifier (its counterpart's identifier from the primary). Auto-generation MUST NOT be relied upon in translation files — translated text would produce different identifiers and break the matching rules above
- When `authoritative` is absent, there is no primary: validators check the linked files symmetrically and MUST emit a Warning about auto-generated identifiers in any linked file

### 14.3 Bilingual Validation

Bilingual synchronization validation — a Full-level capability (§17.4) — MUST check:

- Linked files have identical heading hierarchy
- All section identifiers match between the linked files, and all attachment ids, in the same order
- All `{{def:}}` identifiers exist in both files
- Item and paragraph anchors that linked files share stand in the same place (a Warning, §14.2)
- The linked files declare the same set of languages (each file's `language` plus its `translations` keys)
- Linked templates declare the same questions, defaults (for `text` questions, only whether one is present), placeholders, and conditions — every conditional item and ordinary paragraph carrying an explicit anchor to match by — declare each definition under the same conditions, and use the same parameter names in corresponding `{{choose:}}` directives (§14.2)

Other violations are Errors; the per-rule severities are defined in §16.7.

## 15. Templates

### 15.1 Overview

A **template** is a LegalDown document that is filled in and tailored to produce other documents. Besides fillable blanks (`{{placeholder:}}`, §10.7), templates use:

- **Questions** (§15.2) — frontmatter declarations of what the person filling the template is asked
- **Conditions** (§15.3–§15.4) — sections, list items, paragraphs, included fragments, and attachments that are present only for certain answers
- **Inline choices** (§15.5) — a phrase inside a sentence that varies with an answer
- **Drafting notes** (§15.6) — guidance for the person using the template, never part of the finished document
- **Assembly** (§15.7) — the deterministic transformation of a template and a set of answers into an ordinary LegalDown document
- **The final check** (§15.9) — a validation option that rejects anything left unfinished

A template is not a separate file format. Any LegalDown document that declares `questions`, carries a `when=` condition, or contains a `{{choose:}}` directive is a template, and every other rule of this specification applies to it unchanged. The following states describe a document's progress:

| State | `questions`, `when=`, `{{choose:}}` | `{{placeholder:}}` | Drafting notes |
|---|---|---|---|
| Template | Present | MAY | MAY |
| Draft | Absent | MAY | MAY |
| Final | Absent | Absent | Absent |

Assembly turns a template into a draft; a draft whose blanks are all filled is final. Section numbering, reference resolution, and every other rendering step (§13) take place **after** assembly.

Two design constraints keep templates simple and safe:

- **Conditions attach only to whole structural units** — never to an arbitrary span of text. The single inline construct, `{{choose:}}`, selects between plain-text phrases and cannot contain structure.
- **A condition is a single test of a single answer.** There are no `and`/`or` operators. Nesting one conditional unit inside another requires both conditions; alternatives (§15.4) cover choice among several variants.

Together with the absence of hardcoded numbers (§1.2), these constraints make the following property hold: **a template that validates without Errors assembles into a document without Errors for every valid answers set** (§15.7.4).

In this section, "template" means a document template. Presentation settings are always called the **style template** (§13.7).

### 15.2 Questions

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
| `default` | OPTIONAL | The answer used when the answers set omits this question. It MUST meet every requirement assembly places on an answer (§15.7.1, §15.7.2 step 1) — including agreement with a currency or unit fixed by the question's placeholders, and no `{{` in a `text` default used in frontmatter — so that a template never fails assembly on its own default |
| `choices` | REQUIRED for `choice`; MUST NOT appear otherwise | Map of value id → label, with at least two entries. Value ids follow the identifier format (§5.2); labels are non-empty plain text in the document's `language`. Map order is presentation order |

**Rules:**

- Question ids follow the identifier format (§5.2)
- Question ids, choice value ids, and — in a template — the ids of undeclared placeholders MUST NOT be `y`, `n`, `yes`, `no`, `on`, `off`, `true`, `false`, or `null`. LegalDown reads them as text (§3.1), but other programs that write or read answers sets may turn them into booleans or null
- `questions` MUST be written in YAML block style (one key per line), because assembly edits frontmatter line by line (§15.7.2). The same applies to `attachments` in a template: block style, with each entry beginning `- id:`
- `questions` is a structural field: `{{placeholder:}}` MUST NOT appear anywhere inside it (§3.10)
- Additional fields on a question declaration are permitted and MUST be ignored, consistent with §3.7

**Blanks and decisions.** Question types fall into two groups:

- **Value questions** — `text`, `date`, `money`, `duration` — are filled through `{{placeholder:}}`. A placeholder id **is** a question id: when `questions` declares a value question with the same id as a placeholder, the declaration applies to every occurrence of that placeholder. The placeholder's effective type is then the declared type, and its inline `type` MAY be omitted; if written, it MUST equal the declared type. Declaring a value question is OPTIONAL — an undeclared placeholder behaves exactly as §10.7 defines, and for assembly it is an implicit value question of its effective type, with no prompt and no default
- **Decision questions** — `boolean`, `choice` — are used only by conditions (§15.3) and `{{choose:}}` (§15.5). They MUST be declared before they can be used, because both constructs depend on the set of possible answers. A `{{placeholder:}}` MUST NOT use a decision question's id

All occurrences of a placeholder id that fix a `currency` or `unit` fix the same one (§10.7), so an answer can always satisfy them.

Question ids share the placeholder namespace (§5.6).

### 15.3 Conditions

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

- Each attribute appears at most once in a marker; writing `#id` first is RECOMMENDED. A marker that repeats an attribute, or that carries `#id` where no anchor is allowed (in the preamble, §4.4, or after an `{{include:}}`, §12.2), is not a marker: it is literal text and draws `anchor-misplaced` (§16.2), or `condition-invalid` instead when it holds `when=`
- A unit has at most one marker. A marker is likewise literal text, with the same diagnostics, when only spaces, tabs, or a line break separate it from marker syntax before it, or when it has no text before it in its heading, paragraph, or list item. In `The fee is fixed. {#fee} {when=fixed}`, neither part is a marker; write `{#fee when=fixed}`
- A condition that does not take effect is an Error (`condition-invalid`, §16.12), not a Warning: the text would be present for every answer, with `{when=...}` printed in it. This covers marker syntax holding `when=` that is not a marker under the rules above, that stands outside the positions listed below, or that belongs to a list item beginning on the same line as the item around it (`- - text`). It also covers a condition on a paragraph or list item that would begin with a link reference definition (§8.7) once its `when=` is deleted (§15.7.2 step 3), as `[Note]: TBC {when=draft}` would; write `\[`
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

The identifier MUST be a declared decision question (§15.2). The `:v` form MUST be used with a `choice` question and `v` MUST be one of its declared value ids; the bare form MUST be used with a `boolean` question.

**Conditional units.** A condition MAY appear in these positions only:

| Unit | Marker position | Included or removed together |
|---|---|---|
| Section | After the heading text (§5.2) | The heading and the whole section — all content and subsections up to the next heading of the same or a higher level in the same file, or the end of that file (see Presence below) |
| List item | End of the item's first paragraph (§5.7), also in the preamble | The item, including its nested blocks |
| Paragraph | End of a top-level paragraph (§5.7) or a preamble paragraph | The paragraph |
| Include | End of the paragraph of an `{{include:}}` (§12.2) | The whole included fragment |
| Attachment | A `when` field on the entry in `attachments` (§3.9), holding a condition as a YAML string — quoted when it begins with `!`, which YAML otherwise reads as a tag: `when: "!schedule"` | The attachment |

In the preamble (§4.4) and on an `{{include:}}`, the marker holds only `when=`, without `#id`. A marker holding `when=` in any other position is not a condition; it is literal text and an Error (`condition-invalid`, §16.12).

**Presence.** The **presence condition** of a unit is the set of conditions that must all be true for it to appear in an assembled document: its own condition, if any, together with the conditions of every unit enclosing it **in the file where it is written** — its ancestor sections and the list items it is nested in — and, for content of an include fragment, the presence condition of the paragraph holding its `{{include:}}` directive, or, for content of an attachment file, the attachment's condition. For this purpose a section extends to the next heading of the same or a higher level in its own file, or to the end of that file, and an `{{include:}}` paragraph counts as one paragraph of the including file, whatever its fragment contains. A unit with an empty presence condition is always present. Directives and definitions are present when the unit containing them is present.

**Includes and attachment files in a template.** A template keeps includes and attachment files simple, so that every fragment and every LegalDown attachment file has exactly one place and one presence condition:

- `{{include:}}` MAY appear only in the template's own body — not inside an include fragment or a LegalDown attachment file
- Each fragment file MUST be included at most once
- Each LegalDown attachment file MUST be declared by at most one `attachments` entry, and MUST NOT also be included as a fragment
- A fragment MAY contain placeholders and `{{choose:}}` directives, but MUST NOT contain conditions or drafting notes, and every heading in it MUST carry an explicit identifier (§5.2), so that assembly never has to change a fragment's structure or headings

To make a fragment conditional, put the condition on its `{{include:}}` paragraph, or on a section that contains that paragraph; to make an attachment conditional, use its `when` field. Violations are reported as `template-fragment-invalid` (§16.12).

**Heading hierarchy.** Because a conditional section always takes its subsections with it — and, measured in its own file, any `{{include:}}` paragraph it contains — removing any combination of conditional sections, items, and paragraphs never breaks §4.1: the heading that follows a removed section is at the same level as the removed heading or higher, so it cannot skip a level relative to the heading before. The heading hierarchy therefore needs to be validated only once, on the template. Conditional includes are the one exception, because a fragment's headings need not form whole sections: the combined document MUST satisfy §4.1 under every combination of answers to the questions named in the presence conditions of `{{include:}}` paragraphs — checked, as in §15.4, by trying each such combination and, for each, removing every unit whose presence condition that combination makes false (includes, and the sections, items, and paragraphs around them) before checking — which `heading-skip` (§16.2) reports.

### 15.4 Alternatives and Reference Safety

**Mutual exclusion.** A presence condition is **satisfiable** if some combination of answers makes all its conditions true. This is decided per question: the conditions on a boolean question are satisfiable unless they include both `q` and `!q`; the conditions on a choice question are satisfiable if at least one declared value satisfies all of them. Two units are **mutually exclusive** when the union of their presence conditions is not satisfiable. Defaults (§15.2) play no part: any answer is possible.

**Alternatives.** Every uniqueness requirement of this specification — section identifiers and item/paragraph anchors (§5.2, §5.4, §5.7), attachment ids (§3.9), definition identifiers (§7.2), and the collision handling of auto-generated identifiers (§5.5, §7.2) — applies only between declarations that are **not** mutually exclusive. Mutually exclusive declarations MAY share an identifier; they are **alternatives**, and a reference to the shared identifier resolves to whichever alternative is present after assembly:

```markdown
# Dispute Resolution {#disputes when=forum:courts}

Disputes are resolved exclusively by the courts of {{placeholder: forum-city}}.

# Dispute Resolution {#disputes when=forum:arbitration}

Disputes are finally settled under the ICC Rules by a sole arbitrator seated in
{{placeholder: forum-city}}.
```

**Reference safety.** Every `{{ref:}}`, `{{term:}}`, and `{{attach:}}` MUST resolve in every assembled document in which it is present. References inside drafting notes are exempt: assembly removes every note, so they never appear in an assembled document (they are still checked against the template as written, §15.6). Validators check this as follows: for a reference with presence condition *P* whose identifier is declared by units with presence conditions *T₁ … Tₙ*, every combination of values of the questions mentioned in *P* and *T₁ … Tₙ* that makes *P* true MUST make at least one *Tᵢ* true. The number of combinations is finite and usually small, because each question has two values or a short list of choices. An implementation MAY limit how many combinations it tries for one reference, or for the includes of one document (§15.3), but MUST NOT set the limit below 4,096. A check that would exceed the limit is not performed, which `check-not-performed` reports (§16.9). In the example above, an unconditional `{{ref: disputes}}` is safe, because `forum` has exactly the two values `courts` and `arbitration`.

### 15.5 Inline Choices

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

- The positional value MUST be the id of a declared decision question (§15.2)
- Neither `{{choose:}}` nor `{{placeholder:}}` may appear inside the quoted term that a `{{def:}}` defines (§7.2): the term — and any identifier derived from it — must be the same in every assembled document (`def-term-variable`)
- For a `choice` question, the named parameters are its value ids; for a `boolean` question, they are `true` and `false`
- The directive MUST list **every** possible answer exactly once, and MUST NOT list any other parameter — for `{{choose:}}`, an undefined parameter is an Error (`choose-invalid`) rather than the general Warning of §11.2. An empty value (`""`) produces no text; §15.7.3 limits where such a choice may stand. Because every answer must be listed, adding a value to a `choice` question makes each `{{choose:}}` that does not cover it invalid, so no phrase can go missing unnoticed
- Values are plain text, in the document's `language`, and follow §11.3 — quote them when they contain a comma. They are inserted as literal text, so Markdown characters in a value render as written (§15.7.3), and they cannot hold directives: a `{{` inside a value is literal text and draws `brace-stray` (§16.2). A variant that needs a defined term, a reference, or a blank is written as a conditional unit instead (§15.3–§15.4)
- `{{choose:}}` is recognized wherever directives are recognized in body text (§11.4). It MUST NOT appear in frontmatter, where it is reported as `choose-invalid`, or in headings (§4.2)

Use a condition when a whole unit appears or disappears, and `{{choose:}}` when only words change.

### 15.6 Drafting Notes

A **drafting note** is guidance for the person using a template — when to use a clause, what may be negotiated, what must never change. It is written as a block quote whose first line is exactly `[!DRAFTING]` (letters in any case, as in GitHub-flavoured Markdown alerts):

```markdown
# Non-Solicitation {#non-solicit when=non-solicit}

> [!DRAFTING]
> Twelve months is the firm's standard. Do not extend beyond twenty-four months without
> partner approval.

For {{duration: 12, unit=MO}} after the engagement ends, neither party shall solicit ...
```

**Rules:**

- A drafting note is written in the document's `language` and MAY contain several paragraphs and inline formatting. Its extent is its block quote as CommonMark parses it
- A drafting note MUST stand at the top level of its file, not inside a list item or another block quote, and every line of it MUST begin with `>` (after at most three spaces). CommonMark also adds a line without `>` to a block quote when it directly follows the quote's paragraph text ("lazy continuation"), so a clause written there would become part of the note and be deleted with it. Either violation is an Error (`drafting-note-invalid`). Leave a blank line after a note; a note about a list item is written before the list
- A block quote that follows a drafting note, such as a recital, MUST be separated from it by an empty line without `>`. With a line holding only `>` between them, CommonMark reads one block quote, so the recital is part of the note and is deleted with it. No validator can detect this, because a note may have several paragraphs
- A block quote whose first line looks like an alert marker — `[!` followed by letters and `]` — but is not `[!DRAFTING]` is an ordinary quote; validators MUST emit a Warning (`drafting-note-unrecognized`), since a mistyped marker would otherwise leak guidance into the finished document
- Drafting notes MAY appear in templates and drafts — in a template, not inside an include fragment (§15.3). Assembly removes them first, before resolving anything else (§15.7.2); the final check rejects any that remain (§15.9)
- Directives inside a drafting note are recognized and validated, so that a `{{ref:}}` in a note cannot go stale unnoticed. A `{{def:}}` MUST NOT appear inside a drafting note, because assembly would remove the definition
- Drafting notes are not conditional units, carry no anchors, and are never numbered
- `[!DRAFTING]` is a fixed keyword, like a directive name, and is never rendered as written: renderers label the note using text from the style template (§13.7), so the label follows the document's language

HTML comments (§8.6) keep their role: notes to whoever edits the source, never rendered. Drafting notes address whoever uses the template, and are rendered while it is in use. The `[!DRAFTING]` form follows the alert syntax of GitHub-flavoured Markdown, so ordinary Markdown viewers display a drafting note as a quote.

### 15.7 Assembly

**Assembly** transforms a template and an **answers set** into a LegalDown document with no template constructs. A draft — a document holding placeholders but no `questions`, conditions, or `{{choose:}}` — is filled by the same procedure: every step applies, and those with nothing to act on change nothing (so a draft's drafting notes are removed and its blank lines collapsed, exactly as for a template). It is a source-to-source transformation: its output is ordinary LegalDown, which can be validated, diffed, negotiated, and rendered like any other document. Assembly is a named capability (§17.6).

#### 15.7.1 Answers Set

An answers set is a YAML or JSON map from question id to answer. It is read like the content of frontmatter (§3.1), and a first line `---` and a last line `---` or `...` are ignored: values are used as written, a question without a value has no answer, and tags, anchors, aliases, and repeated keys are not allowed. JSON is read in the same way, so that the number `48000.00` keeps its zeros. A file that breaks these rules is an Error (`answer-invalid`, §16.12), and nothing is assembled.

```yaml
fee: "48000.00"
non-solicit: true
forum: arbitration
forum-city: Vienna
effective-date: 2026-10-01
```

| Type | Answer |
|---|---|
| `text` | A non-empty string without line breaks or other control characters except tabs, and without leading or trailing whitespace (as defined in §15.7.3) |
| `date` | An ISO 8601 calendar date (`YYYY-MM-DD`) |
| `money` | A map `{amount, currency}` — `amount` in §10.3 format, `currency` an ISO 4217 code — or the `amount` alone when every placeholder for the question fixes the same `currency` |
| `duration` | A map `{value, unit}` — `value` per §10.5, `unit` per §10.5 — or the `value` alone when every placeholder for the question fixes the same `unit` |
| `boolean` | `true` or `false`, in lower case |
| `choice` | One of the question's declared value ids |

A `default` in a question declaration takes the same form. Answers keyed by an id that is neither a declared question nor a placeholder id in the template, its include fragments, or its attachment files are reported (`answer-unknown`, §16.12) and ignored. One answers set serves every language version of a template (§14). A `text` answer is inserted as given into each of them, so it suits names, addresses, and numbers, and not text that has to be translated.

#### 15.7.2 Procedure

An implementation MUST refuse to assemble a template that has Errors (§16). Given a template with no Errors and an answers set, it MUST produce its output by applying the following steps to the template and, with the same answers set, to each of its include fragments (§12.2) and LegalDown attachment files (§12.4). Steps 2–6 work file by file, using the extents and presence conditions of §15.3; only step 7 looks at the combined document. Each fragment whose `{{include:}}` paragraph remains after step 2, and each LegalDown attachment file whose entry remains, is written to an output file at the same relative path; the others produce no output, and where the output is written is implementation-defined. Non-LegalDown attachment files (§3.9) are not assembly output: they are referenced unchanged. Output keeps the template's relative layout, so that every relative path in it — to non-LegalDown attachments, images, amended documents, and linked translations — resolves as it did from the template. An implementation MUST NOT write outside the output location: where a path such as `../shared/terms.lgd` would lead out of it, the implementation places the whole layout deeper inside, or refuses. An implementation that writes the output away from the template SHOULD place copies of those files at the same relative paths. A translation group (§14) is assembled together: every linked template, with the same answers set, into the same output location. Frontmatter steps apply to the template's frontmatter. Assembling a template that has include fragments, LegalDown attachment files, or `translations` (whose linked templates are assembled with it) reads other files and therefore needs Full (§17.4, §17.6).

Two terms are used below. A **blank line** is a line that is empty or holds only spaces and tabs. An **empty line** is one that holds nothing but its line ending. Assembly keeps a byte order mark and the ending of every line it keeps; a line it adds ends like the first line of the same file. A frontmatter **entry** is a line together with every following line that is blank, a YAML comment line (its first non-space character is `#`), or indented more deeply than it, excluding blank and comment lines at its end — for example, the `questions:` line with the whole map beneath it, or one `- id:` item of `attachments` with its fields. Frontmatter edits are made entry by entry, which is why §15.2 requires `questions` and `attachments` in YAML block style.

1. **Answers.** Every question — declared, or implicit (an undeclared placeholder, §15.2) — takes its answer from the answers set, or else from its declaration's `default`. All answers are validated before any output is produced. An answer of the wrong form for its question's type (§15.7.1), one that disagrees with a currency or unit fixed by a placeholder, or a `text` answer containing `{{` for a placeholder in frontmatter is an Error (`answer-invalid`). A decision question is **needed** when a condition or `{{choose:}}` that uses it lies in a unit whose enclosing conditions are all true and outside any drafting note — so a question asked only inside an absent section, or only inside a drafting note, needs no answer; a needed decision question with neither an answer nor a `default` is an Error (`answer-missing`). Either Error stops assembly.
2. **Removal.** Delete every drafting note — its whole extent (§15.6). Then evaluate the presence condition of every conditional unit and remove each unit that is absent, with everything it contains. A removed unit's lines run from its first line through its last non-blank line; for a section, through the last non-blank line before the next heading of the same or a higher level in the same file, or the end of that file. What is left in their place is stated below. A removed `{{include:}}` paragraph is removed like any paragraph, and its fragment produces no output. A removed attachment's entry is deleted from `attachments`; if no attachment remains, the `attachments` entry itself is deleted.

   A **run** is a longest sequence of deleted drafting notes and removed units with nothing but blank lines between them; those blank lines are deleted with it. Let *A* be the last non-blank line before the run and *B* the first non-blank line after it, both read as they stand in the template. The first case that applies decides what takes the place of the run:

   - **Nothing**, where *B* begins an item of a list that *A* belongs to, directly or through a nested list
   - **A separator**, where *B* could otherwise become part of what stands before the run: *A* belongs to an indented code block, or to a list that *B* does not belong to; and *B* begins with a space, a tab, or one of the two list-item patterns of §15.7.3. An empty line, the line `<!-- -->`, and an empty line are inserted. The comment is indented like the first line of the least indented note or unit in the run (in columns, as CommonMark counts them), with spaces. It is not rendered (§8.6), and it keeps two lists apart, so that the items of the second are not numbered on from the first
   - **One empty line**, in every other case. Without it, a `---` that follows a removed item could turn the text before the item into a heading

   When some but not all items of an ordered list are removed, the remaining items are renumbered in source: the first remaining item is given the number of the first item of the list, with the digits written in the template, the second remaining item that of the second item, and so on. A list numbered 1, 2, 3 that loses its first item becomes 1, 2; a list numbered 1, 1, 1 becomes 1, 1. A number with fewer digits than the one it replaces is filled with leading zeros to the same width (`10.` becomes `09.`), so that the item's content keeps its column; where the number would have more digits, the item keeps its own. Without this step, a list could begin with `2.` or skip a number, and draw `list-suspicious` (§8.2). Each nested list is treated separately.
3. **Markers.** In every remaining marker, delete the `when=` attribute together with the whitespace that separated it from the other attribute. A marker left empty (`{}`) is deleted together with the spaces and tabs between it and the text before it; at the start of a line, the indentation stays. If that leaves the line blank or holding only comments, an active `\` that ends the line before it is deleted, and so is the line itself if it is blank; otherwise its start is checked as in §15.7.3 (**Line starts**). On every remaining attachment, delete its `when` entry.
4. **Choices.** Replace each remaining `{{choose:}}` with the phrase listed for the answer, escaped as in §15.7.3.
5. **Blanks.** Replace each remaining `{{placeholder:}}` whose question has an answer (step 1):
   - in the body — `text` by the answer, escaped as in §15.7.3; `date` by `{{date: YYYY-MM-DD}}`; `money` by `{{money: AMOUNT, currency=CODE}}`; `duration` by `{{duration: VALUE, unit=UNIT}}`, taking the currency or unit from the placeholder's parameter or else from the answer. A `note` parameter on the placeholder is appended to the new directive: `, ` and the parameter as written, from `note` to the end of its value; on a `text` placeholder it is dropped
   - in frontmatter — the directive text inside the quoted scalar is replaced by the answer as plain text: `text` as written; `date` as `YYYY-MM-DD`; `money` as `AMOUNT CODE`; `duration` as `VALUE UNIT`. The result is escaped for the enclosing YAML scalar: in a double-quoted scalar, `\` and `"` become `\\` and `\"`; in a single-quoted scalar, `'` becomes `''`

   Placeholders without an answer stay, and the output is a draft (§15.1); because step 6 deletes `questions`, each one whose type came from its declaration gets that type written inline — `, type=TYPE` inserted directly after its id, unless a `type` is already written — so that it keeps its type, and with it any `currency` or `unit` parameter, in the draft. A body line that held a `{{choose:}}` before step 4 and, after steps 4 and 5, holds nothing but `>` markers, spaces, and tabs is deleted — for example a `{{choose:}}` on its own line whose phrase is `""`. Every other blank line is left to step 8.
6. **Questions.** Delete the `questions` entry.
7. **Identifiers.** Section identifiers do not change during assembly. Compute the auto-generated identifier (§5.3, §5.5) of every heading over the combined document produced by step 6 — the body with every remaining fragment spliced in at its directive, followed by the remaining LegalDown attachment files in declared order — before any change in this step; then, for every heading without an explicit identifier whose computed identifier differs from the one it had in the template's combined document, append ` {#id}` with the template's identifier to the line on which the heading's text ends, after deleting a closing sequence of `#` with the spaces and tabs before it. An identifier written this way can change those of other headings (§5.5), so repeat the computation and the additions until every heading has the identifier it had in the template. Fragment headings always carry explicit identifiers (§15.3), so only headings in the template and its attachment files change.
8. **Blank lines.** In each output file, outside fenced and indented code blocks, replace each longest sequence of blank lines in the body with a single empty line that has the line ending of the first of them, and end the file with exactly one line break. An output file left with no non-blank line is written as an empty file (zero bytes).
9. **Output check.** Validate the assembled document, with every output file, at the conformance level the implementation claims (§17), without the final option (§15.9), and report the diagnostics under their normal rule ids. Files that assembly leaves unchanged, such as non-LegalDown attachments and images, are resolved from the template's location. If the output has an Error, assembly has failed: the implementation MUST report the failure and MUST NOT present the output as an assembled document. It MAY make the output available for diagnosis, clearly marked as failed. For a translation group, an Error in one language version fails the whole group. This step changes nothing in the output.

No other byte of the template changes. Two conforming implementations therefore produce byte-identical output from the same template and answers set.

#### 15.7.3 Escaping Inserted Text

In this section, an **insertion** is a `{{choose:}}`, or a `{{placeholder:}}` whose effective type is `text`, in the body of any document holding placeholders: a template, its include fragments and LegalDown attachment files, or a draft. Placeholders of other types are replaced by directives, which cannot combine with the text around them. An insertion **can be empty** when it is a `{{choose:}}` that lists a phrase that is empty or holds only spaces and tabs. A character of the template text is **active** unless it is part of a backslash escape, a directive, or a complete code span, autolink, HTML tag, or comment, or of a complete link or image from its `](` to its closing `)`. **Whitespace** is a space, a tab, a line ending, or any other character of Unicode category Zs, such as the no-break space U+00A0.

**Where an insertion may stand.** Escaping works on the inserted text alone, so a template must keep every insertion apart from Markdown that it could complete, break, or create. Ordinary punctuation does no harm: `„{{placeholder: name}}“`, `{{placeholder: rate}}%`, and `[{{placeholder: city}}]` are all permitted. Each insertion MUST satisfy all of the following; a violation is an Error (`insertion-boundary`, §16.12):

- **Neighbors.** The character directly before it is not an active `]`, and the character directly after it is not an active `[` or `|`, nor any `` ` ``, even one that begins a complete code span: with an empty phrase between them, two code spans would become one
- **Emphasis.** It touches an active `*` or `_` only where it begins or ends an emphasis, as in `**{{placeholder: name}}**` or `**No. {{placeholder: number}}**`. The emphasis is a longest run of `*` or of `_`, text, and the same run again, with no other active `*`, `_`, `[`, or `]` between the two runs and no whitespace directly inside them. The insertion stands directly after the first run, directly before the second, or both. After the second run stands whitespace, a punctuation mark (Unicode category P), or the end of the line or table cell. Before the first stands whitespace or the start of the line or table cell; or a punctuation mark, as in `„**{{placeholder: name}}**“`, if every active `*` and `_` before it in the paragraph or table cell is read by CommonMark as part of an emphasis that is closed before it. An insertion that touches a run cannot be empty, and none of its phrases begins or ends with whitespace
- **Nothing unfinished before it.** No active `{`, `` ` ``, or `](` stands before it in its paragraph or table cell, and no active `<` that is directly followed by anything other than a space, a tab, or the end of the line. Nor does it directly follow an active `&`, or an active `&` and then only ASCII letters, digits, and `#`, as in `AT&{{placeholder: x}}`. An answer could otherwise finish the construct and hide or change text: in `<b {{placeholder: x}} >`, the answer `y` would create an HTML tag. Where the character is text, write it with a backslash
- **Not where a link reference definition could form.** It does not lie in a paragraph that begins with a bracketed label and a colon (`[label]:`) once every insertion in the paragraph, and any space, tab, or line break then left at its start, is taken out. The label begins with an unescaped `[` and ends at the next unescaped `]`, with no other unescaped `[` between them. An answer there, or an empty phrase, could complete a definition, which is an Error and is not rendered (§8.7). Where the bracket is text, write `\[`
- **Table rows.** A table row that holds an insertion begins and ends with an unescaped `|`; spaces and tabs may surround the row. A line that holds a `|` counts as a table row when the next line holds a `-` and consists only of `|`, `-`, `:`, spaces, and tabs
- **Lines that can become empty.** A line whose content holds nothing but insertions that can be empty, spaces, and tabs, with or without a marker (§5.7, §15.3), carries no marker and is not the first line of its paragraph. The line before it does not end with an active `\`, and the next line of the paragraph does not consist only of `|`, `-`, `:`, spaces, and tabs. If the content of any other line would begin with an unescaped `<` once the insertions that can be empty, and the spaces and tabs then left at its start, are taken out, the line holds no such insertion. At the end of a line, an insertion that can be empty does not follow an active `\`, even with spaces, tabs, or other such insertions between them. To make a whole paragraph or list item optional, use a condition (§15.3)

An insertion is not recognized inside a link or image destination, a title, or an autolink (§11.4), so it could never be filled. A `{{choose:}}`, or a `{{placeholder:}}` of any type, that is written there is an `insertion-boundary` Error as well.

**Escaping.** Text answers and `{{choose:}}` phrases are literal text, and assembly MUST insert them so that the assembled document renders them exactly as written. The assembler inserts a backslash (§11.4, CommonMark backslash escapes):

- before every `\`, `` ` ``, `*`, `_`, `[`, `]`, `<`, `|`, and `{` in the inserted text — so that no emphasis, link, code, table cell, directive (`{{`), anchor (`{#`), or condition (`{when=`) can form
- before every `&` in the inserted text, unless a space, a tab, or the end of the line follows it in the output — so that no character reference can form, even with template text or a later answer that follows

**Starts and ends of lines.** The content of a line that holds an insertion begins and ends with exactly the spaces and tabs with which the content of the template line begins and ends: any others at its start or end, whether they come from the inserted text or are left around an empty insertion, are removed. (The content of a line is what follows its list-item and block-quote markers.) A hard line break that the template line ends with is therefore kept, and none can form by accident.

**Line starts.** The assembler then compares the content of the filled line, without the spaces and tabs at its start and end, with the content of the template line taken the same way. If the filled content begins with one of the patterns below and the template content begins with none, the assembler inserts one backslash: before the `.` or `)` for the ordered-list pattern, and before the first character for every other. The comparison looks at the line alone, not at whether the construct could begin there, so `31. 12. 2026` at the start of a line always becomes `31\. 12. 2026`, which renders the same. Table rows are exempt.

| Pattern | Would begin |
|---|---|
| One to six `#`, then a space, a tab, or the end | An ATX heading |
| `>` | A block quote |
| `-`, `+`, or `*`, then a space, a tab, or the end | A list item |
| One to nine ASCII digits, `.` or `)`, then a space, a tab, or the end | An ordered-list item |
| `` ``` `` or `~~~` | A code fence |
| Three or more of the same character `-`, `*`, or `_`, with any spaces and tabs between them, and nothing else | A thematic break |
| Only `=` | A setext heading underline |
| Only `-`, `:`, `\|`, spaces, and tabs, with at least one `-` | A setext heading underline or a table |
| `[!`, one or more ASCII letters, `]`, and nothing else | A drafting note (§15.6) |

No other character is escaped, so ordinary legal text — names, addresses, `s.r.o.`, `Smith & Co.` — is inserted unchanged.

#### 15.7.4 The Assembly Guarantee (Non-Normative)

If a template has no Errors at a given conformance level, every document assembled from it has no Errors at that level — read where the files it references resolve at the same relative paths as they did from the template (§15.7.2). The guarantee covers the Errors of §16 that depend on the document alone, provided that every check on the template was performed (§17.5). It does not cover the final option (§15.9), checks an implementation adds, or anything that depends on the style template (§13.7), which can change after assembly.

| Could fail after assembly | Prevented by |
|---|---|
| Skipped heading levels (§4.1) | Conditional sections always take their subsections with them; conditional includes are checked under every combination of answers that decides them (§15.3) |
| Broken `{{ref:}}`, `{{term:}}`, `{{attach:}}` | Reference safety (§15.4) |
| Duplicate identifiers | Uniqueness between non-exclusive declarations (§15.4) |
| Changed auto-generated identifiers | Identifier preservation (§15.7.2 step 7) |
| Text joined with its neighbors by a removal, such as a heading formed by a following `---` | What takes the place of a removed unit (§15.7.2 step 2) |
| Invalid dates, amounts, durations | Answer validation (§15.7.2 step 1) |
| A missing phrase | `{{choose:}}` lists every answer (§15.5) |
| Inserted text read as Markdown or directives | Escaping and insertion boundaries (§15.7.3) |
| A defined term or its identifier changed by an answer | `def-term-variable` (§15.5) |

The output check (§15.7.2 step 9) is the safety net behind this guarantee. If it finds an Error, the implementation has a defect or this specification has a gap, and the case should be reported to its maintainers. It cannot find a fault that is not an Error in the output, such as text that became a heading by accident; preventing those is the task of the rules above.

Warnings may still appear — for example `def-unreferenced` when a term was used only in a removed section — because a Warning asks for review rather than signalling a broken document.

### 15.8 Rendering Templates

A renderer asked to render a template **with** an answers set assembles it first (§15.7), including the output check (§15.7.2 step 9), and renders the result. If the assembly fails, it reports the failure and does not render the output as a document. A renderer asked to render a template **without** answers produces a template view, in which:

- Every conditional unit MUST be marked visibly, together with its condition. The label and layout are implementation-defined and SHOULD come from the style template (§13.7) rather than fixed text, so that they follow the document's language
- Every `{{choose:}}` MUST show all of its phrases, in the order written. The RECOMMENDED form uses symbols only: `[a competent court / a competent court or an emergency arbitrator]`
- Drafting notes SHOULD be rendered in a visually distinct style (§15.6)
- Placeholders render as defined in §13.5; renderers MAY display the question's `prompt`
- Numbering is implementation-defined; alternatives that share an identifier SHOULD share a number
- A `{{choose:}}` that is not malformed (§11.4) but violates §15.5 renders as `[INVALID CHOICE: question-id]`, or `[INVALID CHOICE]` when the question id cannot be determined, and the validation Error is reported

A renderer MUST NOT resolve conditions or `{{choose:}}` without an answers set, and MUST NOT silently omit conditional content (§17.5).

### 15.9 The Final Check

A document still holding a blank or a drafting note is valid LegalDown, yet not fit for signature. Validators and renderers SHOULD offer a **final** option — for example a command-line flag or a render-job setting — under which the following checks apply to the whole document, with its include fragments and LegalDown attachment files, in addition to all others:

- no `{{placeholder:}}` remains, in the body or in frontmatter (`placeholder-unfilled`)
- no template construct remains — a `questions` key, a `when=` condition, a `{{choose:}}` directive, or a drafting note (`template-construct-present`)

Both are Errors under the final option and are not reported without it (§16.12). A document with an unread include fragment or LegalDown attachment file (§17.5) cannot pass the final check, since the file may hold a blank. Neither can an amendment with a `{{term:}}` that only an unread earlier document, or an unread fragment or attachment of one, may define (§7.5). Under the final option, `check-not-performed` is an Error for both (§16.9), and a renderer MUST refuse to render. Attachments of other formats, such as PDF, are not searched for blanks. Whether a document is final is a property of the render or validation job, not of the document, so no frontmatter field declares it.

---

## 16. Validation

### 16.1 Validation Levels and Rule Identifiers

Validators MUST categorize issues at three levels:

- **Error** — Prevents rendering or indicates broken document (MUST be reported)
- **Warning** — Potential issue that should be reviewed (MUST be reported by default; a user MAY turn off or filter a Warning)
- **Info** — Suggestion for improvement (MAY be reported)

**Rule identifiers.** Every check in §16.2–§16.12 carries a **rule id** — a stable, lowercase identifier in the same format as every other LegalDown identifier, `[a-z][a-z0-9-]*` (§5.2). Rule ids identify a check independently of where it sits in this document, so that section renumbering never invalidates a reference to a rule.

- Implementations SHOULD include the rule id in their diagnostic output (§16.9), enabling users to suppress, escalate, or filter a specific check consistently across tools
- Rule ids are **stable**: once assigned, an id is not renamed or reused for a different check. A check that is removed retires its id permanently
- This specification defines the meaning, severity, and conformance level of each rule, but **not** the wording of any diagnostic message — message text is an implementation concern
- Implementations MAY define additional checks of their own. Ids for such checks MUST be namespaced with a prefix ending in a hyphen (for example `acme-house-style`) to avoid collision with ids this specification may assign later

### 16.2 Structure Validation

| ID | Check | Level |
|---|---|---|
| `heading-skip` | The first heading is level 1, and heading levels do not skip (§4.1). This applies to the document after inclusion (§12.2), and in a template under every combination of answers that decides which conditional includes are present, with every unit that combination makes absent removed (§15.3). In an attachment file, the title counts as level 1 (§12.4) | Error |
| `heading-not-plain` | Heading text holds no directive and no Markdown formatting (§4.2) | Error |
| `heading-depth` | Heading depth does not exceed level 5 | Error |
| `anchor-duplicate` | Explicit anchors (section identifiers, item and paragraph anchors) are unique within the combined document: the main file, its include fragments, and its LegalDown attachment files (alternatives in a template excepted, §15.4). Reported at the later one in document order (§5.5) | Error |
| `anchor-misplaced` | `{#id}`-like marker outside an anchor position, after another marker, or without text before it (one that holds `when=` is `condition-invalid`, §16.12) (likely misplaced anchor, §5.7; not raised in the contexts of §11.4 where markers are not recognized) | Warning |
| `anchor-autogen-collision` | Auto-generated section identifiers would collide (implementations append numeric suffixes) | Warning |
| `anchor-lossy-slug` | Auto-generated identifier lost non-transliterable letters or digits (§5.3 — explicit identifier recommended) | Warning |
| `anchor-format` | Section identifiers, item and paragraph anchors, definition identifiers, and attachment ids follow the identifier format (§5.2) | Error |
| `heading-hardcoded-number` | Headings do not contain hardcoded numbering | Warning |
| `directive-malformed` | Directives follow the grammar and the rules on positional values of §11.2, including quoted-value termination and escapes (§11.3); others render as `[INVALID DIRECTIVE: name]` (§11.4) | Error |
| `directive-duplicate-param` | No directive contains the same named parameter more than once; such a directive renders as `[INVALID DIRECTIVE: name]` (§11.4) | Error |
| `directive-unknown` | Directive name is defined by this specification (unknown names render as `[UNKNOWN DIRECTIVE: name]`; Warning instead under §11.5's permissive mode or a newer declared `legaldown` version) | Error |
| `directive-unknown-param` | Named parameter not defined for the directive (ignored for rendering) | Warning |
| `brace-stray` | Unescaped `{{` in body or heading text that is not followed by a directive name and `:`, or a directive in an autolink or a link or image destination or title, where it is not recognized (§11.4) | Warning |
| `value-curly-quote` | Unquoted directive value begins with a typographic quotation mark (possible auto-curled quote) | Warning |
| `path-not-relative` | File-reference paths are relative, and carry no URI scheme, drive letter, or backslash (§2.3) | Error |
| `path-outside-root` | File-reference paths resolve within the document root, when one is configured; where a file is read or looked for, also after symbolic links are followed (§2.3) | Error |
| `image-file-missing` | The file of every image exists (§8.7; Full level, §17.4) | Error |
| `comment-malformed` | Every comment is closed, and an HTML block that begins with `<!--` holds only comments and whitespace (§8.6) | Error |
| `list-suspicious` | No list outside block quotes looks accidental: it does not directly follow paragraph text, no text line is joined to an item without indentation, a list that is not inside an item has more than one item, an ordered list is numbered 1, 2, 3, … or all 1, and no item begins with another list or contains a heading (§8.2) | Warning |
| `link-address-invalid` | The address of every link begins with `https:`, `http:`, `mailto:`, or `tel:`, or is the e-mail address of an autolink (§8.7) | Warning |
| `link-definition` | No link reference definition (`[label]: destination`) is present (§8.7) | Error |
| `table-excess-cells` | No table row has more cells than the header row (§9.1) | Error |
| `raw-html` | Raw HTML other than comments present (§8.7) | Warning |

### 16.3 Reference Validation

| ID | Check | Level |
|---|---|---|
| `ref-broken` | Every `{{ref: id}}` names a section, item, or paragraph anchor that exists; an attachment id is reported by `ref-targets-attachment` only | Error |
| `ref-targets-attachment` | `{{ref: id}}` targets an attachment id — attachments are referenced with `{{attach:}}` (§5.6) | Error |
| `ref-not-enumerated` | `{{ref: id}}` targets a paragraph that the active style template does not number (§13.3; depends on the style template, so it is evaluated from the Rendering level, §17.3) | Error |
| `ref-ambiguous` | The rendered designation of a `{{ref: id}}` is also that of another section, numbered paragraph, or list item (§13.3; depends on the style template, so it is evaluated from the Rendering level, §17.3). In a template, it is checked after assembly | Warning |
| `term-undefined` | All `{{term: id}}` point to definitions declared in the document or, in an amendment, imported from an earlier document (§7.5) | Error |
| `definition-circular` | Circular definitions detected (scoped to each definition's containing paragraph, see §7.2) | Warning |
| `definition-used-before-declaration` | Definitions used before declaration | Info |

### 16.4 Definition Validation

| ID | Check | Level |
|---|---|---|
| `def-duplicate-id` | All identifiers written in `{{def: id}}` are unique among definitions (§5.6; alternatives in a template excepted, §15.4) | Error |
| `def-no-quoted-span` | `{{def:}}` is immediately preceded by a recognized quoted span | Error |
| `def-autogen-collision` | An automatic definition identifier (omitted id) equals the identifier of another definition, automatic or written (alternatives in a template excepted, §15.4) | Error |
| `def-lossy-slug` | Auto-derived definition identifier lost non-transliterable letters or digits (§5.3 — explicit id recommended) | Warning |
| `def-emphasis` | No emphasis markers (`*`, `_`, `**`, `__`) stand inside or around the quotation marks of a defined term (§7.2) | Warning |
| `def-single-quote-ambiguous` | No term in single marks holds `‘` or `’`, which may be an apostrophe or a mark of its own (§7.2) | Warning |
| `def-unreferenced` | Declared definitions never referenced with `{{term:}}` (may yield false positives when §7.4 automatic term recognition is enabled) | Warning |

### 16.5 Field Spec Validation

| ID | Check | Level |
|---|---|---|
| `date-invalid` | `{{date:}}` value is valid ISO 8601 date | Error |
| `money-invalid-amount` | `{{money:}}` amount is a valid, non-negative numeric value | Error |
| `money-unknown-currency` | `{{money:}}` `currency` parameter is a recognized ISO 4217 code | Warning |
| `money-missing-currency` | `{{money:}}` has a `currency` parameter | Warning |
| `party-name-malformed` | `{{party:}}` `party-name` value is non-empty and matches identifier format | Error |
| `party-unknown` | `{{party:}}` `party-name` references a party declared in frontmatter `sides[].parties[]` | Error |
| `side-name-malformed` | `{{side:}}` `side-name` value is non-empty and matches identifier format | Error |
| `side-unknown` | `{{side:}}` `side-name` references a side declared in frontmatter `sides[]` | Error |
| `duration-invalid-value` | `{{duration:}}` value is a positive numeric value, and a whole number for the units `MO` and `Y` (§10.5) | Error |
| `duration-invalid-unit` | `{{duration:}}` `unit` parameter — and the `unit` parameter of a `type=duration` placeholder, when present — is one of `S`, `MIN`, `H`, `D`, `W`, `MO`, `Y` (bare `M` rejected with a `MIN`/`MO` hint) | Error |
| `field-type-key-format` | `field_types` keys follow the identifier format `[a-z][a-z0-9-]*` | Error |
| `field-type-key-reserved` | `field_types` keys do not collide with the reserved value-type names `date`, `money`, `duration`, `party`, `text` | Error |
| `field-type-missing` | `{{field:}}` `type` parameter is present and matches identifier format | Error |
| `field-type-undeclared` | `{{field:}}` uses a type declared in `field_types` when `field_types` is present | Warning |
| `placeholder-id-malformed` | `{{placeholder:}}` `placeholder-id` value is non-empty and matches identifier format | Error |
| `placeholder-type-invalid` | `{{placeholder:}}` `type` parameter, when present, is one of `text`, `date`, `money`, or `duration` | Error |
| `placeholder-type-inconsistent` | Repeated `{{placeholder:}}` occurrences with the same `placeholder-id` use the same effective `type`, and those that fix a `currency` or `unit` fix the same one (§10.7) | Error |
| `placeholder-unknown-currency` | `{{placeholder:}}` `currency` parameter for `type=money` is a recognized ISO 4217 code | Warning |
| `placeholder-in-structural-field` | `{{placeholder:}}` in frontmatter appears in an identifier or structural field (any side or party `name`, party `type`, `document_type`, `legaldown`, `sides`/`parties` structure, `questions`) or a format-checked field (file paths, attachment `id` and `when`, language codes, `field_types`), or in a value without quotation marks (§3.10) | Error |
| `note-invalid` | No `note` or `label` contains the beginning of a directive: `{{`, a name, and `:` (§11.3) | Error |

### 16.6 Document Metadata Validation

If `document_type` is omitted, validators MUST treat it as `contract` when applying the following checks:

| ID | Rule | `contract` | `unilateral_act` | `collective_act` |
|---|---|---|---|---|
| `sides-minimum` | Minimum number of sides | ≥ 2 | ≥ 1 | ≥ 1 |
| `issuer-side-required` | Side named `issuer` required | No | Yes | Yes |
| `document-type-invalid` | `document_type` is valid value | Error if not | Error if not | Error if not |

**Severities for the table above:** an invalid `document_type` value is always an **Error**. When `sides` is present, violations of the minimum-sides and `issuer`-side rows are **Errors**. They count the sides that are written, even one with a field missing (`metadata-field-missing`, below). When frontmatter is present but `sides` is absent, has no value, or is an empty list, those structural rows cannot be verified: validators MUST NOT report them as violated and MUST instead emit a single **Warning** stating that the `document_type` constraints cannot be verified without `sides` — keeping `sides` genuinely RECOMMENDED (§3.2) rather than effectively required. A document with no frontmatter at all draws only the no-frontmatter Warning (see the general metadata checks below), not this one.

The Warning raised when `sides` is absent has the rule id `sides-absent`.

**Side and party checks:**

| ID | Check | Level |
|---|---|---|
| `party-name-duplicate` | Every party `name` is unique across the entire document | Error |
| `side-name-duplicate` | Every side `name` is unique | Error |
| `side-party-name-format` | All side and party `name` values follow the identifier format `[a-z][a-z0-9-]*` (a lowercase ASCII letter followed by zero or more lowercase ASCII letters, digits, or hyphens) | Error |
| `party-type-invalid` | Every party `type` is `legal_entity` or `natural_person` | Error |

**General metadata checks:**

| ID | Check | Level |
|---|---|---|
| `frontmatter-invalid-yaml` | Frontmatter, when present, ends with `---` and is a YAML map as §3.1 describes, without repeated keys, tags, anchors, or aliases | Error |
| `metadata-form-invalid` | Every field defined in §3 has its form: text, list, or map (§3.1). The entries of `questions` are checked by `question-invalid` (§16.12) | Error |
| `frontmatter-absent` | Document includes frontmatter (§3.1) | Warning |
| `title-missing` | `title` is present and non-empty when frontmatter is present | Error |
| `metadata-field-missing` | Every side has `name` and `parties`, every party has `name`, `type`, and `legal_name`, and every attachment has `id` and `file`, none of them empty (§3.3, §3.4, §3.9) | Error |
| `metadata-date-invalid` | `effective_date` and `adoption_date`, when present, are valid dates in the form `YYYY-MM-DD` (§10.2) | Error |
| `date-of-birth-invalid` | Party `date_of_birth`, when present, is a valid date in the form `YYYY-MM-DD` (§10.2) | Error |
| `language-code-invalid` | `language`, `authoritative`, and `translations` keys, when present, are valid ISO 639-1 codes | Warning |
| `authoritative-not-declared` | `authoritative`, when present, equals the document `language` or a `translations` key | Warning |
| `legaldown-version-newer` | `legaldown`, when present, does not declare a version newer than the implementation supports | Warning |
| `supersedes-title-empty` | `supersedes.title` is non-empty when `supersedes` uses the object form | Error |
| `supersedes-file-missing` | `supersedes.file` path exists when specified (Full level, §17.4) | Error |
| `representative-name-empty` | Representative `name` is non-empty | Error |

A required field that is absent, has no value (§3.1), or holds only whitespace or an empty list or map is missing. Only the rule about missing or empty values reports it: `title-missing`, `metadata-field-missing`, or the rule named for the field, such as `representative-name-empty` or `attachment-title-empty` (§16.10). The rules about format, uniqueness, and file existence apply only to values that are present.

Where §3.10 permits a placeholder in a value field, a placeholder value satisfies that field's presence requirement and is **exempt from the field's format checks** above (for example, `effective_date: "{{placeholder: effective-date, type=date}}"` does not fail the date check); the placeholder's own checks (§16.5) apply instead. In a date field the exemption applies only when the placeholder is the whole value and its effective type is `date` (§3.10); otherwise the field's date check applies and reports the Error.

### 16.7 Bilingual Validation (when translations metadata present)

| ID | Check | Level |
|---|---|---|
| `translation-file-missing` | Translation files exist at declared paths | Error |
| `translation-hierarchy-mismatch` | Heading hierarchy matches between translations, in the document and in each LegalDown attachment file | Error |
| `translation-anchor-mismatch` | Section identifiers match between translations, and so do attachment ids and their order (§14.2) | Error |
| `translation-def-mismatch` | Definition IDs match between translations | Error |
| `translation-position-mismatch` | An item or paragraph anchor used in several linked files stands in the same place in each (§14.2) | Warning |
| `translation-language-set-mismatch` | Linked files declare the same set of languages (`language` + `translations` keys) | Error |
| `translation-template-mismatch` | Linked templates declare the same question ids, types, choice value ids, and defaults (for `text` questions, the same presence of a default), the same placeholder ids with the same effective types and fixed currency or unit, the same set of conditions for every identifier — sections, item and paragraph anchors, attachment ids, alternatives included — with every conditional item and ordinary top-level paragraph carrying an explicit anchor (units of the preamble and `{{include:}}` paragraphs compared in order), the same presence conditions for every definition identifier, and the same `{{choose:}}` parameter names (§14.2) | Error |
| `translation-implicit-id` | Every heading and `{{def:}}` in a translation file (a linked file whose `language` differs from `authoritative`) and in its LegalDown attachment files carries an explicit identifier | Error |
| `translation-authoritative-absent` | Auto-generated identifiers used in linked files when `authoritative` is absent, so that there is no primary | Warning |

### 16.8 Amendment Validation (when amends metadata present)

| ID | Check | Level |
|---|---|---|
| `amends-title-empty` | `amends.title` is non-empty when `amends` is present | Error |
| `amends-file-missing` | `amends.file` path exists when specified | Error |
| `amends-cycle` | The chain of amended documents does not return to a document already in it (§7.5) | Error |
| `amend-term-unresolvable` | A `{{term:}}` with a `label` is not found, and the chain ends at a document that is not LegalDown or has no `file`, so the label is displayed unchecked (§7.5) | Info |
| `amend-def-override` | No `{{def:}}` of the amendment has the identifier of an imported definition (§7.5) | Warning |

### 16.9 Validation Output

Validators MUST produce structured output indicating file, line number, identifier (if applicable), issue level, and human-readable message. Output SHOULD also carry the **rule id** (§16.1) of the check that produced each diagnostic, since it is the only part of a diagnostic that is stable across implementations and specification revisions. Validators SHOULD support output in plain text and JSON formats for integration with tooling.

Two Warnings report what an implementation did not do:

| ID | Check | Level |
|---|---|---|
| `check-not-performed` | Every check that applies to the document was performed: no file was unread, no construct lay beyond the claimed level, and no limit on combinations of answers was exceeded (§15.4, §17.5) | Warning; Info where only the existence of files was not checked; Error under the final option in the cases of §15.9 |
| `content-not-rendered` | Everything that belongs to the document is in the rendered output: nothing is replaced by a `[NOT PROCESSED: ...]` marker (§17.5), every image was loaded (§8.7), and no slip sheet is turned off (§13.8). Reported by renderers | Warning |

### 16.10 Attachment Validation

| ID | Check | Level |
|---|---|---|
| `attachment-id-duplicate` | Attachment `id` is unique across document (alternatives in a template excepted, §15.4) | Error |
| `attachment-id-collision` | Attachment `id` does not collide with any other anchor (section identifier or item/paragraph anchor, §5.6; alternatives in a template excepted, §15.4) | Error |
| `attachment-title-empty` | Attachment `title` is non-empty | Error |
| `attachment-file-missing` | Attachment `file` path exists | Error |
| `attachment-has-frontmatter` | LegalDown attachment file contains frontmatter | Error |
| `attachment-has-h1` | LegalDown attachment file contains level 1 heading | Error |
| `attachment-unreferenced` | Attachment declared but never referenced via `{{attach:}}` | Warning |
| `attach-undeclared` | `{{attach:}}` references undeclared attachment id | Error |

All other checks of body content in §16 apply to LegalDown attachment files as §12.4 states. Non-LegalDown attachments: only file existence is checked.

### 16.11 Include Validation

| ID | Check | Level |
|---|---|---|
| `include-not-alone` | Every `{{include:}}` is the only content of a top-level or preamble paragraph, apart from a marker and comments (§12.2) | Error |
| `include-file-missing` | Include target path exists | Error |
| `include-not-legaldown` | Include target is a LegalDown file (`.lgd`, `.legaldown`, `.legal.md`) | Error |
| `include-cycle` | Circular include chain detected | Error |
| `include-has-frontmatter` | Included fragment contains frontmatter | Error |
| `include-has-h1` | Included fragment contains a level 1 heading | Error |

All other §16 checks apply to the combined document after inclusion (§12.2), among them `heading-skip` and `anchor-duplicate` (§16.2). Include processing is a Full-level capability (§17.4); `include-not-alone` and the file-extension check on the include path are determinable from the document alone and apply at Core (§17.2).

### 16.12 Template Validation

Template checks (§15) — these rows are Core (§17.2) within the document itself; where a check needs the content of include fragments or attachment files (for example, a reference into an attachment), that part is Full (§17.4):

| ID | Check | Level |
|---|---|---|
| `question-invalid` | Each `questions` entry is well-formed: the id follows the identifier format, `type` is one of the six types, `choices` is present with at least two identifier-format value ids and non-empty labels for `choice` and absent otherwise, `default` meets every requirement assembly places on an answer (form, currency/unit agreement with the question's placeholders, no `{{` in a `text` default used in frontmatter), question ids, choice value ids, and undeclared placeholder ids are not YAML boolean or null words, and `questions` and a template's `attachments` are in YAML block style (§15.2) | Error |
| `question-unused` | Each declared question is used by a `{{placeholder:}}`, a condition, or a `{{choose:}}` | Warning |
| `placeholder-question-mismatch` | A placeholder's inline `type` equals the type of its declared question, and no placeholder uses a decision question's id (§15.2) | Error |
| `condition-invalid` | Each condition — in a marker or in `attachments[].when` — names a declared decision question, uses the form its type requires, and names a declared value; and no marker syntax holding `when=` fails to be a condition, because of its position, a second marker, a repeated attribute, or a typing error; and no conditional paragraph or list item would begin with a link reference definition once its `when=` is deleted (§15.3; not in the contexts of §11.4) | Error |
| `condition-never-true` | Each conditional unit's presence condition is satisfiable (§15.4); otherwise the unit can never appear | Warning |
| `condition-reference-unsafe` | Each `{{ref:}}`, `{{term:}}`, and `{{attach:}}` outside drafting notes resolves under every combination of answers in which it is present (§15.4) | Error |
| `choose-invalid` | Each `{{choose:}}` names a declared decision question, lists exactly its possible answers, each once, and appears outside frontmatter (§15.5) | Error |
| `drafting-note-invalid` | Each drafting note stands at the top level of its file, and every line of it begins with `>` (§15.6) | Error |
| `drafting-note-def` | No `{{def:}}` appears inside a drafting note (§15.6) | Error |
| `def-term-variable` | No `{{placeholder:}}` or `{{choose:}}` appears inside the quoted term a `{{def:}}` defines (§15.5) | Error |
| `insertion-boundary` | Every `{{choose:}}` and every `text` `{{placeholder:}}` in the body of a document holding placeholders (a template, its fragments and LegalDown attachment files, or a draft) stands where §15.7.3 permits, and no `{{choose:}}` or `{{placeholder:}}` of any type lies in a link or image destination, a title, or an autolink (Full where it reads a fragment or attachment file) | Error |
| `template-fragment-invalid` | In a template, `{{include:}}` appears only in the template's own body (not in a fragment or an attachment file); each fragment is included at most once; each LegalDown attachment file is declared by at most one entry and is not also a fragment; and a fragment holds no conditions or drafting notes and gives every heading an explicit identifier (§15.3) — Full where it reads a fragment or attachment file | Error |
| `drafting-note-unrecognized` | A block quote whose first line looks like an alert marker (`[!` letters `]`) but is not `[!DRAFTING]` (§15.6) | Warning |

Assembly checks — reported by implementations of the Assembly capability (§17.6) when assembling a template with an answers set:

| ID | Check | Level |
|---|---|---|
| `answer-missing` | Every needed decision question — one used by a condition or `{{choose:}}` outside drafting notes, in a unit whose enclosing conditions are all true (§15.7.2) — has an answer or a `default` | Error |
| `answer-invalid` | The answers set can be read (§15.7.1), and every answer has the form its question's type requires (§15.7.1), agrees with any currency or unit fixed by its placeholders, and — for a `text` answer used in frontmatter — contains no `{{` | Error |
| `answer-unknown` | Every answer id is a declared question or a placeholder id of the template, its include fragments, or its attachment files | Warning |

Final checks — reported only under the final option (§15.9), at Core within the document itself, and at Full in include fragments and attachment files:

| ID | Check | Level |
|---|---|---|
| `placeholder-unfilled` | No `{{placeholder:}}` remains, in the body, in frontmatter, in an include fragment, or in a LegalDown attachment file | Error |
| `template-construct-present` | No `questions` key, condition, `{{choose:}}`, or drafting note remains, in the document or in these files | Error |

---

## 17. Conformance Levels

### 17.1 Model

LegalDown defines three cumulative conformance levels. Each level includes every requirement of the levels below it. An implementation claims a level and MUST satisfy every MUST requirement within that level's scope.

| Level | Name | Summary |
|---|---|---|
| 1 | Core | Parse and validate a single document |
| 2 | Rendering | Core, plus rendered output per Section 13 |
| 3 | Full | Rendering, plus all multi-file processing |

**General rules:**

- Conformance levels describe **implementation** obligations only. They impose nothing on documents or authors: no construct is ever mandatory in a document, and a document MAY use any LegalDown construct regardless of the conformance level of the implementation that will process it.
- A claimed level is a floor, not a ceiling. An implementation MAY support individual capabilities from a higher level (for example, a Core validator that also performs bilingual validation per §16.7) without claiming that level.
- Within a level's scope, the conformance keywords keep their §1.5 meanings — SHOULD and MAY features (for example, automatic term recognition, §7.4) remain non-mandatory at every level.

### 17.2 Level 1 — Core

Scope: everything that can be determined from the document file alone. A Core implementation MUST support:

- File format requirements (§2) and frontmatter metadata (§3), including the `amends` (§3.8), `attachments` (§3.9), and frontmatter placeholder (§3.10) schemas
- Document structure (§4) and identifiers (§5), including automatic identifier generation (§5.3) and item/paragraph anchors (§5.7)
- Recognition and validation of all directives in §11.1: cross-references (§6), definitions and term references (§7), field specs (§10), attachment references (§6.4), and inline choices (§15.5)
- Template constructs (§15.2–§15.6): questions, conditions, alternatives and reference safety, and drafting notes
- Standard text formatting (§8) and tables (§9)
- Validation (§16): §16.1–§16.6, §16.9, and the template rows of §16.12 in full except where they read include fragments or attachment files (plus the final-check rows when the implementation offers the final option, §15.9), with five rows excluded — the §16.9 row `content-not-rendered`, which only renderers report (§17.3), the §16.3 rows `ref-not-enumerated` and `ref-ambiguous`, which depend on the active style template and are therefore evaluated from the Rendering level (§17.3), and the existence rows `image-file-missing` (§16.2) and `supersedes-file-missing` (§16.6), which require looking at another file and are therefore Full (§17.4) — plus the rows of §16.7, §16.8, §16.10, and §16.11 that need only the document itself:
  - §16.7 — the single-file translation rows: every heading and `{{def:}}` carries an explicit identifier when the document itself is a translation (its `language` differs from its declared `authoritative`), and the auto-generated-identifier Warning when the document declares `translations` without `authoritative`
  - §16.8 — `amends.title` is non-empty, and `amend-term-unresolvable` where the document's own `amends` names a file that is not LegalDown, or no file
  - §16.10 — attachment `id` uniqueness, attachment `id` collisions with other anchors (§5.6), attachment `title` is non-empty, `{{attach:}}` references a declared id, attachment declared but never referenced
  - §16.11 — every `{{include:}}` stands alone in its paragraph, and its target path has a LegalDown file extension

A Core implementation is not required to open any file other than the document itself. Checks that involve another file — existence of declared paths, attachment or include content, imported definitions, translation synchronization — belong to Full (§17.4). What a Core implementation reports about a document that has such files is defined in §17.5.

### 17.3 Level 2 — Rendering

Everything in Core, plus rendering (Section 13) of a single document. A Rendering implementation MUST additionally support:

- Section numbering generation (§13.1), configurable per render job
- Resolution and rendering of all §11.1 directives except `{{include:}}` (Full, §17.4) per §6.3, §7.3, §13.3–§13.5, and §15.8 (for `{{choose:}}`), including all bracketed failure markers (`[BROKEN REF: ...]`, `[UNDEFINED: ...]`, etc.); a Rendering implementation encountering `{{include:}}` follows §17.5
- The checks `ref-not-enumerated` and `ref-ambiguous` (§16.3), under the active style template, and the Warning `content-not-rendered` (§16.9)
- Party and side display rules (§3.6)
- At least one of the RECOMMENDED output formats in §13.6 (PDF, DOCX, or HTML)
- Comment stripping (§8.6)
- The template view (§15.8) when rendering a template without answers

List enumeration (§13.2), style templates (§13.7), and signature block generation (§2.2) remain SHOULD, except that a list holding the target of a `{{ref:}}` is always enumerated (§13.2). Rendering the content of attachment files (§13.8) is a Full capability; a Rendering implementation resolves `{{attach:}}` to the declared `title` (§6.4) without reading the attachment file, and shows slip sheets (§13.8) and the markers of §17.5.

### 17.4 Level 3 — Full

Everything in Rendering, plus all processing that reads files beyond the document itself. A Full implementation MUST additionally support:

- File inclusion (§12.1–§12.3) and the remaining §16.11 checks (target exists, circular chains, fragment content rules), and the checks of the combined document, such as `heading-skip` and `anchor-duplicate` across its files (§16.2)
- Attachment file processing: content rules (§12.4), attachment rendering (§13.8), the final checks in these files (§15.9), and the remaining §16.10 checks (attachment file exists, contains no frontmatter and no level 1 heading), and all other checks of its content (§12.4)
- Amendment processing: reading the chain of earlier LegalDown documents and importing their definitions (§7.5), and the remaining §16.8 checks
- Bilingual documents: Section 14 and the remaining §16.7 checks (cross-file structure, identifier, and language-set matching)
- Existence checks for every path declared in frontmatter (`attachments[].file`, `amends.file`, `supersedes.file`, `translations`) and for image paths (§8.7), and, with a document root, the check of where symbolic links lead (§2.3)
- Template synchronization between linked translations (§14.2, the `translation-template-mismatch` row of §16.7), and every part of a §16.12 template check that reads an include fragment or attachment file — for `template-fragment-invalid`, the checks on a fragment's content (no conditions, drafting notes, or nested includes; explicit heading identifiers) and on `{{include:}}` inside an attachment file; its other parts (a fragment included twice, an attachment file declared twice or also used as a fragment) need only the template and are Core

### 17.5 Unread Files and Constructs Beyond the Claimed Level

A document can extend over several files (§2.3). A file is **unread** when an implementation does not read it, whatever the reason: reading it lies beyond the claimed level, the file does not exist, or a rule forbids opening it. No implementation may present a document with unread files, or with any other construct it does not process, as if it had processed the whole.

**Validators** follow one principle: a check fails only where it fails whatever the unread files contain. Where their content could change the result, the check is **not performed**: the validator MUST NOT report it as failed, and MUST emit the Warning `check-not-performed` (§16.9), which names the unread files or the construct, and the checks concerned. There is exactly one such diagnostic per document. Its level is Info where all that was not checked is whether files exist (an image, a PDF attachment, an `amends.file` that is not LegalDown, `supersedes.file`), Error under the final option in the cases of §15.9, and Warning otherwise. It is reported at the first line that names an unread file, or holds a construct not processed, among those that give it its level; for an unread file of an earlier document (§7.5), that is the line of `amends.file`. With an unread include fragment or LegalDown attachment file, this concerns in particular:

| Not decided | Because an unread file may |
|---|---|
| `ref-broken`, `term-undefined`, and `condition-reference-unsafe`, for an identifier not found, or not found for every answer | declare the identifier |
| `def-unreferenced`, `question-unused`, and `attachment-unreferenced` | hold the only use |
| `heading-skip`, for the first heading after an unread `{{include:}}` in the same section | open the level that seems to be missing |
| `ref-ambiguous`, in the section of an unread `{{include:}}` and after it | change the numbers there |

An unread earlier document of an amendment (§7.5), or an unread fragment or attachment of one, leaves only the checks on `{{term:}}` and those of §16.8 open.

An Error that the document alone proves, such as a duplicate identifier within it, is reported as usual. A path that breaks a rule of §2.3 is such an Error; its file is not looked for, and `check-not-performed` does not mention it.

**Renderers** MUST either refuse to render a document with content they cannot process, or show a visible marker in its place and emit the Warning `content-not-rendered` (§16.9). Images (§8.7) and attachments of other formats (§13.8) have rules of their own. The markers are:

- For an include, `[NOT PROCESSED: include schedules/pricing.lgd]`; for a LegalDown attachment, its title (§13.8) and below it `[NOT PROCESSED: attachment schedules/pricing.lgd]`
- For a `{{ref:}}` or `{{term:}}` whose identifier was not found while an unread file may declare it, `[NOT PROCESSED: ref service-levels]` or `[NOT PROCESSED: term services]`, not a failure marker such as `[BROKEN REF: service-levels]`. Such a file is an include fragment or a LegalDown attachment file and, for a `{{term:}}`, an earlier LegalDown document of an amendment (§7.5). A `label` does not replace this marker (§11.5)

Numbers in and after the section of an unread include, and the targets of references to automatic identifiers (§5.5), can differ from those of the whole document.

### 17.6 Assembly Capability

Assembly (§15.7) reads an answers set, so it lies outside the three levels. It is a named **capability** that an implementation MAY claim together with any level — for example "Core + Assembly" for a document-generation service handling single-file templates, or "Rendering + Assembly" for an editor with a live preview of an answered template. Assembling a template with include fragments, LegalDown attachment files, or `translations` also reads those files, which is Full (§17.4): below Full, an implementation claiming Assembly MUST refuse such a template (§17.5) rather than assemble it partially. An implementation claiming Assembly MUST:

- Perform assembly exactly as §15.7 defines, producing byte-identical output for the same template and answers set
- Refuse a template that has Errors, and report as failed an assembly whose output has Errors (§15.7.2 step 9)
- Report the assembly rows of §16.12

An implementation that does not claim Assembly MUST NOT resolve conditions or `{{choose:}}` directives; it validates templates and renders them in the template view (§15.8). The final check (§15.9) is available at every level.

---

## 18. Complete Examples

These examples exist as real files in the repository's `examples/simple/` directory, one per subsection: `nda/mutual-nda.lgd` (§18.1) with `attachments/confidential-categories.lgd`, `notice/termination-notice.lgd` (§18.2), `policy/remote-work-policy.lgd` (§18.3), and `amendment/first-amendment.lgd` (§18.4). Relative paths shown in the frontmatter below — such as the amendment's `amends.file` — resolve against that layout. Further examples covering the full feature surface are in `examples/advanced/`. The examples may be copied into other documents without attribution (CC0 1.0, see `LICENSE`).

### 18.1 Contract Example

```markdown
---
title: Mutual Non-Disclosure Agreement
document_type: contract
effective_date: 2026-02-01
sides:
  - name: first-party
    label: First Party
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
  - name: second-party
    label: Second Party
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
governing_law: Delaware
language: en
attachments:
  - id: schedule-a
    title: "Schedule A: Categories of Confidential Information"
    file: attachments/confidential-categories.lgd
  - id: exhibit-1
    title: "Exhibit 1: Prior Agreements"
    file: attachments/prior-agreements.pdf
---

This Mutual Non-Disclosure Agreement (this "Agreement" {{def: agreement}}) is entered into on
{{date: 2026-02-01}} between {{party: acme}} and {{party: beta}}.

# Definitions {#definitions}

"Confidential Information" {{def: confidential-info}} means any non-public information disclosed by
one side to the other in connection with evaluating a potential business relationship.

# Confidentiality Obligations {#confidentiality}

Each party shall protect the {{term: confidential-info}} of the other party
using at least reasonable care.

# Use Restrictions {#use}

Each party may use the {{term: confidential-info}} of the other party solely for
evaluating a potential business relationship between {{party: acme}} and
{{party: beta}}.

Categories of {{term: confidential-info}} are described in {{attach: schedule-a}}.

The {{term: agreement}} supersedes all prior agreements listed in {{attach: exhibit-1}}.

# Governing Law {#governing-law}

The {{term: agreement}} is governed by the laws of Delaware.
```

**attachments/confidential-categories.lgd:**

```markdown
The following categories of information shall constitute
{{term: confidential-info}} under the {{term: agreement}}:

- Technical data and trade secrets
- Business plans and financial information
- Customer and supplier lists
- Product development roadmaps

## Exclusions {#exclusions}

{{term: confidential-info}} does not include information that is publicly
available or independently developed by the receiving party.
```

### 18.2 Unilateral Act Example

```markdown
---
title: Notice of Termination
document_type: unilateral_act
sides:
  - name: issuer
    label: Issuer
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
  - name: addressee
    label: Addressee
    parties:
      - name: beta
        label: Beta
        type: legal_entity
        legal_name: Beta Industries Inc.
        identification_number: TX-87654321
        address: 456 Oak Avenue, Austin, TX 78701
language: en
---

This notice is issued by {{party: acme}} to {{party: beta}} on
{{date: 2026-05-01}}. It concerns the Services Agreement between them dated
{{date: 2025-03-01}} (the "Services Agreement" {{def: services-agreement}}).

# Definitions {#definitions}

"Termination Date" {{def: termination-date}} means {{date: 2026-06-01}}.

# Notice {#notice}

{{party: acme, label=The Issuer}} hereby terminates the
{{term: services-agreement}} under its Section 8 (Termination for Convenience),
effective on the {{term: termination-date}}.

# Delivery {#delivery}

This notice shall be delivered in accordance with the notice provisions of the
{{term: services-agreement}}.
```

### 18.3 Collective Act Example

```markdown
---
title: Remote Work Policy
document_type: collective_act
effective_date: 2026-04-01
adopted_by: Board of Directors of Acme Corporation
adoption_date: 2026-03-15
supersedes: Remote Work Policy adopted on 2025-01-10
sides:
  - name: issuer
    label: Issuer
    parties:
      - name: acme
        label: Acme
        type: legal_entity
        legal_name: Acme Corporation
        identification_number: DE-12345678
        address: 123 Main Street, Dover, DE 19901
language: en
---

This Policy is adopted by the Board of Directors of {{party: acme}} and takes
effect on {{date: 2026-04-01}}. It replaces the Remote Work Policy adopted on
{{date: 2025-01-10}}.

# Definitions {#definitions}

"Remote Work" {{def: remote-work}} means performance of assigned duties at a location other
than the Issuer's premises.

# Eligibility {#eligibility}

Employees of {{party: acme}} may perform {{term: remote-work}} when approved
by their manager and consistent with applicable law.

# Equipment {#equipment}

The Issuer may issue equipment and security requirements needed to support
{{term: remote-work}}.
```

### 18.4 Amendment Example

This example amends the contract of §18.1. Because `amends.file` points to a LegalDown file, that document's definitions are imported (§7.5): `{{term: agreement}}` and `{{term: confidential-info}}` resolve against the original without being redeclared here.

```markdown
---
title: First Amendment to Mutual Non-Disclosure Agreement
document_type: contract
amends:
  title: Mutual Non-Disclosure Agreement
  file: ../nda/mutual-nda.lgd
effective_date: 2026-06-01
sides:
  - name: first-party
    label: First Party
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
  - name: second-party
    label: Second Party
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
language: en
---

The parties hereby agree to amend the Mutual Non-Disclosure Agreement
dated {{date: 2026-02-01}} (the "{{term: agreement}}") as follows. Terms
not defined in this amendment have the meaning given in the {{term: agreement}}. This amendment takes effect
on {{date: 2026-06-01}}.

# Term of Confidentiality {#amend-term}

Section 2 (Confidentiality Obligations) of the {{term: agreement}} is
amended to read as follows:

> Each party shall protect the {{term: confidential-info}} of the other party
> using at least reasonable care for {{duration: 5, unit=Y}} from the date of disclosure.

# Permitted Disclosures {#amend-permitted}

The following new Section 3a (Permitted Disclosures) is added after Section 3 of
the {{term: agreement}}:

> A party may disclose {{term: confidential-info}} where required by law,
> provided it gives the other party {{duration: 10, unit=D}} prior written
> notice where lawful to do so.

# Unchanged Provisions {#amend-unchanged}

All other terms and conditions of the {{term: agreement}} remain in full
force and effect.
```

---

## 19. Roadmap and Known Limitations (Non-Normative)

Candidates considered during the v0.1 and v0.2 drafts and deliberately deferred. Their absence from this version is a decision, not an oversight:

- **Qualified cross-document references for amendments** — a `{{ref: id, doc=amends}}` form resolving against the imported original (§3.8, §7.5); this version instead provides authoring guidance in §3.8
- **`{{meta:}}` field insertion** — rendering frontmatter values (e.g., `effective_date`) in body text, removing the duplication between frontmatter and `{{date:}}` directives
- **Structured `adopted_by` / an organ party type** — so collective acts can reference their adopting body through a directive rather than plain text
- **Style-template-generated attachment labels** — so attachment titles need not hardcode ordinals ("Schedule A", "Schedule B") that require manual renaming on reorder
- **A primary document without a prevailing language** — `authoritative` names both the version that prevails in law and the file from which tools take identifiers. Equally authentic versions cannot name such a file
- **A structured signature model** — per-representative signing lines, date and place, signing capacities; signature block generation is implementation-defined in this version (§2.2)
- **Style-template-supplied reference label words** — e.g., `{{ref: id, style=full}}` rendering "Article I.A" with the label word chosen by the style template (§6.2 note)
- **Machine-readable export** — a JSON document model as a companion specification; the source file remains the canonical machine-readable representation (§10.1)
- **Richer template logic** — combined conditions (`and`/`or`), conditions on `text`, `money`, or `date` answers, repetition over collections (one clause per property), computed values, conditional parties and table rows; v0.2 keeps conditions to a single test on whole structural units (§15.1)
- **Directives inside `{{choose:}}` phrases** — so a phrase can vary a defined term or reference inline; v0.2 phrases are plain text (§15.5)
- **Assembly provenance** — recording in an assembled document which template (and version) it came from, so tooling can re-assemble after the template changes
