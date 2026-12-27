# LegalDown Specification
## Version 0.2 DRAFT

**Revision:** 2026-12-27 — change history in [CHANGELOG.md](../CHANGELOG.md)

---

## 1. Introduction

### 1.1 Purpose

LegalDown is a plain text markup language for authoring legal documents — including contracts, unilateral acts (notices, declarations, powers of attorney), and collective acts (internal regulations, bylaws, policies). It extends standard Markdown with legal-specific constructs enabling structured authoring, automated validation, intelligent rendering, and version control integration. LegalDown is the document format standard of the LeGit legal document management ecosystem, but is designed as an open, independent standard usable with any compatible tooling.

### 1.2 Design Principles

**Human-readable first.** Legal professionals must be able to read and edit LegalDown source files without specialized tools. A document in LegalDown should be immediately comprehensible to any lawyer opening it in a plain text editor.

**Separation of content and presentation.** Document structure, hierarchy, and content are defined independently of visual formatting, numbering, and styling. A LegalDown document contains no hardcoded section numbers. All numbering is generated at render time by the renderer according to a configurable scheme. This means sections can be freely added, removed, or reordered without any manual renumbering. There are two exceptions: text quoted in a block quote is reproduced as written, numbers included (§8.4), and the author writes the `number` of an attachment (§3.9).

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
- Template constructs — questions, conditions, inline choices, and drafting notes (§15)
- File inclusion directives
- Validation requirements for legal-specific constraints

LegalDown also restricts CommonMark, so not every CommonMark document is a valid LegalDown document, or renders in full:

- Headings are written with `#`, have at most five levels, and do not skip levels (§4.1), and heading text is plain text (§4.2)
- Indented code and code blocks without an end are not allowed (§8.7)
- Raw HTML other than comments has no meaning and is printed as written (§8.7)
- Link reference definitions are not allowed (§8.7)
- A table row has no more cells than the header row, and the header row and the separator row hold a `|` (§9.1)
- Image paths are relative file references, never URLs (§2.3)

Some constructs are parsed as CommonMark defines but given a legal meaning: list markers outside block quotes are replaced by legal enumeration at render time (§13.2), and a block quote that begins with `[!DRAFTING]` is a drafting note (§8.4).

### 1.4 Relationship to LeGit

LegalDown is the document format. LeGit is the Git-based legal document versioning and negotiation platform. LegalDown documents are the native format of LeGit repositories, but LegalDown can be used independently of LeGit with any compatible renderer or validator.

### 1.5 Conformance

Throughout this specification:

- **MUST** / **MUST NOT** — absolute requirement / prohibition
- **SHOULD** / **SHOULD NOT** — recommended but not mandatory
- **MAY** — optional feature

§17 defines what an implementation can claim, and which requirements then bind it.

---

## 2. File Format

### 2.1 Encoding and Extension

LegalDown documents:

- MUST be encoded in UTF-8. Implementations MUST refuse a document with any other encoding, and treat any other LegalDown file with it, such as an included file or an attachment file, as missing. A byte order mark at the start of a file SHOULD NOT be written; implementations MUST ignore one that is present, so that the frontmatter after it is recognized
- MUST use the file extension `.lgd`, `.legaldown`, or, for compatibility with Markdown tooling, `.legal.md`, in any letter case
- SHOULD use Unix-style line endings (LF) but MAY use CRLF. A line ending is never part of the line's content, so both read the same

### 2.2 Document Sections

A LegalDown document consists of two parts in order:

1. **Frontmatter** (OPTIONAL) — YAML metadata block
2. **Body** (REQUIRED) — Document content in LegalDown markup

> **Note:** Signature blocks are NOT defined in LegalDown markup, and their generation is **implementation-defined** in this version of the specification. Renderers SHOULD generate signature blocks automatically from the parties in frontmatter (§3.3), but the content and layout of generated blocks (signing lines, representatives, dates, places, capacities) are left to the implementation and its style template (§13.7). A renderer that prints none says so (§13.7). Where an implementation generates signature blocks, they MUST hold a place for every party except those with `signs: false`, with its `legal_name`, in the groups of §3.3.

### 2.3 File References

LegalDown documents reference external files in several places: `{{include:}}` (§12), `attachments[].file` (§3.9), `amends.file` (§3.8), `translations` (§14), and image paths (§8.7). Each path is resolved from the folder of the file it is written in: a path in an included file or an attachment file starts from the folder of that file, not from that of the main document. Two paths name the same file when, each resolved from its folder, they are the same path, as `terms.lgd` and `parts/../terms.lgd` are. For `fragment-repeated` and `amends-cycle`, two paths also name the same file when they lead to the same file on disk, for example through a symbolic link. All such paths:

- MUST be relative paths. An absolute path, or any path beginning with a URI scheme (`https://`, `file://`, etc. — a scheme makes the target absolute regardless of filesystem syntax), is a validation Error. Remote resources are therefore never fetched while processing a document
- MUST separate folders with `/`. A path that contains a backslash or begins with a drive letter (`C:`) is the same Error (`path-not-relative`, §16.2), because it works on one operating system only. An image path is first read as Markdown reads it, so that `https&#58;//` is `https://`; but any backslash in its source is this Error, even one that Markdown reads as an escape
- Are otherwise used as written: `%20` is not read as a space. An image path with spaces is written in angle brackets, `![Plan](<site plan.png>)`
- MUST resolve to a location within the **document root** when one is configured. The document root is a boundary directory outside which no referenced file may be read; a path that escapes it (e.g., via `../` traversal) is a validation Error
- This specification defines **no default document root**: when none is configured, the containment check does not run, and paths such as `../shared/definitions.lgd` are valid. Implementations that process documents they do not control — hosted validators, renderers, and services — MUST support configuring a document root and SHOULD require one
- These checks are made on the path as written, without opening anything. Whether the file **exists** is a check of its own (§16)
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
parties:
  - id: acme
    side: Provider
    legal_name: Acme Corporation
    identification_number: DE-12345678
    address: 123 Main Street, Dover, DE 19901
    representatives:
      - name: John Smith
        title: Chief Executive Officer
  - id: beta
    side: Clients
    legal_name: Beta Industries Inc.
    identification_number: TX-87654321
    address: 456 Oak Avenue, Austin, TX 78701
    representatives:
      - name: Jane Doe
        title: General Counsel
  - id: gamma
    side: Clients
    legal_name: Gamma Solutions Ltd.
    identification_number: CA-11223344
    address: 789 Pine Road, San Jose, CA 95101
    representatives:
      - name: Bob Johnson
        title: Managing Director
language: en
---
```

**Reading the frontmatter:**

- A file whose first line is `---` begins with frontmatter, which ends at the next line that is `---`. Spaces and tabs after the dashes are ignored. This holds for every LegalDown file, so an included file or an attachment file that begins with `---` breaks `fragment-has-frontmatter`. A file that is to begin with a thematic break writes it as `***`
- The content is a YAML 1.2 map; content that is empty or holds only comments is an empty map. Every value in it is a text, a list, or a map, and a text is read as it is written, after YAML's own quoting and line folding: `01234567` keeps its zero, `1.10` is not `1.1`, `no` is the language code for Norwegian, and quotation marks around such values are not needed. A field with nothing after the colon, or with an unquoted `null` or `~`, has no value. This is YAML's failsafe schema, with "no value" added
- Keys are texts, and MUST NOT be repeated within a map. Tags (`!name`), anchors (`&name`), and aliases (`*name`) MUST NOT be used
- Frontmatter that breaks any of these rules is an Error (`frontmatter-invalid-yaml`, §16.6), reported once, at the first line that breaks one; for a repeated key, that is the later key, and for a missing closing line, line 1. The file then has no readable metadata: validators MUST NOT report `frontmatter-absent` or any rule that needs a value from the frontmatter, such as `title-missing`, `party-unknown`, or a reference into an attachment file or an earlier document. An earlier document (§7.5) or a linked translation (§14) with this Error counts as not read (§17.2)
- A field defined in §3 takes a text, except that `parties`, `representatives`, and `attachments` are lists, whose entries are maps, and `amends`, `translations`, and `questions` are maps. The values of `translations` are texts. Any other form, such as `title: [Name]`, is an Error (`metadata-form-invalid`, §16.6). The field then counts neither as present nor as missing: validators MUST NOT report a rule that needs its value, such as `party-unknown` where `parties` has the wrong form

### 3.2 Standard Metadata Fields

Frontmatter is OPTIONAL as a block (§2.2) but RECOMMENDED (§3.1). The Status column below applies **when frontmatter is present**: a document without frontmatter is valid, but has no title, parties, or other metadata, and validators MUST emit a Warning (§16.6).

**Frontmatter describes the document; it does not state its terms.** Renderers need not print most of its fields, so the parties may never see them. A term that is to bind them belongs in the body: the governing law, the date on which the document takes effect, the replacement of an earlier document, or the language version that prevails. The field `authoritative` repeats such a term for tools, and SHOULD agree with the body. No rule compares the two.

| Field | Status | Description |
|---|---|---|
| `title` | REQUIRED | Document title |
| `subtitle` | OPTIONAL | Document subtitle |
| `legaldown` | OPTIONAL | LegalDown specification version the document targets (e.g., `"0.2"`) |
| `parties` | RECOMMENDED | List of the parties (§3.3) |
| `language` | RECOMMENDED | Primary language (ISO 639-1) |
| `translations` | OPTIONAL | Map of translation files (see §14) |
| `authoritative` | OPTIONAL | Language of the version that prevails, as stated in the body (ISO 639-1); this version is also the primary document of a translation group (§14.2) |
| `amends` | OPTIONAL | Object identifying the agreement that this document amends (see §3.8) |
| `attachments` | OPTIONAL | Array of attachment objects declaring documents attached to this document (see §3.9) |
| `questions` | OPTIONAL | Map of template question declarations (§T2) |

If `legaldown` is present, it declares the specification version the document was authored against. Implementations MUST emit a Warning when the declared version is newer than the version they implement (`0.10` is newer than `0.2`), and MUST NOT fail solely because the declared version is unknown. When the field is absent, implementations process the document under the version they implement. A newer declared version also softens unknown-directive handling — see §11.5.

### 3.3 Parties

`parties` lists everyone who takes part in the document, each once:

```yaml
parties:
  - id: acme
    side: Seller
    legal_name: Acme Corporation
    address: 123 Main Street, Dover, DE 19901
  - id: beta
    side: Buyers
    legal_name: Beta Industries Inc.
    address: 456 Oak Avenue, Austin, TX 78701
  - id: john-novak
    side: Buyers
    legal_name: John Novak
    date_of_birth: 1985-03-15
```

The text introduces each party with `{{party:}}` (§10.4) and gives it its role as a defined term (§7), as lawyers usually write it. The role is then used like every other term:

```markdown
{{party: acme}} (the "Seller" {{def: seller}}) sells the Shares to {{party: beta}} and {{party: john-novak}}
(together, the "Buyers" {{def: buyers}}).

The {{term: buyers}} are jointly and severally liable to the {{term: seller}} for the Purchase Price.
```

**Groups.** Parties whose `side` is exactly the same text form one group, for display only. A party without `side`, or with an empty one, is a group of its own, without a heading, so `side` SHOULD be written for all parties or for none. The groups stand in the order in which their first parties are listed. `side` gives nobody rights or duties: whether the parties of a group are liable jointly, or one of them acts for the others, is said in the body.

**Who signs.** Every listed party signs the document, except one with `signs: false`, such as the addressee of a notice. The only values are `true`, which has no effect, and `false`; any other, such as `no` or `False`, is an Error (`metadata-form-invalid`, §16.6).

### 3.4 Party Fields

| Field | Status | Description |
|---|---|---|
| `id` | REQUIRED | Identifier for `{{party:}}`, in the identifier format (§5.2); unique among the parties |
| `legal_name` | REQUIRED | Full legal name as it appears on official documents |
| `side` | OPTIONAL | Plain text that groups parties (§3.3), printed as the heading of the group |
| `signs` | OPTIONAL | `false` for a party that does not sign (§3.3) |
| `type` | OPTIONAL | `natural_person` for an individual, also one who acts as a trader; `legal_entity` for every other party |
| `address` | RECOMMENDED | Address |
| `identification_number` | OPTIONAL | Registration or identification number, RECOMMENDED for a party that is not an individual |
| `date_of_birth` | OPTIONAL | Date of birth of an individual (`YYYY-MM-DD`) |
| `representatives` | OPTIONAL | List of representatives (§3.5), RECOMMENDED for a party that is not an individual |

`legal_entity` does not say that the party has legal personality. Where the applicable law does not allow something to be a party itself, such as a trust that acts through its trustee, declare the person who contracts for it.

`identification_number` is the field for every such number, also the national identification number of an individual. Prefer it over a field of your own, so that tools find the number.

Include only the personal data that is needed to identify an individual. In many countries that is the date of birth, and in others the address is enough. What the frontmatter holds may be printed (§3.6), and it stays in the file and its version history.

A party MAY hold other fields, for example a tax number that one jurisdiction requires (§3.7).

### 3.5 Representatives

Representatives are those who act on behalf of a party, such as its directors or the holder of a power of attorney. The `representatives` field is an array of representative objects, allowing multiple representatives per party. It MAY be used for any party.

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

### 3.6 Parties Block

Renderers SHOULD print a **parties block** between the title and the preamble. It gives, for each group (§3.3), its `side` as a heading, if there is one, and for each party the `legal_name` and those of the fields `identification_number`, `date_of_birth`, `address`, and `representatives` that are present. A style template MAY arrange the block differently or leave it out (§13.7).

A parties block may look like this:

```
Provider
    Acme Corporation
    Identification No.: DE-12345678
    Address: 123 Main Street, Dover, DE 19901
    Represented by: John Smith, Chief Executive Officer
