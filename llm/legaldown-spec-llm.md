# Writing LegalDown: Reference for AI Models

LegalDown is Markdown (CommonMark with GFM tables) for contracts, notices, policies, and other legal documents. This page is enough to write and edit them. The full rules are in the [specification](../spec/legaldown-spec.md) and in [LegalDown Templates](../spec/legaldown-templates.md). Check every document with a validator that supports this version, if you have one.

## An example

```markdown
---
title: Hosting Agreement
language: en
parties:
  - id: acme
    legal_name: Acme Corporation
    identification_number: DE-12345678
    address: 123 Main Street, Dover, DE 19901
    representatives:
      - name: John Smith
        title: Chief Executive Officer
  - id: novak
    legal_name: Jan Novák
    type: natural_person
    address: Dlouhá 5, 110 00 Praha 1, Czech Republic
attachments:
  - id: schedule-a
    number: A
    title: "Schedule A: Service Levels"
    file: attachments/service-levels.lgd
---

This Agreement is made on {{date: 2026-03-01}} between {{party: acme}} (the "Provider" {{def: provider}})
and {{party: novak}} (the "Client" {{def: client}}).

# Services

The {{term: provider}} hosts the website of the {{term: client}} (the "Services" {{def: services}}) as described in
Schedule {{attach: schedule-a}}. The {{term: services}} include support by e-mail.

# Fees {#fees}

The Client pays {{money: 1200 EUR}} a month for the Services, within {{duration: 30 days}}
of receiving an invoice. If the Client pays late, the Provider may suspend the Services.

# Termination

The Provider may terminate this Agreement with immediate effect if:

- the Client has not paid under Section {{ref: fees}} for more than {{duration: 60 days}}; or {#non-payment}
- the Client becomes insolvent.

After termination under Section {{ref: non-payment}}, the Provider keeps the fees already paid.

# Governing Law

This Agreement is governed by the laws of Delaware.
```

It prints with a title, a block with the details of the parties, numbered sections ("Section 2", "Section 3(a)"), Schedule A at the end, and a signature block for each party.

## What is generated, so never write it

- **Section numbers.** Write `# Fees`, not `# 2. Fees`.
- **Letters and numbers of list items.** Write `- text`. It prints as (a), (b), (c).
- **The title**, which stands in the frontmatter. `#` is the first level of sections.
- **Signature blocks and lines.** Everyone in `parties` signs, unless `signs: false`. The place and date of signing are text, if they matter.
- **The details of the parties** (address, number, representatives). They print from the frontmatter.

## When to use a directive, and when plain words

A contract in LegalDown should read like a contract. Use a directive where the text below asks for one, and ordinary words everywhere else.

**Always:**

- `Section {{ref: fees}}` and `Schedule {{attach: schedule-a}}` for every reference inside the document. References to other documents and to laws are ordinary text.
- `{{date: 2026-03-01}}`, `{{money: 1200 EUR}}`, and `{{duration: 30 days}}` for every exact date, amount, and period, so that all of them print alike. Write ordinary text where the directive does not fit: "ten business days", "0.05% a day", or a grammatical form that it does not print. It prints the form that stands alone: in Czech "3 dny", "4 hodiny", "7 dnů". So `do {{duration: 7 days}}` is right, but write text for any other form: "do 3 dnů", "do 4 hodin", "po 30 dnech".
- `{{party: acme}}` where the text introduces a party. After that, use the role: "the Provider".

**Once, not at every use:**

- `{{term: services}}` for a defined term, also for the role of a party: at its first use after the definition, and at its first use in every other file. After that, write plain words: "the Services", "the Client". A term that is never marked draws a Warning. In a template, mark it in text that is present whenever the definition is. If the definition has a condition, mark every use, so that a validator reports one that can remain without it.
- `{#fees}` at a heading or list item: only if something refers to it, if two headings have the same text, or if the heading is not in Latin letters (accents, as in `# Předmět díla`, are fine).

```markdown
Too many: The {{term: provider}} may suspend the {{term: services}} if the {{term: client}} does not pay.
          The {{term: provider}} resumes the {{term: services}} after payment.
Right:    The Provider may suspend the Services if the Client does not pay.
          The Provider resumes the Services after payment.
```

"This Agreement" needs no definition. If a fact is missing, write a `{{placeholder:}}` and do not invent it.

## Frontmatter

YAML between two `---` lines at the top of the file.

- `title` is required. `language` is an ISO 639-1 code; dates, amounts, and periods print in this language.
- `parties`: one flat list. `id` and `legal_name` are required. Use `identification_number` for any registration or national ID, `type: natural_person` (with `date_of_birth: 1985-03-15`) for an individual, and `signs: false` for one who does not sign, such as the addressee of a notice. If several parties share a role, give each the same `side: Sellers`, and the others a `side` too; the text then says "(together, the "Sellers" {{def: sellers}})".
- `attachments`: `id`, `title`, and `file` are required. `number` is what `{{attach:}}` prints, and the `title` contains it too.
- Other fields, such as `file_number`, are allowed and have no meaning. A party has no `label`, and there is no `sides`.