```

An author who writes the full details in the preamble SHOULD use a style template that leaves the block out, so that they are not printed twice; an author who relies on the block SHOULD make sure that the style template prints it.

### 3.7 Other Fields

Frontmatter MAY hold other fields, also inside a party, a representative, an attachment, or `amends`, for contract registers and other programs: for example `effective_date`, `governing_law`, or a file number. This specification gives them no meaning and no form, and implementations MUST NOT fail because of them. Only the earlier forms of §16.13 are not allowed. A renderer MAY print one where its style template says so. §3.1 applies to them as to all frontmatter, and §3.10 to a directive in them.

What is to bind the parties stands in the body (§3.2). No rule compares it with these fields.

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
- The amendment document itself follows the same structure rules as any other LegalDown document — all existing features (headings, section identifiers, cross-references, definitions, values, etc.) work unchanged
- An amendment MAY declare its own definitions using `{{def:}}` for new terms introduced by the amendment. The roles of the parties (§3.3) come from the earlier document like its other terms; to repeat one in the preamble, write `(the "{{term: provider}}")`. Where the earlier document defines no roles, or is not a LegalDown file, the amendment defines them itself
- **Referencing the original's provisions:** `{{ref:}}` resolves only within the amendment itself (§6); references to the original's sections are written as literal text (e.g., "Section 5.1 of the Agreement"), citing the original's **executed rendering**. Because rendered numbers depend on the style template and its numbering scheme (§13.1, §13.2), parties SHOULD keep the style template used for the executed original, so that such citations remain accurate. An amendment SHOULD take the number from the signed copy and add the heading, as in "Section 5.1 (Fees)", so that a wrong number is noticed. Qualified cross-document references are a Roadmap candidate (§19)

**Example:**

```yaml
---
title: First Amendment to Master Service Agreement
amends:
  title: Master Service Agreement
  file: ../original/msa.lgd
# parties: declared here in full, as in any document (§3.3)
language: en
---
```

### 3.9 Attachments Metadata

The `attachments` key declares files that form an integral part of the document.

Each attachment object has the following fields:

| Field | Status | Description |
|---|---|---|
| `id` | REQUIRED | Identifier following standard identifier rules |
| `number` | OPTIONAL | The number of the attachment as a text, such as `A`, `1`, or `III`; `{{attach:}}` prints it (§6.4) |
| `title` | REQUIRED | Full attachment title as it should appear in rendered output, with the number |
| `file` | REQUIRED | Relative path to the attachment file |
| `when` | OPTIONAL | In a template, the condition under which the attachment is present (§T3) |

**Rules:**

- Attachment ids share the anchor namespace with section identifiers (§5.6) — collisions are not allowed
- The `title` is author-written and rendered verbatim — the renderer does not generate labels such as "Schedule" or "Annex" (to remain language-agnostic)
- The `number` is author-written too, and no renderer counts it: a PDF carries its number on its first page, and later amendments cite it. A `number` without a value (§3.1), or of whitespace only, counts as absent. When an attachment is inserted, the author changes `number` and `title` of those that follow; the references in the text then print the new number
- The `title` SHOULD contain the `number`, as it is written and with no digit and no letter `A` to `Z` or `a` to `z` directly beside it, and so should the `label` of an `{{attach:}}` to the attachment. Otherwise validators MUST emit a Warning (`attachment-number-mismatch`, §16.10), for example for the number `1` and the title "Annex 10". A text that holds a `{{placeholder:}}` is not compared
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
  - id: services
    number: A
    title: "Schedule A: Service Description"
    file: attachments/service-description.lgd
  - id: pricing
    number: B
    title: "Schedule B: Pricing"
    file: attachments/pricing.lgd
  - id: tech-specs
    number: C
    title: "Schedule C: Technical Specifications"
    file: attachments/tech-specs.pdf
---
```

### 3.10 Placeholders in Frontmatter

The `{{placeholder:}}` directive (§10.7) MAY stand in the values of frontmatter to mark what is not filled in. The document is then a draft (§15).

```yaml
parties:
  - id: client                 # identifier, stays concrete
    legal_name: "{{placeholder: client-legal-name}}"
    identification_number: "{{placeholder: client-id}}"
    address: "{{placeholder: client-address}}"
file_number: "{{placeholder: file-number}}"   # an other field (§3.7)
```

**Rules:**

- A placeholder in frontmatter MUST stand in a value in single or double quotation marks, because YAML gives `{` and `: ` a meaning of their own. Without them, the frontmatter usually cannot be read, and `frontmatter-invalid-yaml` is the only Error (§3.1). Where it can still be read, as in a block text (`|`), the Error is `placeholder-in-structural-field` (§16.5). A placeholder is recognized as it stands in the source, before YAML decodes escapes and joins lines, so one that does not end on its line is malformed (§11.4). In a YAML comment it is ordinary text
- Placeholders MAY appear in the value of every field that the next rule does not exclude, for example in `title`, `legal_name`, `side`, the `number` and `title` of an attachment, a representative's `name`, and other fields (§3.7), also inside a list or map of such a field
- Placeholders MUST NOT appear in a key, nor in **identifier** or **structural** fields — a party's `id`, `type`, and `signs`, `legaldown`, or anywhere inside `questions` (§T2) — nor in the place of a whole list or map (`parties`, `representatives`, `attachments`, `amends`, `translations`) or of an entry in one of these lists, nor in fields with a format of their own that a filled-in value could break: file paths (`attachments[].file`, `amends.file`, `translations` values), attachment `id` and `when`, language codes (`language`, `authoritative`, `translations` keys)
- In a party's `date_of_birth`, a placeholder MUST be the entire value and MUST have the type `date`, so that whatever fills it is a valid date
- A required field whose value is a placeholder satisfies that field's presence requirement
- A placeholder in frontmatter is a blank like one in the body, also in an other field, and the final check counts it (§16.12)
- Other directives in frontmatter are ordinary text, except `{{choose:}}`, which is an Error there (§T5)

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
- The first heading MUST be level 1. In an included file or an attachment file, §12.2 says which level it has
- Heading levels MUST NOT skip levels — jumping from `#` to `###` without an intervening `##` is invalid. Each file keeps this rule on its own, as it is written. In an included file or an attachment file, it applies from the first heading on, whose level §12.2 fixes
- The maximum heading depth is 5 (`#####`); level 6 headings (`######`) are invalid
- Headings are written with `#`. CommonMark also makes a heading of text that stands directly above a line of only `-` or only `=`. In a legal document that is usually an accident: a rule, a signature line, or a single `-` would turn the text above it into an article and change the numbers of all that follow. Such an underline is an Error (`heading-underlined`, §16.2), anywhere in a file, also in a list item or a block quote, and is reported at its line. Implementations MUST read the heading as a paragraph with the same lines, followed by a horizontal rule, in the same place. The diagnostic SHOULD name both corrections: an empty line before `---` where a rule is meant, and `#` where a heading is meant
- Headings SHOULD be concise and descriptive

### 4.2 Heading Text

Heading text MUST be plain text. Backslash escapes, character references such as `&amp;`, and comments (§8.6) are allowed. Heading text MUST NOT contain:

- A number of its own, because the renderer numbers the sections. Validators MUST emit the Warning `heading-hardcoded-number` (§16.2) for a heading whose text, as it would be printed, begins with one of these. Digits are `0` to `9`, and a space is one or more whitespace characters (§7.2):
  - digits, a Roman numeral, or a single letter `A` to `Z`, then `.` or `)`, and then a space or the end of the heading: `1. Fees`, `IV) Fees`, `B. Fees`
  - groups of digits joined by `.`, with or without a `.` or `)` after the last, and then a space or the end of the heading: `1.1 Fees`, `2.3.1. Fees`
  - "Article", "Section", "Clause", "Part", or "Chapter", in any letter case, and a space, or `§` with or without a space; then a Roman numeral, or digits that one letter `a` to `z` may follow; and after them no letter or digit: `Article I`, `SECTION 5: Fees`, `§ 5a Fees`

  A Roman numeral consists of the capital letters `I`, `V`, `X`, `L`, `C`, `D`, and `M`, in any order. Validators MAY emit the Warning for the corresponding words of other languages, as in `Článek I`. Other numbers, as in `2026 Budget` or `Phase 1`, belong to the text. A heading of an amendment begins with another word, as in `# Change of Section 2 (Fees)`
- Directives of any kind (`{{ref:}}`, `{{placeholder:}}`, etc.), or Markdown formatting: emphasis, code spans, links, images, or raw HTML. Each such heading is an Error (`heading-not-plain`, §16.2), which for raw HTML replaces the Warning `raw-html`

Section identifiers (anchors) in `{#id}` syntax are permitted after heading text (see §5). The marker is not part of the heading text.

### 4.3 Body Text

Between headings, the document body consists of standard Markdown paragraphs, lists, tables, and block elements. LegalDown-specific directives (`{{ref:}}`, `{{term:}}`, `{{def:}}` etc.) may appear within body text.

### 4.4 Preamble Content

Body content MAY appear before the first heading. Such content is the document's **preamble** — typically an introductory paragraph identifying the parties and the act (see the documents in `examples/simple/`).

- In a document with included files (§12), the main file decides: the preamble is what stands in it before its own first heading, with the text before the first heading of a file included there. Such text takes no anchor, also where it follows an included chapter; there it is numbered and printed as part of the last section of that chapter, and draws `include-text-after` (§12.2)
- Apart from such text after a chapter, the preamble is unnumbered — section numbering (§13.1) begins at the first heading
- All body-level directives are valid in the preamble, including `{{def:}}` declarations, values, and blanks
- The preamble is not a section, so its paragraphs and list items cannot carry anchors (§5.7) and cannot be targeted by `{{ref:}}`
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
- MUST be unique within the document
- MUST contain only lowercase ASCII letters (`a-z`), ASCII digits (`0-9`), and hyphens (`-`)
- MUST start with a lowercase ASCII letter

A marker with a badly formed identifier, such as `{#Late Fees}`, is still a marker. This holds for text from an unescaped `{#` to the next `}` wherever a marker with a valid identifier would be recognized (§11.4, §T3), unless the text holds `when=` or a second `#`, for which §T3 applies. The marker draws `anchor-format` (§16.2) and is not printed. It gives no identifier, so a heading receives an automatic one (§5.3), made without the marker.

**When to write one.** An explicit identifier is useful where something refers to the heading, and where the heading would receive no automatic one (§5.5) or one that says nothing (§5.3, `anchor-lossy-slug`). Elsewhere it can be left out, so that the text reads like an ordinary document. In linked translations, §14.2 decides.

### 5.3 Automatic Identifier Generation

If no explicit identifier is provided, implementations MUST auto-generate one using the following algorithm. The algorithm is **fully deterministic**: two conformant implementations MUST produce the identical identifier for the same input text. It is used for section identifiers and, via §7.2, for auto-derived definition identifiers.

1. Take the heading text as written in the source: the content of the heading as CommonMark delimits it, without the `#` characters. Leave out comments (§8.6) and the marker (`{#id}`, `{when=...}`, §T3)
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
13. If the result does not start with a lowercase ASCII letter (e.g., starts with a digit), prefix with `section-`. The prefix is exempt from the step 10 maximum — implementations MUST NOT re-truncate after prefixing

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

**Warning rule:** If step 4 removes at least one **letter or digit** (Unicode general categories `L*` or `N*`), validators MUST emit a Warning recommending an explicit identifier — the auto-generated identifier has lost information and may be that of another heading too (§5.5). Removed punctuation and symbols (em dashes, typographic apostrophes and quotation marks, etc.) do not trigger the warning, and accented Latin text transliterates deterministically without triggering it — so ordinary professionally typeset Latin-script headings stay silent.

**Examples:**

- "Confidential Information & Trade Secrets" → `confidential-information-trade-secrets`
- "Définitions Générales" → `definitions-generales`
- "Smluvní pokuta" → `smluvni-pokuta`
- "Haftungsausschluß" → `haftungsausschluss`
- "Определения" → all characters removed → `section` (with a Warning recommending an explicit identifier)

### 5.4 Identifier Scope

Section identifiers are document-global. A reference names one directly, whatever sections it stands in.

### 5.5 Headings with the Same Automatic Identifier

An automatic identifier names one section, or none. A heading receives none if §5.3 gives it an identifier that is also:

- that of another heading without an explicit identifier, or
- an explicit identifier anywhere in the document: a section identifier, an item or paragraph anchor, or an attachment id

Validators MUST emit a Warning at each such heading, recommending an explicit identifier (`anchor-autogen-collision`, §16.2). Without one, no reference can point to the heading. Where a document has two headings `Fees`, `{{ref: fees}}` is therefore an Error (`ref-broken`), and neither heading is preferred: otherwise, a reference would move to the other section unnoticed when one of them is deleted.

**Document order**, in which this specification compares places in the combined document, is the body with its included files spliced in, then the attachment files in declared order.

### 5.6 Identifier Namespaces

All LegalDown identifiers share one format (§5.2) but live in separate **namespaces**. Uniqueness is enforced within a namespace; the same identifier text MAY appear in different namespaces without conflict, and each directive resolves only against its own namespace.

| Namespace | Members | Uniqueness | Resolved by |
|---|---|---|---|
| Anchor | Section identifiers (§5.2), item and paragraph anchors (§5.7), and attachment ids (§3.9) | Shared — unique across all | `{{ref:}}` (sections, items, paragraphs), `{{attach:}}` (attachment ids only) |
| Definition | `{{def:}}` identifiers (§7.2) | Unique among definitions | `{{term:}}` |
| Placeholder | `{{placeholder:}}` ids (§10.7) and `questions` ids (§T2) | Repeated placeholder ids denote the same logical blank; `questions` keys are unique | `{{placeholder:}}`, conditions (§T3), `{{choose:}}` (§T5) |
| Party | Party `id` values (§3.4) | Unique among all parties | `{{party:}}` |

**Rules:**

- Section identifiers, item and paragraph anchors (§5.7), and attachment ids share the anchor namespace because all are link targets in rendered output; collisions are Errors (§16.2, §16.10). Within the shared namespace, the directives remain type-specific: `{{ref:}}` MUST resolve only against section identifiers and item/paragraph anchors, and `{{attach:}}` only against attachment ids. A `{{ref:}}` whose target is an attachment id is an Error (`ref-targets-attachment`, §16.3) and renders as `[BROKEN REF: id]`
- Renderers MUST keep generated link targets unambiguous in output formats with a single anchor space (e.g., HTML) — for example by prefixing definition anchors (`def-services`) so they cannot collide with section anchors (`services`). The disambiguation scheme is implementation-defined; the source format is unaffected

### 5.7 Item and Paragraph Anchors

An explicit identifier MAY also be attached below heading level. Only comments may follow it (§11.4):

- To a **list item** — placed at the very end of the item's first paragraph, before any nested blocks. Permitted at any list nesting depth, but not in lists inside block quotes or tables, and not before the first heading
- To a **top-level paragraph** — a paragraph directly inside a section (not inside a list, block quote, or table, and not before the first heading), placed at the very end of the paragraph

In an attachment file, the attachment's title counts as the first heading (§12.2), so both are permitted from the start of the file.

```markdown
# Suspension {#suspension}

Provider may suspend the Services if:

- payment is overdue by more than thirty (30) days {#suspension-overdue}
- Client breaches confidentiality {#suspension-breach}
  - and the breach is material {#suspension-breach-material}
```

**Rules:**

- Item and paragraph anchors follow the identifier format and uniqueness rules of §5.2 and join the anchor namespace (§5.6); `{{ref:}}` resolves them like any other anchor
- The anchor marker is source-only and MUST NOT appear in rendered output
- A `{#id}`-like marker (text from an unescaped `{#` to the next `}` in the same block) in any other position (mid-paragraph, after another marker, in a table cell, on a block quote, before the first heading) is not an anchor and is treated as literal text; validators MUST emit a Warning, since it usually indicates a misplaced anchor. For text in braces that holds `when=`, §T3 applies instead. Neither applies inside code spans, code blocks, HTML comments, or the other contexts of §11.4, where anchor markers are not recognized at all

### 5.8 Changing Headings and Terms

An automatic identifier is made from the text of its heading or defined term. It changes with that text, and a heading loses it when another heading would receive the same one (§5.5).

A tool made for editing LegalDown documents MUST therefore update the references in the same change. Afterwards, whatever identifier was changed, every `{{ref:}}` and `{{term:}}` points to the same section, item, paragraph, or definition as before. If that was deleted, the reference points to nothing and becomes an Error, unless the author chooses another target. To achieve this, the tool:

- replaces the old identifier by the new one in the references; or
- writes the old identifier explicitly at its heading or definition, where that would otherwise have no identifier of its own; and
- writes a different identifier explicitly at any other heading or definition that would otherwise take over the identifier of a changed or deleted one

This applies in the document, its included files, its LegalDown attachment files, linked translations, whose explicit identifiers follow the primary (§14.2), and amendments that import the definition (§7.5). The tool MUST name the files it could not read or write, and say so if other documents may use the file that it changed. For a changed term, it SHOULD list every `{{term:}}` with a `label`, because the label holds the old wording, and the uses of the old term in plain words (§7.3).

**Changes by hand.** A person who edits the text without such a tool updates the references themselves. A reference that was missed is an Error (`ref-broken`, `term-undefined`), and the diagnostic SHOULD name a similar identifier that exists. No validator can see that a heading or term has taken over the identifier that another one had before. An explicit identifier avoids both: it does not change with the text.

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

- The identifier MUST be a section identifier or an item/paragraph anchor (§5.7). Attachments are referenced with `{{attach:}}` (§6.4).

> **Note:** The word before a reference ("Section", "Article", "Clause") is ordinary body text chosen by the author, while the number comes from the render-time numbering scheme (§13.1). Changing the scheme can make the author's word read unconventionally — e.g., "Section I.A" under the legal outline scheme, where "Article I.A" is customary. Authors SHOULD choose wording compatible with the schemes the document will render under; a style-template-supplied reference label is a Roadmap candidate (§19).

### 6.4 Attachment References

**Syntax:**

```markdown
{{attach: attachment-id}}
{{attach: attachment-id, label=text}}
```

**Examples:**

```markdown
The prices are in Schedule {{attach: pricing}}. Schedules {{attach: services}} and {{attach: pricing}} form part of this Agreement.

Služby jsou popsány v příloze č. {{attach: rozsah}}.

The {{attach: price-list}} applies.
```

With `number: B` for `pricing`, the first sentence prints "Schedule B". The author writes the word before the number, in the form that the sentence needs, as with `{{ref:}}`. The last attachment has no number, so its title is printed: "The Price List applies."

**Rendering rules:**

- Resolves to the `label` where one is written (plain text, §11.3 value rules), otherwise to the `number` of the attachment, otherwise to its `title`
- When a `number` is added to an attachment, every `{{attach:}}` to it without a `label` changes from the title to the number, so the author then adds the word before each of them, in all files of the document. No rule finds a missing word, nor a wrong one: where there is a Schedule 1 and an Exhibit 1, `Schedule {{attach: exhibit-1}}` prints "Schedule 1"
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
- The directive MUST be on the same line as the quoted span; only optional spaces or tabs (no line break) may appear between the closing quotation mark and the directive. If any other character intervenes, also that of another directive, the directive is not attached to that span. Emphasis markers directly after the closing mark, as in `**"Services"** {{def: services}}`, are the one exception
- A `{{def:}}` without a quoted span before it is an Error (`def-no-quoted-span`, §16.4) and declares nothing
- A `{{placeholder:}}` MUST NOT stand inside the quoted term (`def-term-variable`, §16.4): the term, and any identifier derived from it, must be the same whatever fills the blank. A definition with a written identifier is still declared, so that its uses draw no further Errors; one without declares nothing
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

- The closing mark is the mark that the directive follows. The opening mark is the nearest one before it, on the same line and in the same table cell, that the table allows for this closing mark. In `„Fees” or ”Costs” {{def:}}`, the term is `Costs`
- A mark counts only in text that phase 4 of §11.4 leaves as ordinary text: not in a directive, code span, comment, HTML tag, autolink, or link destination or title, and not when written with a backslash (`\"`) or as a character reference (`&quot;`)
- The directive has no quoted span (`def-no-quoted-span`, §16.4) in each of these cases:
  1. There is no opening mark
  2. Only whitespace stands between the marks
  3. The opening mark is `"` or `”` and directly follows, within its block or table cell, any character other than whitespace, `(`, `[`, `/`, `-`, `–`, `—`, `'`, `’`, `*`, or `_`. A directive, as in `{{placeholder: name}}"Services" {{def: services}}`, ends with `}`
  4. The text between the marks holds an odd number of the double marks `"`, `“`, `”`, `„`, `«`, `»`
- Cases 3 and 4 show that marks were nested or mixed, so that the term would be wrong: `"Company "Alpha" Ltd." {{def: company}}` would define `Ltd.`, and in `the "Fees" and the „Services" {{def: services}}`, the nearest `"` belongs to `"Fees"`. For quotation marks inside a term, use another pair, as in `« Contrat “Alpha” »`; write a single `"`, such as an inch mark, as `\"`. The diagnostic SHOULD name nested or mixed marks as a likely cause
- Single quotation marks do not define a term, because `’` is also the apostrophe. Inside a term they are ordinary characters, as in `"Client’s Data"`. Where a `{{def:}}` follows a single mark, as in `‘Services’ {{def: services}}`, the diagnostic SHOULD say that double marks are needed

**Identifiers:**

- Definition identifiers follow the same format rules as section identifiers (§5.2) and MUST be unique among definitions (§5.6). A definition identifier MAY equal a section identifier, as with a section "Services" and the term "Services"
- The identifier MAY be omitted; when omitted, implementations MUST auto-generate it from the defined term, as it would be printed, using the algorithm in §5.3 (e.g., `"Services" {{def:}}` → `services`)
- When the term changes, an automatic identifier changes with it, and the references MUST be updated (§5.8). Explicit identifiers are RECOMMENDED for stability, and are REQUIRED to disambiguate when two different terms would auto-generate the same identifier

Authors MAY collect stipulative definitions under a "Definitions" heading, but none is required.

A `{{term:}}` link leads to the place of the definition, the `{{def:}}` anchor.

### 7.3 Definition Reference

Defined terms are referenced using the `{{term:}}` directive:

```markdown
{{term: definition-id}}
{{term: definition-id, label=Custom Display Text}}
```