Put a value in quotation marks if it contains `: ` or ` #`, or begins with a symbol. Numbers need none. **What binds the parties stands in the body**, never only in the frontmatter: the date of effect, the governing law, the agreement that is replaced.

## Structure

- Headings are plain text, `#` to `#####`, without skipping a level. Begin with `#`. Only `{#id}` may follow the text.
- Text before the first heading is the preamble. It has no number and takes no `{#id}`.
- An identifier `{#id}` has lowercase letters `a-z`, digits, and hyphens, begins with a letter, and is unique. It differs from the `id` of every attachment, so call an attachment `schedule-a`, not `warranties`. It stands at the end of a heading or list item. To refer to a paragraph, make it a subsection or a list item; `{#id}` on a paragraph works only if the style numbers paragraphs, as for "čl. 2 odst. 2".
- Leave an empty line before and after every list, table, and `---`. A line of `-` or `=` directly under text is an Error.
- Do not indent paragraphs. Do not begin one with a number and a period: `31. 12. 2026` would become a list item.
- `**bold**`, `*italics*`, links, and tables work as usual. In a table, write `|` as `\|`.
- A block quote (`>`) is for recitals and quoted text. Numbers in it print as you write them, and directives work in it.
- `<!-- comment -->` is never printed. Put it on a line of its own, not between list items or table rows. Do not use other HTML: it prints as written, tags included.

## Directives

Form: `{{name: value, label=text}}`, on one line, in lower case. Directives work in paragraphs, lists, tables, and block quotes, never in a heading. Put a value in straight double quotes if it contains a comma: `label="Smith, Jones & Co."`.

- **`{{ref: id}}`** prints only the number: "2" for a section, "3(a)" for a list item. A reference into another part (from the main text to a schedule, back, or between schedules) adds the title: "2 (Schedule A: Service Levels)". So do not name the section or schedule again. Within a schedule, write `Section {{ref: hours}} of this Schedule`. Write only the word before it: `Section {{ref: fees}}`, `Article {{ref: fees}}`, `čl. {{ref: fees}}`.
- **`{{attach: id}}`** prints only the `number` of the attachment, or the whole title if there is no number. Write the word: `Schedule {{attach: schedule-a}}`.
- **`{{party: id}}`** prints the legal name.
- **`{{def: id}}`** stands directly after a term in double quotation marks, `"…"`, `“…”`, `„…“`, or `«…»`, on the same line. Do not put the term in bold. Define each term once, in a section of definitions or where it first occurs.
- **`{{term: id}}`** prints the defined term.
- **`label`** prints another grammatical form of the same term or name: `{{term: services, label=Service}}`, `{{party: novak, label=Janem Novákem}}`. Leave it out where the form is the same.
- **`{{date: YYYY-MM-DD}}`**
- **`{{money: 12500.50 EUR}}`**: digits, a point for decimals, a space, and the currency code. No thousands separators and no symbols.
- **`{{duration: 30 days}}`**: a number (whole for months and years) and an **English** unit in every language (`seconds`, `minutes`, `hours`, `days`, `weeks`, `months`, `years`).
- **`{{placeholder: id}}`** is a blank to be filled in with text; other types: `{{placeholder: fee, type=money, currency=EUR}}`, `{{placeholder: start, type=date}}`, `{{placeholder: term, type=duration, unit=months}}`. The same id is the same blank. In the frontmatter, it stands in quotation marks: `legal_name: "{{placeholder: client-name}}"`. Never write blanks as `____` or `<name>`.
- **`{{text: 2*3*4 m}}`** prints characters that Markdown would read as formatting.
- **`{{include: clauses/liability.lgd}}`**, alone in a paragraph, inserts a file. See Files.

There are no other directives, except `{{choose:}}` in templates. For anything else, write ordinary text.

## Files

An attachment or included file ends with `.lgd` and holds only body text, without frontmatter. An attachment can also be a PDF or another format. Create every `.lgd` file that you name, with placeholders for what you do not know.

- Headings in an attachment begin at `##`, because its title counts as the first level. It may also have no heading; its list items can still take `{#id}`. Its sections are numbered from 1.
- The first heading of an included file is one level below the heading above the `{{include:}}`. Write no text after the `{{include:}}` in the same section.
- Definitions and identifiers are shared by all files of a document. An attachment or included file is used once and contains no `{{include:}}`.
- Paths are relative, with `/`.

## Editing