The optional `label` parameter specifies text to display in place of the defined term. This is useful when the defined term must appear in a grammatically inflected form (e.g., declension, conjugation, or other morphological variation required by the document's language).

**Examples:**

```markdown
Each party shall protect the {{term: confidential-info}} from unauthorized disclosure.

Provider shall deliver the {{term: services}} in accordance with the agreed specifications.

Client may suspend any single {{term: services, label=Service}} on ten days' notice.
```

In the last example, the defined term is "Services", and the label prints its singular. A label SHOULD be a grammatical form of the defined term. Other words, such as `label=Hosted Services`, look like a different term that the document does not define.

**Not every use needs the directive.** A document reads more easily when a term is marked once in each file, at its first use after the definition, and written in plain words after that. Validators do not check the uses in plain words, and a person who renames the term also changes those (§5.8). Where the style template highlights defined terms (§13.7), mark every use, because otherwise only some of them stand out.

**Rules:**

- Renderers MUST replace the directive with the `label`, if there is one, and otherwise with the defined term (§7.2), linked to the definition in formats that support it
- If the definition is not found, insert `[UNDEFINED: id]` and emit a validation error, except where §7.5 (amendments) or §17.2 (files not read) provides otherwise

### 7.5 Definition Resolution in Amendments

An amendment uses the terms of the agreement it amends without declaring them again. Its **earlier documents** are the file named in its `amends.file`, the file which that document names in its own `amends.file`, and so on. Together with the amendment they form the **chain**. A document that `amends.file` passes over (§3.8) is not part of it.

- The definitions of every earlier LegalDown document (`.lgd`, `.legaldown`, `.legal.md`) are **imported**, including those in its included files and LegalDown attachment files. Where several documents declare the same identifier, the latest document applies, and the amendment itself comes first. Within one earlier document, the first declaration applies
- Only definitions are imported. An earlier document is not validated again, its other identifiers do not join those of the amendment, and it is not rendered. A `{{term:}}` that resolves to an imported definition displays its term or the `label` as usual (§7.3), without a hyperlink. To introduce it in quotation marks, write them around the directive: `(the "{{term: agreement}}")`. They are ordinary text, which a style template does not remove
- A `{{def:}}` with the identifier of an imported definition replaces it. Validators MUST emit a Warning (`amend-def-override`, §16.8), so that this does not happen by accident
- A chain that returns to a document already in it is an Error (`amends-cycle`, §16.8)

**Files that were not read.** Where an earlier LegalDown document, or one of its included files or LegalDown attachment files, was not read, §17.2 applies to every `{{term:}}` whose identifier is not found, and the following paragraph does not.

**Terms that cannot be looked up.** The chain can end at a document whose definitions no tool can read: one in another format, such as PDF, or one that `amends` names only by `title`. A `{{term:}}` whose identifier is not found then depends on its `label`:

- With a `label`, the text to display is known. The renderer displays the label, and validators report `amend-term-unresolvable` (Info, §16.8) instead of `term-undefined`
- Without a `label`, there is nothing to display, so §7.3 applies: an Error (`term-undefined`) and `[UNDEFINED: id]`. Add a `label`, or write the term as ordinary text

Importing a definition lets tools check and display the term. Tools read only the files: they do not notice that an earlier amendment deleted the clause with the definition, or that a file was changed after signing. `amends.file` should therefore name the text as it was signed. Whether the term has the same meaning in the amendment is a legal question, which the amendment SHOULD answer in its text, as in "Terms not defined in this Amendment have the meaning given in the Agreement, as amended".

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
- The numbers written in an ordered list are neither 1, 2, 3, … nor all 1. Two paragraphs that begin with `15. ledna` and `30. června` are such a list, and both dates would be lost
- The content of an item begins with another list, as in `31. 12. 2026`
- An item contains a heading (§4.1), as in `1. # Fees`

The opposite accident is a list that is lost: a line that continues a paragraph and is indented too far is never a list item, so that the text below is printed as "The Provider shall: - host the platform":

```markdown
The Provider shall:
    - host the platform
```

Validators MUST emit the same Warning for a line that continues a paragraph outside block quotes and begins, after its indentation, with `-`, `+`, `*`, `1.`, or `1)`, then a space or tab, and then text. Such a line would begin a list if it were indented less. Another number, such as the day of a date, is not meant. The Warning is reported once for a paragraph, at the first such line.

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

### 8.4 Block Quotes

Block quotes are used for recitals, WHEREAS clauses, preambles, and quoted text. A block quote whose first line is `[!DRAFTING]` is a drafting note for whoever uses a template or draft, and never part of the final document (§T6).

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

Horizontal rules, which CommonMark calls thematic breaks (`---`, with an empty line before them, §4.1) MAY be used to visually separate major document divisions such as between the main agreement and schedules.

### 8.6 Comments

HTML-style comments are valid in LegalDown and MUST be stripped from all rendered output. They are notes to whoever edits the source; guidance meant for the user of a template is written as a drafting note (§T6), which is rendered in template views:

```markdown
<!-- Internal note: this clause was revised on 2026-01-15 per partner review -->

# Limitation of Liability {#liability-limitations}
```

Close every comment, and write no text after a comment on a line that begins with it. CommonMark treats a line that begins with `<!--` (after at most three spaces) as the start of an HTML block, which runs to the end of the line holding the next `-->`, or, when there is none, to the end of the document or of the enclosing list item or block quote. Markdown and directives in that block are not read (§8.7), so a mistake in a comment can spoil a clause, or print a private note. Each of the following is a validation Error (`comment-malformed`, §16.2):

- An HTML block that begins with `<!--` holds anything other than comments and whitespace. In `<!-- reviewed --> The fee is due under {{ref: fees}}.`, the reference would not be resolved. This Error replaces the `raw-html` Warning (§8.7) for that block
- An HTML block that begins with `<!--` holds a comment that is not closed within the block. An unclosed `<!-- TODO` would take in everything after it
- A heading, paragraph, or table cell holds an unescaped `<!--`, outside a code span or directive, that no `-->` closes within that heading, paragraph, or cell. In `The cap is five million. <!-- too low?`, the note would be printed

`<!-->` and `<!--->` count as comments that are not closed. Renderers MUST print a comment that is not closed, like other raw HTML, so that no clause is lost.

Write a comment on lines of its own between paragraphs, or after the text it concerns: `The fee is due in advance. <!-- reviewed -->`. Do not write one on an unindented line between the items of a list or the rows of a table, because it would divide the list or table. A literal `<!--` is written `\<!--`.

### 8.7 Inherited CommonMark Features

Because LegalDown is based on CommonMark (§1.3), documents may contain constructs to which this specification assigns no legal-drafting semantics. They are handled as follows:

- **Raw HTML** (inline or block), other than comments (§8.6): has no meaning. Renderers MUST print it as plain text, exactly as written but without comments, and validators MUST emit a Warning (`raw-html`, §16.2). So nothing is lost where a drafter writes a blank as `<Client name>`, which Markdown reads as a tag; the tag itself is probably a mistake, and a literal `<` is best written `\<`. An HTML block, such as the lines from `<div>` to the next blank line, is printed as one piece of text, and neither Markdown nor directives in it are recognized. Text between two inline tags is ordinary text.
- **Links** (`[text](url)` and autolinks, `<https://example.com>`): the address MUST begin with `https:`, `http:`, `mailto:`, or `tel:`, in any letter case; an autolink MAY also be an e-mail address. The address is read as CommonMark does, after backslash escapes and character references. Renderers MUST render such links as hyperlinks in formats that support linking. For any other address, such as `javascript:…`, `//host/page`, or `terms.html`, they MUST print only the text, and validators MUST emit a Warning (`link-address-invalid`, §16.2); refer to other parts of the document with `{{ref:}}` and `{{attach:}}`. This keeps a document from running code or opening files on the reader's computer. In print-oriented output, style templates MAY additionally print the address of a hyperlink (e.g., in parentheses or a note). A bare URL without angle brackets is plain text, as in CommonMark.
- **Link reference definitions** (`[label]: destination`, possibly spread over several lines): an Error (`link-definition`, §16.2). CommonMark leaves a definition out of the output, so a line such as `[Note]: TBC`, meant as text, would disappear without notice. Write links inline, as `[text](url)`, and escape the bracket where the line is text: `\[Note]: TBC`. A line such as `[Note]: see the annex` is ordinary text, because what follows the colon is not a destination
- **Code blocks**: text between two lines of ` ``` ` or `~~~` is printed as it is written, and directives in it are not recognized (§11.4). Two kinds of code arise by accident, and both are Errors (§16.2), anywhere in a file. Text that is indented by four or more columns, after an empty line or directly under a heading, is code in CommonMark (`code-indented`, reported at the first line of the block); begin the text further to the left. A code block that no closing line ends extends to the end of its list item, block quote, or file, and takes the text there with it (`code-unclosed`, reported at its first line). Otherwise, both are read as CommonMark does
- **Images** (`![alt](path)`): valid. The path follows the file-reference rules of §2.3; the image is rendered where the output format supports images and replaced by its alt text where it does not, or by `[NOT PROCESSED: image path]` where there is no alt text. A renderer that cannot load the file prints the same and emits the Warning `content-not-rendered` (§16.9). A missing image file is an Error (`image-file-missing`, §16.2)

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

- Tables MUST include a header row, and the header row and the separator row MUST each hold an unescaped `|`. Other lines do not form a table, although some Markdown programs read one in `| Fee |` above `---`, which is an underline (§4.1), or in `Fee` above `|---|` or `:-:`, which is ordinary text
- A row MUST NOT have more cells than the header row; a violation is an Error (`table-excess-cells`, §16.2). GFM leaves the excess cells out of the output, so their text would disappear without notice. The usual cause is an unescaped `|` in the text of a cell. A row MAY have fewer cells; the missing ones are empty
- Alignment MAY be specified using colons in the separator row
- A `|` inside a cell is written `\|`, also within a directive or a code span; an unescaped `|` always ends the cell (§11.4)
- Renderers SHOULD format tables professionally in PDF and DOCX output

---

## 10. Values and Blanks

### 10.1 Common Rules

The directives in this section represent values — dates, amounts, periods, names of parties — and blanks to be filled in. They enable renderers to format values consistently according to locale and style template settings, and validators to verify that values are well-formed.

The **active locale** used for formatting (date order, decimal and grouping separators, etc.) is a render-time setting — part of the style template or renderer configuration (style templates list the locale among their settings, §13.7) — not a frontmatter field. LegalDown documents do not declare a formatting locale. The underlying value (ISO date, numeric amount) is stored canonically, so only its display varies by locale.

**Language of formatted values.** Month names, unit names, and every other word a renderer adds to a value MUST be in the document's `language`, when it is declared (§3.2). The locale chooses only the region and the format within that language, for example American or British date order in an English document. A renderer that is given a locale in another language MUST NOT use it: it warns the user and formats the value for the document's `language`. A renderer that does not support the document's `language` MUST NOT fall back to the formats of another one. It renders values as the source writes them — `2026-06-01`, `10000 EUR`, `30 days`, with the English unit in the singular for exactly `1` and in the plural otherwise — and warns the user. These warnings concern the renderer and its settings, not the document, so they have no rule id.

The LegalDown source file is itself the canonical machine-readable representation of a document: all values are available by parsing the source. LegalDown defines no export or interchange format. An explanation of a value that is not to be printed is written as a comment (§8.6) or a drafting note (§T6).

**Numbers.** A number in a value is written with the ASCII digits `0` to `9`, optionally followed by `.` and more digits: `10000`, `10000.50`. It has no leading zeros, except the one in `0` and `0.50`, no grouping separators, and no sign. Implementations MUST handle it as decimal text and never round it. Renderers format it (§10.3) without changing its value. Where a value is refused because of a character that is easily overlooked, such as a no-break space or a space at the end of a quoted value, the diagnostic SHOULD name it.

### 10.2 Date Directive

The `{{date:}}` directive represents a calendar date inline in document text.

```markdown
This Agreement shall terminate on {{date: 2026-06-01}}.
```

**Rules:**

- The date value MUST be in ISO 8601 format (`YYYY-MM-DD`)
- The date MUST be a valid calendar date (e.g., `2026-02-30` is invalid)
- Renderers MUST format the date according to the active locale or style template settings (e.g., "June 1, 2026", "1 June 2026", "2026-06-01")
- A style template SHOULD NOT by default use an all-numeric format in which readers of the document's language could confuse the day and the month, such as "02/03/2026" in English. Customary unambiguous formats, such as "1. 2. 2026" in Czech or German, are fine

### 10.3 Money Directive

The `{{money:}}` directive represents a monetary amount inline in document text.

```markdown
Provider shall pay a penalty of {{money: 10000 USD}} for each day of delay.

The price is {{money: 0.085 EUR}} per unit.
```

**Rules:**

- The value is a number (§10.1), one or more spaces or tabs, and the currency: an ISO 4217 code of three capital letters, such as `USD`, `EUR`, `CZK`, or `GBP`. Anything else, such as `12 500 USD`, `$500`, `USD 500`, or `500 Kč`, is an Error (`money-invalid-amount`, §16.5). Reductions and credits are expressed in the surrounding prose, because an amount cannot be negative
- A number alone is an Error (`money-missing-currency`): LegalDown has no default currency, and a style template or renderer configuration MUST NOT supply one, because the same source would then state different debts under different styles
- The **recognized** codes are those of the current ISO 4217 list of currencies and funds (List One) when the implementation was released, precious metals such as `XAU` included, except `XTS` and `XXX`, which name no currency. A withdrawn code, such as `HRK`, is not recognized
- For three capital letters that are not a recognized code, validators MUST emit a Warning (`money-unknown-currency`), and renderers MUST render the amount followed by the code as written (e.g., "5,000 XBT"), without padding to minor units. A unit of value with a longer name, such as `USDT`, is written as ordinary text
- In many countries `12.500` means twelve thousand five hundred. Validators MUST emit a Warning (`money-amount-ambiguous`) for one to three digits that do not begin with `0`, a point, and exactly three digits, in a recognized currency whose minor unit has fewer than three decimals on that list. A code without a minor unit there, such as `XAU`, is not meant. Write `12500 EUR` or `12.50 EUR`.
- Renderers MUST format the amount according to the active locale or style template settings (e.g., "$10,000.00", "USD 10,000.00", "€500.00"): separators, currency symbol, and padding to the currency's minor unit, if it has one

### 10.4 Party Directive

The `{{party:}}` directive prints the `legal_name` of a party declared in frontmatter (§3.3).

**Syntax:**

```markdown
{{party: party-id}}
{{party: party-id, label=text}}
```

**Examples:**

```markdown
This Agreement is made between {{party: acme}} (the "Provider" {{def: provider}}) and {{party: beta}}
(the "Client" {{def: client}}).

Smlouva byla uzavřena mezi {{party: acme, label=společností Acme Corporation}} a {{party: novak, label=Petrem Novákem}}.
```

**Rules:**

- The `party-id` value MUST be the `id` of a party in the frontmatter `parties` list. A directive without a value, `{{party:}}`, or with one that is not an identifier breaks the same rule (`party-unknown`, §16.5)
- The optional `label` is printed instead of the `legal_name`. It is meant for grammatical forms of the name. It SHOULD be a name or a role of the same party, because no rule notices a label that names another one. For a role or a short name used throughout the document, define a term (§3.3)

### 10.5 Duration Directive

The `{{duration:}}` directive represents a period of time inline in document text.

```markdown
This Agreement shall remain in effect for {{duration: 12 months}}.

The cure period shall be {{duration: 2 weeks}}.
```

**Rules:**

- The value is a number (§10.1) with at least one digit other than `0`, one or more spaces or tabs, and a unit: `second`, `minute`, `hour`, `day`, `week`, `month`, or `year`, in lower case, in the singular or the plural, which mean the same. Where the text before the first space or tab, or the whole value if there is none, is not such a number, as in `0 days`, `30days`, or `ten days`, the Error is `duration-invalid-value`, and it is the only one. Otherwise, where what follows is not exactly one of these units, it is `duration-invalid-unit` (§16.5)
- The unit is a keyword, in English in a document of any language. Renderers print it in the document's language (§10.1): `{{duration: 30 days}}` in a Czech document is printed as "30 dnů"
- With `month` and `year`, the number MUST be written without a decimal point (`duration-invalid-value`). Write one and a half years as `18 months`
- `day` means a calendar day. For business days, write the period as text ("ten business days"), and define the term
- Renderers MUST NOT convert a duration to another unit: 30 days is not 1 month, and 24 hours is not 1 day
- A renderer cannot know the grammatical case that a sentence needs. Czech, for example, has "4 hodiny" but "do 4 hodin". Where the printed form does not fit, write the duration as ordinary text
- Renderers MUST format the duration according to the active locale or style template settings (e.g., "12 months", "30 days", "4 hours", "1 year")

### 10.6 Text Directive

The `{{text:}}` directive prints its value character for character. It is needed only where Markdown would change ordinary text:

```markdown
The crate measures {{text: 2*3*4 m}}.
```

Written as ordinary text, `2*3*4` would lose its asterisks and print the 3 in italics.

**Rules:**

- After parsing (§11.3), renderers MUST print the value unchanged. Nothing in it is formatting, a reference, or a value to be formatted
- A directive without a value is an Error (`text-invalid`, §16.5), and so is a value that holds the beginning of a directive: `{{`, a name, and `:`
- `{{text: ""}}` is valid and prints nothing. Assembly writes it for an empty phrase where Markdown would read the line differently without it (§T7.3)

### 10.7 Placeholder Directive

The `{{placeholder:}}` directive represents a fillable inline blank. Placeholders are declared directly where they are used and MUST NOT require any separate frontmatter declaration. They appear in document text and MAY also appear as quoted string values in frontmatter (see §3.10).

**Syntax:**

```markdown
{{placeholder: placeholder-id}}
{{placeholder: placeholder-id, type=text}}
{{placeholder: placeholder-id, type=date}}
{{placeholder: placeholder-id, type=money, currency=EUR}}
{{placeholder: placeholder-id, type=duration, unit=months}}
```

**Examples:**

```markdown
The purchase price shall be {{placeholder: purchase-price, type=money}}.

Delivery by {{placeholder: delivery-date, type=date}}.

Governed by the laws of {{placeholder: governing-jurisdiction}}.
```

**Rules:**

- The `placeholder-id` value MUST follow the identifier format (§5.2)
- The `type` parameter is OPTIONAL; if omitted, implementations MUST treat it as `text`
- Implementations MUST support placeholder types `text`, `date`, `money`, and `duration`
- Additional type-specific parameters MAY be provided when defined for the selected `type`; for `type=money`, `currency` MAY be provided using an ISO 4217 code: one that is not recognized draws a Warning, and one that is not three capital letters an Error (`placeholder-unknown-currency`, §16.5); for `type=duration`, `unit` MAY be provided using a unit from §10.5, and any other is an Error: `old-syntax` for a code of an earlier version (§16.13), otherwise `duration-invalid-unit` (§16.5). A `currency` or `unit` on a placeholder of another type is ignored for rendering and draws the Warning `directive-unknown-param` (§16.2)
- Multiple occurrences using the same `placeholder-id` refer to the same logical blank
- All occurrences of the same `placeholder-id` MUST have the same type
- The occurrences of a `placeholder-id` that fix a `currency` (for `type=money`) or a `unit` (for `type=duration`) MUST all fix the same one, because one blank cannot hold two currencies or units; a conflict is an Error (`placeholder-type-inconsistent`)

**Where a blank may stand.** A `{{placeholder:}}` may stand anywhere in body text (for headings, see §4.2), next to any character: `„{{placeholder: name}}“`, `**{{placeholder: name}}**`, `AT&{{placeholder: name}}`. Two cases are Errors (`insertion-boundary`, §16.5):

- It stands in the address or title of a link or image, in an autolink, or in raw HTML (§8.7). It is not recognized there (§11.4) and could never be filled
- In its paragraph or table cell, `](`, or `<` directly followed by an ASCII letter or `/`, stands before it, and is neither written with a backslash (`\]`, `\<`) nor part of a complete autolink, tag, comment, code span, or directive, or of a complete link or image from its `](` to its `)`. An answer could complete the link or tag, as in `[terms](https://example.com "See {{placeholder: x}}`

---

## 11. Directives

All LegalDown-specific extensions use double-brace directive syntax `{{directive: argument}}` to clearly distinguish them from standard Markdown and avoid ambiguity. This section defines the directive vocabulary (§11.1), the formal syntax shared by all directives (§11.2), value quoting (§11.3), and where directives are recognized (§11.4).

### 11.1 Overview

| Directive | Purpose |
|---|---|
| `{{ref: id}}` | Cross-reference to section |
| `{{def: id}}` | Mark the preceding quoted term as a definition (`id` optional; auto-derived from the term when omitted) |
| `{{term: id}}` | Reference a defined term |
| `{{date: YYYY-MM-DD}}` | Inline date value |
| `{{money: amount CURRENCY}}` | Inline monetary amount |
| `{{party: party-id}}` | Full legal name of a party |
| `{{duration: number unit}}` | Inline period of time |
| `{{text: value}}` | Text printed character for character |
| `{{placeholder: placeholder-id}}` | Inline fillable blank (defaults to `type=text`) |
| `{{include: path}}` | Include external file |
| `{{attach: id}}` | Reference a declared attachment |
| `{{choose: question-id, value=text, ...}}` | Inline choice between plain-text phrases by a template answer (§T5) |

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
- The entire directive MUST appear on a single line
- A directive takes **at most one positional value**, which MUST precede all named parameters
- An argument is a **named parameter** if and only if it begins with a `parameter-name` immediately followed by `=` (no intervening spaces or tabs); every other argument is positional. An unquoted positional value whose text would match that pattern MUST be written as a quoted value (§11.3) to avoid misinterpretation
- A directive ends at the first `}}` after its `{{` that is not inside a quoted value. A third brace is ordinary text: `{{term: fees}}}` is the directive `{{term: fees}}` followed by `}`
- Named parameters are **order-insensitive**
- A directive MUST NOT contain the same named parameter more than once — a directive that does is malformed (§11.4), and the diagnostic SHOULD name the parameter
- A named parameter whose name is not defined for the directive MUST be ignored for rendering and reported as a validation Warning
- Which arguments a directive requires or permits — and any constraints on their values beyond this grammar — are defined in that directive's own section (§6, §7, §10, §12, §T5)

### 11.3 Value Quoting

Any positional value or named-parameter value MAY be enclosed in straight double quotes (U+0022). Quoting is part of directive syntax, not of the value: after parsing, a quoted and an unquoted spelling of the same value are indistinguishable, and all other rules apply to the decoded value. `""` is an empty value; nothing at all, as in `{{text:}}`, is no value. A named parameter without a value, as in `label=`, makes the directive malformed (§11.4).

Quoting exists to carry characters that are otherwise directive syntax:

```markdown
{{text: "2*3*4 m, crated"}}

{{party: sjc, label="Smith, Jones & Co."}}
```

**Rules:**

- A value whose first character other than a space or tab is `"` MUST be parsed as a quoted value. If its closing quote is missing, the directive is malformed (§16.2) — it never falls back to an unquoted parse
- A **quoted** value MAY contain commas, the sequence `}}`, `=`, and leading or trailing spaces (all preserved exactly)
- Within a quoted value, `\"` denotes a literal double quote and `\\` denotes a literal backslash; the `escape` alternative is matched preferentially over `quoted-char`. A backslash followed by any other character is not an escape sequence — it is an ordinary `quoted-char` and is preserved as written (e.g., `{{text: "C:\Users\doe"}}` is valid, and the value is `C:\Users\doe`)
- A quoted value MUST be terminated by a closing `"` on the same line, followed only by optional spaces and tabs and then `,` or `}}`; anything else makes the directive malformed (§16.2)
- A `label` is plain text: renderers print it character for character, and `*` or `_` in it is not formatting. It cannot contain a directive; `{{` followed by a name and `:` in it is an Error, and so is an empty `label`, which would print nothing (`label-invalid`, §16.5)
- Only the straight double quote (U+0022) delimits quoted values. Typographic quotation marks (`“ ” „ « »` etc.) are ordinary value characters — validators MUST emit a Warning when an unquoted value begins with one, since it usually means an editor auto-curled an intended quote

### 11.4 Recognition Contexts and Escaping

Directives are recognized in body text — paragraphs, list items, table cells, and block quotes — and in frontmatter only as specified in §3.10. In a heading (§4.2), an unescaped `{{` followed by a directive name and `:` is the Error `heading-not-plain` (§16.2), whether or not the directive is complete or known. No other rule about directives applies to it, and it has the effect and the extent of a malformed directive (below).

Directives are **not** recognized inside:

- Inline code spans (`` ` ``)
- Code blocks (§8.7)
- HTML comments (`<!-- -->`) — their content is stripped from output regardless (§8.6)
- Other raw HTML (§8.7) — an HTML block, or an inline tag itself, such as the attribute in `<a title="...">`; the text between two inline tags is ordinary text, where directives are recognized
- Link reference definitions, which are themselves an Error (§8.7)
- Autolinks, and link and image destinations and titles

In those contexts, directive-like text is literal text. A `{{placeholder:}}` or `{{choose:}}` in raw HTML or in a context of the last item could never be filled, so it is the Error `insertion-boundary` (§10.7). Any other directive in a context of the last item would become part of a URL or title, and validators report it as `brace-stray` (§16.2). The same exclusion applies to anchor and condition markers (`{#id}`, `{when=...}`, §5.2, §5.7, §T3): such a marker appearing in one of these contexts is not an anchor or condition, does not enter the anchor namespace, and MUST NOT trigger the misplaced-anchor Warning of §16.2. Drafting notes (§T6) are block quotes, so directives inside them are recognized.

**Processing order.** Markdown and LegalDown constructs can overlap: a backtick inside a directive value, a `|` inside a directive in a table. So that every implementation reads such text the same way, the result MUST be that of the following phases, applied to each file in this order, however an implementation is built:

1. **Frontmatter** is separated from the body (§3.1).
2. **Blocks.** The body is divided into blocks — headings, paragraphs, lists, block quotes, tables, code blocks, HTML blocks — as CommonMark and the GFM table extension define, except for underlined headings (§4.1) and for tables without `|` in the header row or the separator row (§9.1). Directives and markers are ordinary text in this phase: they never change which block a line belongs to.
3. **Table cells.** A table row is divided into cells at every `|` that is not directly preceded by a backslash, even inside a directive or a code span. In each resulting cell, every `\|` is then replaced by `|` before anything else in the cell is read, so in a table `{{text: "a\|b"}}` has the value `a|b`. A backslash directly before a `|` always escapes it, however many backslashes precede it: `\\|` does not end a cell.
4. **Inline scan.** The text of each heading, paragraph, and table cell is read from left to right as CommonMark defines, with one addition: an unescaped `{{` followed by a directive name and `:` begins a directive. Among backslash escapes, code spans, HTML comments and tags, autolinks, and directives, **whichever starts first wins**, and the text it covers is not read again, so it can neither open nor close another construct. In ``{{text: a`b}} and `c` ``, the first backtick belongs to the directive and only `c` is a code span; in `` `{{ref: x}}` `` there is no directive. A backtick that opens no code span, because no matching backtick follows, is ordinary text. The destination and title of a link or image are found where CommonMark finds them, directly after the `]` that closes the link text, and directive-like text there counts as the characters it is written with. So `[rules](<https://example.com/{{ref: scope}}>)` is a link whose destination holds no directive, while `[rules](https://example.com/{{ref: scope}})` is not a link at all, because a destination without angle brackets cannot hold a space; its directive is recognized.
5. **Markers.** An anchor or condition marker (§5.2, §5.7, §T3) is recognized at the end of its heading or paragraph (in a list item, of the item's first paragraph, §5.7), with or without a space before it, in text that phase 4 left as ordinary text. Comments after it are ignored, as in `The fee is fixed. {#fee} <!-- agreed -->`.
6. **Remaining inline constructs** — emphasis and character references — are resolved as CommonMark defines. For the emphasis rules, a directive counts as the characters it is written with, so it begins with the punctuation character `{` and ends with `}`.

A character reference never forms part of a directive or marker: `&#123;&#123;` is literal text.

**Escaping a literal `{{`:** LegalDown inherits CommonMark backslash escapes for punctuation, so escaping the first brace (`\{`) prevents the sequence from forming a directive opener — `\{{ref: x}}` renders as the literal text `{{ref: x}}`.

**Opener commitment:** In a recognized context, an unescaped `{{` immediately followed by a `name` and `:` begins a directive. The directive is **malformed**, which is an Error (`directive-malformed`, §16.2), if either:

- it cannot be completed according to the grammar (§11.2) on the same line (in a table, within the same cell), for example because a quoted value is not terminated. It then extends to the end of the line or cell, but not over a marker (§5.2, §5.7, §T3) that ends its heading, paragraph, or list item; or
- it is complete, but has a positional value after another value or parameter, usually because of an unquoted comma, as in `{{party: sjc, label=Smith, Jones & Co.}}`; or it repeats a parameter, or has one without a value, as in `label=`. It then ends at its `}}`.

A malformed directive has no effect. It declares and uses nothing, no other rule about directives applies to it, and renderers MUST show `[INVALID DIRECTIVE: name]` in place of its whole extent. The rest of the document is checked as if the directive were not there: a term that it was to define is undefined.

In a recognized context, an unescaped `{{` **not** followed by a `name` and `:` is literal text; validators MUST emit a Warning (`brace-stray`, §16.2), since stray double braces usually indicate a typo. Reading continues at its second brace, so `{{{ref: fees}}}` holds the directive `{{ref: fees}}` between two ordinary braces. The Warning is reported once for a run of braces.

### 11.5 General Directive Rules

- Directives are case-sensitive — always lowercase
- A `label` parameter (or any other display override) never suppresses a failure marker: when a directive's target cannot be resolved, the applicable bracketed marker and its validation diagnostic take precedence over the override, so a broken reference can never render as though it resolved. The one exception is a `{{term:}}` in an amendment whose earlier documents end at one that no tool can read, such as a PDF: there the label is displayed (§7.5)
- A directive without the value that it needs, as in `{{ref:}}`, draws the Error for a value that is not found or not valid, such as `ref-broken`, `term-undefined`, `attach-undeclared`, `date-invalid`, or `include-file-missing`. The marker then names nothing: `[BROKEN REF]`
- An unknown directive (well-formed per §11.2, but with a name this specification does not define) is a validation **Error**. Renderers MUST replace it with `[UNKNOWN DIRECTIVE: name]` — consistent with the other bracketed failure markers — and MUST NOT print the directive source verbatim into rendered output (a typo like `{{trem: services}}` must never leak into an executed document)
- When the document declares a `legaldown` version newer than the implementation supports (§3.2), validators SHOULD report unknown directives as Warnings rather than Errors — they may be constructs introduced by the newer version, and §3.2 promises processing does not fail solely on an unknown version; the `[UNKNOWN DIRECTIVE: name]` rendering marker still applies

---

## 12. Included Files and Attachment Files

### 12.1 Syntax

File inclusion inserts the content of another LegalDown file at the position of the directive, for example a standard clause that several contracts use:

```markdown
# Payment {#payment}

The Client pays within {{duration: 30 days}}.

{{include: clauses/late-payment.lgd}}

# Term {#term}
```

The file `clauses/late-payment.lgd`:

```markdown
## Late Payment {#late-payment}

Overdue amounts bear interest at the statutory rate.
```

A long contract MAY consist of one file per chapter. The main file then holds the frontmatter, the preamble, and the includes, and each chapter begins with its own `#` heading. A chapter that uses shared clauses keeps its heading in the main file, followed by an `{{include:}}` for each of its parts, which begin with `##`.

- An `{{include:}}` MUST be the only content of a top-level or preamble paragraph of the main file, apart from a condition (§T3) and comments (§8.6). In a sentence, list item, table, or block quote, or together with a second `{{include:}}` in one paragraph, it is an Error (`include-not-alone`, §16.11). Two includes that follow each other are separated by a blank line
- An included file or an attachment file MUST NOT contain an `{{include:}}` (`include-nested`, §16.11)
- An `{{include:}}` that breaks one of these rules is not expanded, and a renderer shows the marker of §17.2 in its place. Its file is not part of the document through it: that is no use of the file (§12.2), and `check-not-performed` does not mention it. In an included file or an attachment file, every `{{include:}}` is reported as `include-nested`, wherever it stands, and not as `include-not-alone`
- The paragraph of an `{{include:}}` is replaced by the file, so it takes no anchor: a marker holding `#id` there is literal text, and the `{{include:}}` does not stand alone.

### 12.2 Fragments

An included file and a LegalDown attachment file follow the same model: each is a **fragment**, body text without frontmatter, and not a document of its own. It uses the definitions and the metadata of the main document.

- It MUST be a LegalDown file (`.lgd`, `.legaldown`, or `.legal.md`). Other formats can only be attached (§12.4)
- It MUST NOT contain frontmatter (`fragment-has-frontmatter`, §16.11)
- It is used only once in a document, as an included file or as an attachment, because its definitions and identifiers would otherwise exist twice (`fragment-repeated`, §16.11). The later use is not expanded; a renderer shows the marker of §17.2 there
- The first heading of an included file MUST be exactly one level below the heading above its `{{include:}}` in the main file, or level 1 where no heading stands above it. In an attachment file, the `title` counts as the level 1 heading, so the first heading is `##`. No heading in the file may have fewer `#` than its first one (`fragment-heading-level`, §16.11). Heading levels are never adjusted: a file with `##` cannot be included under `## Fees`, where its heading would open a section beside Fees instead of a part of it
- Every file is read on its own, as a complete Markdown text. The content of an included file then takes the place of the paragraph, and the result, with the attachment files, is the **combined document**, on which sections, identifiers, and numbering are based. A list, a code block, or any other construct therefore never continues from one file into the next: a list at the end of an included file and a list after the `{{include:}}` are two lists
- A `{{def:}}` in the file declares a term for the whole document

As every file keeps the rules for headings on its own (§4.1), the combined document keeps them too, whichever included files are present.

**Text after an included file.** A section ends at the next heading. Text after an `{{include:}}` therefore belongs to the last section that the included file opened, which the author of the main file does not see there:

```markdown
# Payment {#payment}

{{include: clauses/late-payment.lgd}}

All amounts are exclusive of VAT.
```

The last sentence is part of 1.1 Late Payment, not of 1. Payment. Where an included file contains a heading, no text SHOULD stand between the end of that file and the next heading of the combined document, neither in the main file nor at the start of a file included after it. Comments, drafting notes, and thematic breaks are not text here. Otherwise validators MUST emit a Warning (`include-text-after`, §16.11). Such text belongs before the `{{include:}}` or into the included file.

### 12.4 Attachment Files

A LegalDown attachment file is a fragment (§12.2), declared in `attachments` (§3.9). Its content is held to the same rules as the main body:

- The `title` takes the place of a level 1 heading. It has no section identifier, because the attachment `id` identifies it; it takes no part in auto-generated identifiers (§5.5); and the rules for heading text do not apply to it
- Everything in the file lies in a section, so an attachment has no preamble (§4.4): items and top-level paragraphs before the first `##` MAY carry anchors (§5.7)
- Every check of §16 that concerns body content applies to the file, and its diagnostics name the file and the line in it. Checks that compare identifiers or count uses work on the combined document.
- Its sections are numbered on their own (§13.8)

**Example attachment file (attachments/service-description.lgd):**

(assumes the parent document declares `{{def: services}}` and `{{def: business-hours}}` in its body)

```markdown
Provider shall deliver the following {{term: services}}:

- Platform hosting and maintenance
- Technical support during {{term: business-hours}}
- Monthly performance reporting

## Service Levels {#service-levels}

Provider shall maintain system uptime of 99.9% measured monthly.
Response time for critical issues shall not exceed {{duration: 4 hours}}.
```

**Non-LegalDown attachment files:**

- Validators check that the file exists but perform no content validation
- Renderers show that the attachment belongs to the document, as §13.8 defines

---

## 13. Rendering

### 13.1 Section Numbering

Because LegalDown source contains no hardcoded numbers, renderers MUST generate all section numbering at render time. Numbering MUST follow the heading hierarchy (`#`, `##`, `###`, etc.).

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

The preamble is not a section (§4.4): its paragraphs are not numbered, and its list items take no section-qualified numbers. Text after an included chapter belongs to the last section of the chapter instead.

### 13.3 Reference Resolution

When rendering `{{ref: id}}`:

1. Locate the target by its identifier
2. Determine the target's designation under the active numbering scheme and style template, as defined below
3. Replace the directive with the designation (e.g., "3.2")
4. Create a hyperlink to the target in formats supporting links
5. If the target is not found or has no designation, insert `[BROKEN REF: id]` and emit a validation Error (`ref-broken`, `ref-not-enumerated`, §16.3). A target that may lie in a file that was not read is treated as §17.2 defines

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

**Ambiguous references.** Two lists in one section both begin with (a), so "Section 3(a)" can mean two items. Renderers MUST emit a Warning (`ref-ambiguous`, §16.3) for a `{{ref:}}` whose rendered designation is also that of another section, numbered paragraph, or list item, whether or not that place has an anchor. The answer depends on the style template: where paragraphs are numbered, the two items are 3.1(a) and 3.2(a), and nothing is ambiguous. The designation includes the title added to a reference between the main body and an attachment (below); without a title, only places in the same scope are compared. To resolve the ambiguity, join the lists, give one of them a subsection of its own, or number the paragraphs.

**References between the main body and attachments:** the main body and each attachment number their sections separately (§13.8), so a number alone would be ambiguous. When a reference and its target lie in different scopes, the renderer MUST add the target's scope in parentheses after the designation: the attachment's `title` when the target lies in an attachment, or the document's `title` when it lies in the main body. The number comes first, so that it follows the author's own word, and no word is generated:

| Source | Target | Rendered |
|---|---|---|
| `Section {{ref: service-levels}}` | Section 2 of an attachment | Section 2 (Schedule A: Service Description) |
| `item {{ref: hosting}}` | An item before the first heading of an attachment | item (a) (Schedule A: Service Description) |
| `Section {{ref: payment}}`, in an attachment | Section 5 of the main body | Section 5 (Master Service Agreement) |

Within the same scope, the plain designation is used. In an attachment, a reader may take "Section 3" for a section of the main body, so authors SHOULD write "Section 3 of this Schedule". Because the title is added, authors SHOULD NOT write it after the reference as well.

### 13.4 Values

Every other directive is rendered as its own section defines (§6.4, §7.3, §10, §T5, §T8). Values are formatted in the document's language and never converted or rounded.

### 13.5 Failure Markers

A directive that cannot be rendered is replaced by a marker, whatever its `label` says (§11.5), and the Error is reported:

| Error | Marker |
|---|---|
| `ref-broken`, `ref-targets-attachment`, `ref-not-enumerated` | `[BROKEN REF: id]` |
| `attach-undeclared` | `[UNKNOWN ATTACHMENT: id]` |
| `term-undefined` | `[UNDEFINED: id]` |
| `date-invalid` | `[INVALID DATE: value]` |
| `money-invalid-amount`, `money-missing-currency`, and `old-syntax` in a `{{money:}}` | `[INVALID AMOUNT: value]`, or `[INVALID AMOUNT]` where the value is empty |
| `duration-invalid-value`, `duration-invalid-unit`, and `old-syntax` in a `{{duration:}}` | `[INVALID DURATION: value]`, or `[INVALID DURATION]` where the value is empty |
| `party-unknown` | `[UNKNOWN PARTY: id]`, or `[UNKNOWN PARTY]` where the directive has no value |
| `text-invalid` | `[INVALID TEXT: value]`, or `[INVALID TEXT]` where there is no value |
| `placeholder-id-malformed`, `placeholder-type-invalid`, `placeholder-type-inconsistent` where the types differ, and a `currency` or `unit` that draws an Error | `[INVALID PLACEHOLDER: id]`, or `[INVALID PLACEHOLDER]` where no id can be read |
| `choose-invalid` | `[INVALID CHOICE: question-id]`, or `[INVALID CHOICE]` where no id can be read |
| `directive-unknown` | `[UNKNOWN DIRECTIVE: name]` |
| `directive-malformed`, `label-invalid` | `[INVALID DIRECTIVE: name]` |

Where the directive has no value, the marker has no colon and nothing after it, as in `[BROKEN REF]` (§11.5). For targets that may lie in a file that was not read, §17.2 applies, and for terms of an amendment, §7.5. An unrecognized currency draws a Warning, and the value is printed (§10.3).

A `{{placeholder:}}`, also in frontmatter, is rendered as a visible blank, such as `[_____]`. A renderer that cannot show one MUST print `[TBD: id]`.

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
- Signature block layout, and whether signature blocks are printed (§2.2)
- Locale for value formatting (date order, number and decimal separators, currency display) — within the document's language, and never a default currency (§10.1, §10.3)
- Labels for template views — drafting notes and conditional units (§T6, §T8) — so that they follow the document's language

Style templates SHOULD be defined in a separate configuration file (e.g., YAML or JSON) completely independent of document content. The same LegalDown source SHOULD render correctly with any compatible style template.

A renderer that leaves out the parties block (§3.6), or the signature blocks of a document with parties that sign (§2.2), MUST tell its user, since the text may rely on them, as in "at the address stated in this Agreement". The message concerns the renderer and its settings, not the document, so it has no rule id.

### 13.8 Attachment Rendering

Attachments are rendered after the main document body, in the order declared in frontmatter.

**Rendering rules:**

- The renderer outputs the attachment `title` as the attachment heading — verbatim, with no generated labels
- A separator (e.g., horizontal rule, page break) SHOULD be inserted before each attachment
- **Numbering restarts in every attachment.** The `title` is not numbered. The `##` headings of an attachment are numbered as the level 1 headings of the main body are (1, 2, 3, …), its `###` headings as level 2 headings (1.1, 1.2, …), and so on. The main body and other attachments have no effect on these numbers
- Text before the first heading of an attachment has no section number, so the designation of an item or paragraph there is its path or number alone, such as "(a)". For §13.2, the attachment counts there as a section, and its `##` headings as the subsections
- **A non-LegalDown attachment is part of the document, so its absence MUST NOT go unnoticed.** In its declared position, the renderer inserts the file's content, if it can, or a **slip sheet**: a page or block that shows, below the title, the last component of the `file` path, and no generated words, which could be in the wrong language. A style template MAY turn slip sheets off; the renderer MUST then emit the Warning `content-not-rendered` (§16.9), which names each attachment left out of the output
- Where the content of a LegalDown attachment is not read, §17.2 says what stands in its place

---

## 14. Bilingual Documents

### 14.1 Overview

LegalDown supports bilingual and multilingual contracts via **separate files** — one document per language, with metadata linking them.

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
- Linked translation files MUST use identical section and definition identifiers, and declare the same set of languages (each file's `language` plus its `translations` keys)
- An item or paragraph anchor used in several linked files SHOULD stand in the same place in each, since a party may cite "Section 3(b)" from any language version. The place of a paragraph is its section and its position among the top-level paragraphs there. The place of a list item is its section, the position of its outermost list among the top-level lists there, and the position of each item on the way down to it. Validators MUST emit a Warning (`translation-position-mismatch`, §16.7) where the places differ.
- These rules cover attachments too. Linked files MUST declare the same attachment ids in the same order. Where the attachments under one id are LegalDown files in both languages, they are compared like the documents themselves. Titles and file paths may differ by language
- No rule compares what the versions say. Whether amounts, dates, and parties are the same in each is for a person to check
- Linked templates MUST also match as §T9 requires
- Cross-references resolve to section numbers (same in both versions)

**Primary and translations:**

- The **primary** document is the linked file whose `language` equals the declared `authoritative` language. `authoritative` therefore names the version that prevails, and the body says so too (§3.2)
- Without `authoritative`, no version is declared to prevail, and implementations MUST NOT treat one as if it did. This is right where all versions are equally authentic. In that case every heading and `{{def:}}` in every version SHOULD carry an explicit identifier, because there is no primary to take it from
- Identifiers originate in the primary — including any auto-generated there (§5.3 is deterministic, so tooling can compute them) — and are mirrored into each translation **explicitly**. A heading of the primary that receives no automatic identifier (§5.5) therefore needs an explicit one. Updating a translation means mirroring the primary's structural change under the same identifier and translating the text
- In a translation file, its included files, and its LegalDown attachment files, every heading and every `{{def:}}` MUST therefore carry an explicit identifier (its counterpart's identifier from the primary). Auto-generation MUST NOT be relied upon in translation files — translated text would produce different identifiers and break the matching rules above
- When `authoritative` is absent, there is no primary: validators check the linked files symmetrically and MUST emit a Warning about auto-generated identifiers in any linked file

## 15. Templates

A **template** is a document that declares `questions`, holds a condition (`{when=...}`, or `when` in an attachment), or a `{{choose:}}` directive. With a set of answers, it is assembled into an ordinary document. A **draft** is a document that is no template but holds blanks (`{{placeholder:}}`, §10.7) or drafting notes (`> [!DRAFTING]`, §8.4). A document that is neither is **final**; §16.12 checks that.

[LegalDown Templates](legaldown-templates.md) defines templates, drafting notes, and assembly, also that of a draft. It is a part of this specification and has the same version. Its sections are cited as §T1, §T2, and so on, and its rules (§T10) are checked in every document. Everything in this document applies to templates as well; §T1.2 lists where a template differs.

"Template" never means the style template (§13.7), which holds settings for presentation.

---

## 16. Validation

### 16.1 Validation Levels and Rule Identifiers

Validators MUST categorize issues at three levels:

- **Error** — Prevents rendering or indicates broken document (MUST be reported)
- **Warning** — Potential issue that should be reviewed (MUST be reported by default; a user MAY turn off or filter a Warning)
- **Info** — Suggestion for improvement (MAY be reported)

**Rule identifiers.** Every check in §16.2–§16.13 and §T10 carries a **rule id** — a stable, lowercase identifier in the same format as every other LegalDown identifier, `[a-z][a-z0-9-]*` (§5.2). Rule ids identify a check independently of where it sits in this document, so that section renumbering never invalidates a reference to a rule. A file that an implementation refuses because of its encoding or extension (§2.1) is not read as a document, so no rule applies to it.

- Implementations SHOULD include the rule id in their diagnostic output (§16.9), enabling users to suppress, escalate, or filter a specific check consistently across tools
- Rule ids are **stable**: once assigned, an id is not renamed or reused for a different check. A check that is removed retires its id permanently
- This specification defines the meaning and severity of each rule, and says where only a renderer or an assembly reports it, but **not** the wording of any diagnostic message — message text is an implementation concern
- Implementations MAY define additional checks of their own. Ids for such checks MUST be namespaced with a prefix ending in a hyphen (for example `acme-house-style`) to avoid collision with ids this specification may assign later

### 16.2 Structure Validation

| ID | Check | Level |
|---|---|---|
| `heading-skip` | The first heading of the main file is level 1, and heading levels do not skip within a file (§4.1) | Error |
| `heading-not-plain` | Heading text holds no directive and no Markdown formatting (§4.2) | Error |
| `heading-depth` | Heading depth does not exceed level 5 | Error |
| `heading-underlined` | No heading is formed by a line of `-` or `=` under text (§4.1) | Error |
| `anchor-duplicate` | Section identifiers and item and paragraph anchors are unique within the combined document: the main file, its included files, and its LegalDown attachment files (§5.6). Reported at the later one in document order (§5.5) | Error |
| `anchor-misplaced` | No `{#id}`-like marker stands where it is not an anchor (§5.7), or without text before it | Warning |
| `anchor-autogen-collision` | No heading without an explicit identifier shares its automatic identifier with another heading or an explicit identifier (§5.5). Reported at each heading that receives none for this reason | Warning |
| `anchor-lossy-slug` | Auto-generated identifier lost non-transliterable letters or digits (§5.3 — explicit identifier recommended) | Warning |
| `anchor-format` | Section identifiers, item and paragraph anchors, definition identifiers, and attachment ids follow the identifier format (§5.2) | Error |
| `heading-hardcoded-number` | No heading begins with a number of its own (§4.2) | Warning |
| `directive-malformed` | Directives follow the grammar (§11.2–§11.4) | Error |
| `directive-unknown` | The directive name is defined by this specification (§11.5; Warning in the cases named there) | Error |
| `directive-unknown-param` | Named parameter not defined for the directive (ignored for rendering) | Warning |
| `brace-stray` | No unescaped `{{` in body or heading text stands where it begins no directive, and no directive stands in an autolink or in a link or image destination or title (§11.4) | Warning |
| `value-curly-quote` | Unquoted directive value begins with a typographic quotation mark (possible auto-curled quote) | Warning |
| `path-not-relative` | File-reference paths are relative, and carry no URI scheme, drive letter, or backslash (§2.3) | Error |
| `path-outside-root` | File-reference paths resolve within the document root, when one is configured; where a file is read or looked for, also after symbolic links are followed (§2.3) | Error |
| `image-file-missing` | The file of every image exists (§8.7) | Error |
| `comment-malformed` | Every comment is closed, and an HTML block that begins with `<!--` holds only comments and whitespace (§8.6) | Error |
| `code-indented` | No text is code because of its indentation (§8.7) | Error |
| `code-unclosed` | Every code block has a closing line (§8.7) | Error |
| `list-suspicious` | No list looks accidental, and none looks lost (§8.2) | Warning |
| `link-address-invalid` | The address of every link begins with `https:`, `http:`, `mailto:`, or `tel:`, or is the e-mail address of an autolink (§8.7) | Warning |
| `link-definition` | No link reference definition (`[label]: destination`) is present (§8.7) | Error |
| `table-excess-cells` | No table row has more cells than the header row (§9.1) | Error |
| `raw-html` | Raw HTML other than comments present (§8.7) | Warning |

### 16.3 Reference Validation

| ID | Check | Level |
|---|---|---|
| `ref-broken` | Every `{{ref: id}}` names a section, item, or paragraph anchor that exists; an attachment id is reported by `ref-targets-attachment` only | Error |
| `ref-targets-attachment` | `{{ref: id}}` targets an attachment id — attachments are referenced with `{{attach:}}` (§5.6) | Error |
| `ref-not-enumerated` | `{{ref: id}}` targets a paragraph that the active style template does not number (§13.3). It depends on the style template and is reported by renderers | Error |
| `ref-ambiguous` | The rendered designation of a `{{ref: id}}` is also that of another section, numbered paragraph, or list item (§13.3). It depends on the style template and is reported by renderers | Warning |
| `term-undefined` | All `{{term: id}}` point to definitions declared in the document or, in an amendment, imported from an earlier document (§7.5) | Error |

### 16.4 Definition Validation

| ID | Check | Level |
|---|---|---|
| `def-duplicate-id` | All identifiers written in `{{def: id}}` are unique among definitions (§5.6) | Error |
| `def-term-variable` | No `{{placeholder:}}` or `{{choose:}}` appears inside the quoted term a `{{def:}}` defines (§7.2, §T5) | Error |
| `def-no-quoted-span` | `{{def:}}` is immediately preceded by a recognized quoted span | Error |
| `def-autogen-collision` | An automatic definition identifier (omitted id) equals the identifier of another definition, automatic or written | Error |
| `def-lossy-slug` | Auto-derived definition identifier lost non-transliterable letters or digits (§5.3 — explicit id recommended) | Warning |
| `def-emphasis` | No emphasis markers (`*`, `_`, `**`, `__`) stand inside or around the quotation marks of a defined term (§7.2) | Warning |
| `def-unreferenced` | Every definition is used by a `{{term:}}` outside drafting notes (§T6) | Warning |

### 16.5 Validation of Values and Blanks

| ID | Check | Level |
|---|---|---|
| `date-invalid` | `{{date:}}` value is valid ISO 8601 date | Error |
| `money-invalid-amount` | The value of a `{{money:}}` is a number and a currency code of three capital letters (§10.3) | Error |
| `money-missing-currency` | The value of a `{{money:}}` is not a number alone | Error |
| `money-unknown-currency` | The code in a `{{money:}}` is a recognized ISO 4217 code | Warning |
| `money-amount-ambiguous` | No amount looks like one with a point between the thousands, as `12.500 EUR` (§10.3) | Warning |
| `party-unknown` | Each `{{party:}}` names the `id` of a party declared in frontmatter (§10.4) | Error |
| `duration-invalid-value` | The value of a `{{duration:}}` begins with a number that is not zero, followed by a space or tab or by nothing, and is written without a decimal point for months and years (§10.5) | Error |
| `duration-invalid-unit` | The unit of a `{{duration:}}` or a `type=duration` placeholder is one of those of §10.5 | Error |
| `text-invalid` | Each `{{text:}}` has a value, which may be `""`, and the value does not hold the beginning of a directive (§10.6) | Error |
| `placeholder-id-malformed` | `{{placeholder:}}` `placeholder-id` value is non-empty and matches identifier format | Error |
| `placeholder-type-invalid` | `{{placeholder:}}` `type` parameter, when present, is one of `text`, `date`, `money`, or `duration` | Error |
| `placeholder-type-inconsistent` | Repeated `{{placeholder:}}` occurrences with the same `placeholder-id` have the same type, and those that fix a `currency` or `unit` fix the same one (§10.7) | Error |
| `insertion-boundary` | Every `{{placeholder:}}` and `{{choose:}}` in the body stands where §10.7 and §T5 permit | Error |
| `placeholder-unknown-currency` | `{{placeholder:}}` `currency` parameter for `type=money` is a recognized ISO 4217 code | Warning; Error where it is not three capital letters |
| `placeholder-in-structural-field` | A `{{placeholder:}}` in frontmatter stands in a value within quotation marks, and not in a place that §3.10 excludes | Error |
| `label-invalid` | No `label` is empty or contains the beginning of a directive: `{{`, a name, and `:` (§11.3) | Error |

### 16.6 Document Metadata Validation

**Party checks:**

| ID | Check | Level |
|---|---|---|
| `party-id-duplicate` | Every party `id` is unique | Error |
| `party-id-format` | Every party `id` follows the identifier format (§5.2) | Error |
| `party-type-invalid` | Party `type`, when present, is `legal_entity` or `natural_person` | Error |

**General metadata checks:**

| ID | Check | Level |
|---|---|---|
| `frontmatter-invalid-yaml` | Frontmatter, when present, ends with `---` and is a YAML map as §3.1 describes, without repeated keys, tags, anchors, or aliases | Error |
| `metadata-form-invalid` | Every field defined in §3 has its form: text, list, or map (§3.1), and `signs` is `true` or `false` (§3.3). The entries of `questions` are checked by `question-invalid` (§T10) | Error |
| `frontmatter-absent` | Document includes frontmatter (§3.1) | Warning |
| `title-missing` | `title` is present and non-empty when frontmatter is present | Error |
| `metadata-field-missing` | Every party has `id` and `legal_name`, and every attachment has `id` and `file`, none of them empty (§3.4, §3.9) | Error |
| `date-of-birth-invalid` | Party `date_of_birth`, when present, is a valid date in the form `YYYY-MM-DD` (§10.2) | Error |
| `language-code-invalid` | `language`, `authoritative`, and `translations` keys, when present, are valid ISO 639-1 codes | Warning |
| `authoritative-not-declared` | `authoritative`, when present, equals the document `language` or a `translations` key | Warning |
| `legaldown-version-newer` | `legaldown`, when present, does not declare a version newer than the implementation supports | Warning |
| `representative-name-empty` | Representative `name` is non-empty | Error |

A required field that is absent, has no value (§3.1), or holds only whitespace or an empty list or map is missing. Only the rule about missing or empty values reports it: `title-missing`, `metadata-field-missing`, or the rule named for the field, such as `representative-name-empty` or `attachment-title-empty` (§16.10). The rules about format, uniqueness, and file existence apply only to values that are present.

Where §3.10 permits a placeholder, a placeholder value satisfies that field's presence requirement and is **exempt from the field's format checks** above (for example, `date_of_birth: "{{placeholder: birth-date, type=date}}"` does not fail the date check); the placeholder's own checks (§16.5) apply instead. For `date_of_birth`, the exemption applies only when the placeholder is the whole value and its type is `date` (§3.10; in a template, §T2); otherwise `date-of-birth-invalid` reports the Error. A place in which §3.10 does not permit a placeholder, such as a party's `id`, draws only `placeholder-in-structural-field`. Where that place is a whole list or map, or an entry of a list, its value counts as one of the wrong form does (§3.1): no rule that needs it is reported.

### 16.7 Bilingual Validation (when translations metadata present)

| ID | Check | Level |
|---|---|---|
| `translation-file-missing` | Translation files exist at declared paths | Error |
| `translation-hierarchy-mismatch` | Heading hierarchy matches between translations, in the document and in each LegalDown attachment file | Error |
| `translation-anchor-mismatch` | Section identifiers match between translations, and so do attachment ids and their order (§14.2) | Error |
| `translation-def-mismatch` | Definition IDs match between translations | Error |
| `translation-position-mismatch` | An item or paragraph anchor used in several linked files stands in the same place in each (§14.2) | Warning |
| `translation-language-set-mismatch` | Linked files declare the same set of languages (`language` + `translations` keys) | Error |
| `translation-implicit-id` | Every heading and `{{def:}}` in a translation file (a linked file whose `language` differs from `authoritative`), in its included files, and in its LegalDown attachment files carries an explicit identifier | Error |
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
| `check-not-performed` | Every check that applies to the document was performed: no file was unread (§17.2) | Warning; Info where only the existence of files was not checked; Error under the final option in the cases of §16.12 |
| `content-not-rendered` | Everything that belongs to the document is in the rendered output: nothing is replaced by a `[NOT PROCESSED: ...]` marker (§17.2), every image was loaded (§8.7), and no slip sheet is turned off (§13.8). Reported by renderers | Warning |

### 16.10 Attachment Validation

| ID | Check | Level |
|---|---|---|
| `attachment-id-duplicate` | Attachment `id` is unique across document | Error |
| `attachment-id-collision` | Attachment `id` does not collide with any other anchor (section identifier or item/paragraph anchor, §5.6) | Error |
| `attachment-title-empty` | Attachment `title` is non-empty | Error |
| `attachment-file-missing` | Attachment `file` path exists | Error |
| `attachment-number-mismatch` | The `title` of an attachment with a `number`, and the `label` of every `{{attach:}}` to it, contain the number (§3.9) | Warning |
| `attachment-unreferenced` | Every attachment is used by an `{{attach:}}` outside drafting notes (§T6) | Warning |
| `attach-undeclared` | `{{attach:}}` references undeclared attachment id | Error |

All other checks of body content in §16 apply to LegalDown attachment files as §12.4 states, among them those for fragments (§16.11). Non-LegalDown attachments: only file existence is checked.

### 16.11 Validation of Includes and Fragments

| ID | Check | Level |
|---|---|---|
| `include-not-alone` | Every `{{include:}}` is the only content of a top-level or preamble paragraph, apart from a condition and comments (§12.1) | Error |
| `include-file-missing` | Include target path exists | Error |
| `include-not-legaldown` | Include target is a LegalDown file (`.lgd`, `.legaldown`, `.legal.md`) | Error |
| `include-nested` | No included file or attachment file contains an `{{include:}}` (§12.1) | Error |
| `include-text-after` | No text follows an included file that contains a heading, before the next heading (§12.2). Reported at the `{{include:}}` of that file | Warning |
| `fragment-has-frontmatter` | No included file or attachment file contains frontmatter (§12.2) | Error |
| `fragment-heading-level` | The first heading of an included file or an attachment file has the level that §12.2 requires, and no later one has fewer `#`. Reported at the heading | Error |
| `fragment-repeated` | No LegalDown file is used twice in a document, as an included file, an attachment, or both (§12.2). Reported at the later use in document order (§5.5) | Error |

All other §16 checks apply to the combined document after inclusion (§12.2), among them `anchor-duplicate` (§16.2).

### 16.12 The Final Check

A document still holding a blank or a drafting note is valid LegalDown, yet not fit for signature. Validators and renderers SHOULD offer a **final** option — for example a command-line flag or a render-job setting — under which the following checks apply to the whole document, with its included files and LegalDown attachment files, in addition to all others:

- no `{{placeholder:}}` remains, in the body or in frontmatter (`placeholder-unfilled`)
- no template construct remains — a `questions` key, a `when=` condition, a `{{choose:}}` directive, or a drafting note (`template-construct-present`)

Both are Errors under the final option and are not reported without it. A document with an unread included file or LegalDown attachment file (§17.2) cannot pass the final check, since the file may hold a blank. Neither can an amendment with a `{{term:}}` that only an unread earlier document, or an unread included or attached file of one, may define (§7.5). Under the final option, `check-not-performed` is an Error for both (§16.9). A renderer MUST refuse to render a document that has any Error under the final option, also one that depends on the style template, such as `ref-not-enumerated`. Attachments of other formats, such as PDF, are not searched for blanks. Whether a document is final is a property of the render or validation job, not of the document, so no frontmatter field declares it.

| ID | Check | Level |
|---|---|---|
| `placeholder-unfilled` | No `{{placeholder:}}` remains, in the body, in frontmatter, in an included file, or in a LegalDown attachment file | Error |
| `template-construct-present` | No `questions` key, condition, `{{choose:}}`, or drafting note remains, in the document or in these files | Error |

### 16.13 Forms of Earlier Versions

| ID | Check | Level |
|---|---|---|
| `old-syntax` | No form in the table below is present | Error |

| Form in the released version 0.2 | Now |
|---|---|
| `sides` in frontmatter | `parties`, with `side` where parties are grouped (§3.3) |
| `document_type` in frontmatter | `signs: false` for each party that does not sign (§3.3) |
| `label` of a party | A defined term in the text (§3.3), or `label=` in `{{party:}}` for a grammatical form |
| `currency` in a `{{money:}}`: `{{money: 500, currency=EUR}}` | `{{money: 500 EUR}}` (§10.3) |
| `unit` in a `{{duration:}}`: `{{duration: 30, unit=D}}` | `{{duration: 30 days}}` (§10.5) |
| `unit=S`, `MIN`, `H`, `D`, `W`, `MO`, or `Y` in a `type=duration` placeholder | `unit=seconds`, `minutes`, `hours`, `days`, `weeks`, `months`, or `years` |

An earlier form has no effect, and a directive that holds one draws no other rule about its value; §13.5 gives its marker. It is an Error, although other fields are allowed (§3.7), because the document would otherwise lose what it says without notice. The diagnostic SHOULD name the present form. `sides` is reported once, at its own line, and nothing inside it is reported. Where `sides` is present and `parties` is not, validators MUST NOT report `party-unknown`. For the earlier directives `{{side:}}` and `{{field:}}`, which draw `directive-unknown`, the diagnostic SHOULD suggest a defined term and `{{text:}}`. The earlier parameter `note` draws `directive-unknown-param`: it was never printed, so nothing is lost. An answer or `default` in the earlier form, such as `{amount: 500, currency: EUR}`, is not a valid answer (§T7.1). Underlined headings (§4.1), indented code (§8.7), and terms in single quotation marks (§7.2), which version 0.2 also allowed, draw their own rules.

---

## 17. Conformance

### 17.1 Capabilities

An implementation claims one or more of three capabilities, each for **one file** or for **all files**, for example "Validate, all files; Render, one file". It MUST satisfy every MUST requirement that applies to its claim, and MAY do more.

| Capability | What it does |
|---|---|
| **Validate** | Reads a document and reports what §16 and §T10 define, except what only a renderer or an assembly reports |
| **Render** | Produces output (§13) in at least one of the RECOMMENDED formats (§13.6), and reports what §16 leaves to renderers |
| **Assemble** | Turns a template or draft, with an answers set, into a document exactly as §T7 defines, and reports the assembly checks of §T10 |

Render and Assemble each include Validate for the same files. A requirement on validators binds Validate, one on renderers Render, one on assembly Assemble, and one on implementations all three. SHOULD and MAY keep their meaning (§1.5).

- **One file** means the document file alone. A check, or the part of a check, that needs another file is not required; what the document alone decides, such as whether a translation carries explicit identifiers, or whether two paths as written name the same file (`fragment-repeated`), is. §17.2 defines what the implementation says about files it did not read. It MAY read some of them. When it assembles, it MUST refuse a template or draft that has included files, LegalDown attachment files, or `translations`, unless it reads all of them
- **All files** means also the other files of the document, as far as the rules need them: included files (§12.1), attachment files (§12.4), images (§8.7), earlier documents of an amendment (§7.5), and linked translations (§14). It includes the checks whether a file exists, and those that follow symbolic links (§2.3)

Without Assemble, an implementation MUST NOT resolve conditions or `{{choose:}}`; it validates templates and renders them in the template view (§T8). A validator does not report what depends on the style template, such as `ref-not-enumerated`; a renderer does.

Capabilities concern implementations only: a document MAY use every construct, whatever the tools that read it claim. The duty of editing tools to update references (§5.8) does not depend on a claim.

### 17.2 Unread Files

A document can extend over several files (§2.3). A file is **unread** when an implementation does not read it, whatever the reason: the claim does not cover it (§17.1), the file does not exist, or a rule forbids opening it. No implementation may present a document with unread files, or with any other content it does not process, as if it had processed the whole.

**Validators** follow one principle: a check fails only where it fails whatever the unread files contain. Where their content could change the result, the check is **not performed**: the validator MUST NOT report it as failed, and MUST emit the Warning `check-not-performed` (§16.9), which names the unread files and the checks concerned. There is exactly one such diagnostic per document. Its level is Info where all that was not checked is whether files exist (an image, a PDF attachment, an `amends.file` that is not LegalDown), Error under the final option in the cases of §16.12, and Warning otherwise. It is reported at the first line that names an unread file, among those that give it its level; for an unread file of an earlier document (§7.5), that is the line of `amends.file`. With an unread included file or LegalDown attachment file, this concerns in particular:

| Not decided | Because an unread file may |
|---|---|
| `ref-broken`, `term-undefined`, and `condition-reference-unsafe`, for an identifier not found, or not found for every answer | declare the identifier |
| `ref-broken`, for an automatic identifier | hold the same one, so that neither heading receives it (§5.5) |
| `def-unreferenced`, `question-unused`, and `attachment-unreferenced` | hold the only use |
| The checks of its own content, and `include-text-after` | break any rule, or contain a heading |
| `ref-ambiguous`, in the section of an unread `{{include:}}` and after it | change the numbers there |

An unread earlier document of an amendment (§7.5), or an unread included or attached file of one, leaves only the checks on `{{term:}}` and those of §16.8 open.

An Error that the document alone proves, such as a duplicate identifier within it, is reported as usual. A path that breaks a rule of §2.3 is such an Error; its file is not looked for, and `check-not-performed` does not mention it.

**Renderers** MUST either refuse to render a document with content they cannot process, or show a visible marker in its place and emit the Warning `content-not-rendered` (§16.9). Images (§8.7) and attachments of other formats (§13.8) have rules of their own. The markers are:

- For an include, `[NOT PROCESSED: include clauses/late-payment.lgd]`; for a LegalDown attachment, its title (§13.8) and below it `[NOT PROCESSED: attachment schedules/pricing.lgd]`
- For a `{{ref:}}` or `{{term:}}` whose identifier was not found while an unread file may declare it, `[NOT PROCESSED: ref service-levels]` or `[NOT PROCESSED: term services]`, not a failure marker such as `[BROKEN REF: service-levels]`. Such a file is an included file or a LegalDown attachment file and, for a `{{term:}}`, an earlier LegalDown document of an amendment (§7.5). The `label` of a `{{term:}}` does not replace this marker (§11.5)

Numbers in and after the section of an unread include, and whether a heading receives an automatic identifier (§5.5), can differ from those of the whole document.

---

## 18. Complete Examples

Complete documents are in the repository: a contract, a notice, a policy, and an amendment in `examples/simple/`, and larger documents, among them a contract in two languages and a template, in `examples/advanced/`. They may be copied into other documents without attribution (CC0 1.0, see `LICENSE`).

---

## 19. Roadmap and Known Limitations (Non-Normative)

Candidates considered during the v0.1 and v0.2 drafts and deliberately deferred. Their absence from this version is a decision, not an oversight:

- **Qualified cross-document references for amendments** — a `{{ref: id, doc=amends}}` form resolving against the imported original (§3.8, §7.5); this version instead provides authoring guidance in §3.8
- **An organ as a party type** — so that a collective act can name the body that adopts it through a directive rather than plain text
- **Attachment numbers counted by the renderer** — so that `number` and `title` (§3.9) need no change when an attachment is inserted
- **A primary document without a prevailing language** — `authoritative` names both the version that prevails in law and the file from which tools take identifiers. Equally authentic versions cannot name such a file
- **A structured signature model** — per-representative signing lines, date and place, signing capacities; signature block generation is implementation-defined in this version (§2.2)
- **Style-template-supplied reference label words** — e.g., `{{ref: id, style=full}}` rendering "Article I.A" with the label word chosen by the style template (§6.2 note)
- **Machine-readable export** — a JSON document model as a companion specification; the source file remains the canonical machine-readable representation (§10.1)
- **Richer template logic** — combined conditions (`and`/`or`), conditions on `text`, `money`, or `date` answers, repetition over collections (one clause per property), computed values, conditional parties and table rows; v0.2 keeps conditions to a single test on whole structural units (§T1)
- **Directives inside `{{choose:}}` phrases** — so a phrase can vary a defined term or reference inline; v0.2 phrases are plain text (§T5)
- **Assembly provenance** — recording in an assembled document which template (and version) it came from, so tooling can re-assemble after the template changes