- When you change the text of a heading, keep its `{#id}`. If it has none, its identifier comes from its text: `{{ref: late-fees}}` finds `# Late Fees`. After such a change, update every `{{ref:}}` to it in all files, or write the old identifier at the heading. The same applies to `{{def:}}` without an identifier and `{{term:}}`.
- When you rename a term, search for its uses in plain words and change them too.
- If you delete a section or definition, search for references to it, and for a term also for its uses in plain words. Leave each sentence that holds one as it is and report it, since what becomes of it is a legal decision.
- If you insert an attachment, change `number` and `title` of those that follow.

## Amendments

```yaml
# title, language, parties: as in every document
amends:
  title: Hosting Agreement
  file: hosting-agreement.lgd      # or the latest earlier amendment
```

- The terms of the amended document, also the roles of the parties, are available: write `{{term: services}}` without a new `{{def:}}`. Name the original in plain words, `(the "Agreement")`, and introduce the parties as in `{{party: acme}} (the "{{term: provider}}")`. If it is a PDF, or there is no `file`, define the terms that you need.
- `{{ref:}}` does not reach into another document. Write its section numbers as plain text, as printed there: `Section 2 (Fees) of the Agreement is replaced by:`, followed by the new wording in a block quote.
- In the block quote, write letters and numbers yourself, as they will stand in the agreement: `> (a) after 15 days;`, each in a paragraph of its own, with a line that holds only `>` between them. A list with `-` would print with bullets.
- If the replaced wording defined a term, the new wording defines it too, with `{{term:}}` in place of `{{def:}}`: `(the "{{term: monthly-fee}}")`.
- Say that terms not defined in the amendment have the meaning given in the agreement.

## Languages

A bilingual contract is one file for each language, with the same headings in the same order, and the same identifiers written out at every heading and `{{def:}}`. Each file names the others: `translations: {cs: contract-cs.lgd}`. `authoritative: en` names the version that prevails, and the text says so too. No tool compares the amounts, dates, or wording: check them.

## Templates

A template asks questions, and a tool makes an ordinary document from the answers. For a contract with a few blanks, `{{placeholder:}}` alone is enough.

```markdown
---
title: Consulting Agreement
parties:
  - id: acme
    legal_name: Acme Corporation
  - id: consultant
    legal_name: "{{placeholder: consultant-name}}"
questions:
  fee:
    type: money
    prompt: Monthly fee?
  non-compete:
    type: boolean
    prompt: Include a non-compete clause?
  disputes:
    type: choice
    prompt: Who decides disputes?
    choices:
      courts: State courts
      arbitration: Arbitration
    default: courts
---

{{party: acme}} engages {{party: consultant}} (the "Consultant" {{def: consultant}}) from {{placeholder: start, type=date}}.
The {{term: consultant}} receives {{placeholder: fee}} a month.

# Non-Compete {when=non-compete}

> [!DRAFTING]
> Not enforceable in every state. Ask the employment team.

The Consultant does not work for competitors for {{duration: 6 months}}.

# Disputes {#disputes when=disputes:courts}

The courts of Delaware decide all disputes.

# Disputes {#disputes when=disputes:arbitration}

All disputes are decided by arbitration in Wilmington.
```

- `text`, `date`, `money`, and `duration` questions are filled in with `{{placeholder:}}` of the same id. Declare one to add a prompt or a `default`. Without a declared question, give the type in the placeholder: `{{placeholder: start, type=date}}`. A fixed currency or unit also stands there (`currency=EUR`). `boolean` and `choice` questions are for conditions and `{{choose:}}`.
- **Conditions:** `when=q` (yes), `when=!q` (no), `when=q:value`, `when=!q:value`. One test, no spaces, in the same braces as the identifier. Without an identifier: `{when=q}`. They stand at the end of a heading (for the whole section), a list item, a paragraph, or an `{{include:}}`; for an attachment, write `when: q` in its entry and put it last, so that no number is missing. There is no "and"; put one condition inside another. In a numbered list with a conditional item, write `1.` before every item.
- **Alternatives** may have the same identifier if they exclude each other, as `disputes` above. `{{ref: disputes}}` finds the one that is present. A reference must have a target for every answer.
- **`{{choose: vat, true=", plus VAT", false=""}}`** changes a few words. List every possible answer; for a `choice`, these are its values: `{{choose: disputes, courts="a court", arbitration="an arbitrator"}}`. The phrases are plain text; where one needs a directive, write two conditional paragraphs instead.
- **`> [!DRAFTING]`** is a note to the person who uses the template, and is removed when the template is filled in. It stands between paragraphs, never in a list; put a note about an item above the list. Leave an empty line after it. An included file has no notes and no conditions.
- An **answers file** has one line for each answer: `fee: 5000 EUR`, `non-compete: true`, `disputes: arbitration`, `start: 2026-10-01`, `consultant-name: Jan Novák`. A period is written `6 months`.
