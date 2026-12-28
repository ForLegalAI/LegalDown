# LegalDown Examples

Working LegalDown documents, kept as real files so they can be validated and rendered by tooling —
not just read. Every document here is intended to be **valid** under
[the specification](../spec/legaldown-spec.md). Deliberately invalid documents live in
[`fixtures/`](../fixtures), the conformance corpus, where each is paired with the diagnostic a
conforming validator must produce.

Two tiers:

- **[`simple/`](simple)** — a contract, a notice, a policy, and an amendment. Start here.
- **[`advanced/`](advanced)** — larger documents exercising the full feature surface: includes,
  attachments, anchors below heading level, bilingual pairs, and templates.

**How often things are marked.** The examples mark a defined term with `{{term:}}` once in each file, at its first use after
the definition, and write plain words after that (§7.3). They write an identifier only where something refers to it (§5.2),
except in the bilingual pair (§14.2). `advanced/msa` marks "Deliverables" once more, to show a `label`.

---

## simple/

| Example | Shows |
|---|---|
| [`nda/mutual-nda.lgd`](simple/nda/mutual-nda.lgd) | Two parties, definitions (sectioned and inline), `{{term:}}`, `{{party:}}`, `{{date:}}`, attachments (LegalDown + PDF), `{{attach:}}`, a cross-reference |
| [`notice/termination-notice.lgd`](simple/notice/termination-notice.lgd) | An addressee who does not sign (`signs: false`); a short document that needs no defined terms |
| [`policy/remote-work-policy.lgd`](simple/policy/remote-work-policy.lgd) | A document of one party, adopted by its board; the text names the dates and the policy it replaces |
| [`amendment/first-amendment.lgd`](simple/amendment/first-amendment.lgd) | `amends` metadata; definitions imported from the amended NDA (§7.5) — `{{term: agreement}}` and `{{term: confidential-info}}` resolve without redeclaration |

## advanced/

| Example | Shows |
|---|---|
| [`msa/`](advanced/msa) | The flagship contract: several parties in one role, a `natural_person` party, item anchors, `{{include:}}`, two LegalDown attachments + one PDF, recitals, tables, an other field (`contract_number`) |
| [`amendment/`](advanced/amendment) | Amends the MSA above; declares its own definitions while using imported ones, among them the roles of the parties |
| [`bilingual/`](advanced/bilingual) | An en/fr pair: `translations`, `authoritative`, explicit identifiers throughout, French guillemet term delimiters (§7.2) |
| [`czech/`](advanced/czech) | A services agreement in Czech with numbered paragraphs, so that references read "čl. 2 odst. 2", a reference into the attachment, and `style.yaml`, the style for [`legaldown-render`](https://github.com/ForLegalAI/legaldown-render) that prints it this way (the specification does not define a style format, §13.7) |
| [`template/`](advanced/template) | A template (§15): `questions`, optional and alternative sections, a conditional item, paragraph, and attachment, `{{choose:}}`, drafting notes, and `{{placeholder:}}` in frontmatter and body — with an answers set (`consulting-agreement.answers.yaml`) to assemble it with |

---

## Feature coverage

Where to find a live example of each feature. Section numbers refer to
[the specification](../spec/legaldown-spec.md), those with a T to [LegalDown Templates](../spec/legaldown-templates.md).

| Feature | § | Example |
|---|---|---|
| Frontmatter, parties | 3.2–3.5 | every example |
| Role of a party as a defined term | 3.3, 7.2 | every example except `simple/amendment` and `simple/notice`; `advanced/amendment` uses the roles of the original |
| `natural_person` party, `date_of_birth` | 3.4 | `advanced/msa` |
| Several parties grouped with `side` | 3.3 | `advanced/msa` (three Clients) |
| Multiple representatives | 3.5 | `advanced/msa` |
| `amends` metadata | 3.8 | `simple/amendment`, `advanced/amendment` |
| Attachments (LegalDown and non-LegalDown), `number` | 3.9, 12.4 | `simple/nda`, `advanced/msa` |
| Placeholders in frontmatter | 3.10 | `advanced/template` |
| `legaldown` version declaration | 3.2 | `advanced/*` |
| Other fields | 3.7 | `advanced/msa` (`contract_number`) |
| Preamble before the first heading | 4.4 | every example |
| Heading depth to level 4 | 4.1 | `advanced/msa` (attachment `service-description`) |
| Explicit section identifiers | 5.2 | `simple/nda` (`confidentiality`), `advanced/bilingual` (every heading) |
| Auto-generated identifiers | 5.3 | `advanced/msa` attachment `pricing` (`## Currency and Taxes` → `currency-and-taxes`) |
| Item and paragraph anchors | 5.7 | items in `advanced/msa`, a paragraph in `advanced/czech` (`odmena-splatnost`) |
| `{{ref:}}` to a section | 6.2 | `simple/nda`; `advanced/msa` attachment `pricing` → `scope-changes` |
| `{{ref:}}` into an attachment | 13.3 | `advanced/msa` (`service-availability`, and `support`, an item before the attachment's first heading), `advanced/czech` |
| `{{ref:}}` to a numbered paragraph | 5.7, 13.3 | `advanced/czech` (`odmena-splatnost`), with a style that numbers paragraphs |
| `{{ref:}}` to an item anchor | 5.7, 13.3 | `advanced/msa` (`change-approval`, `cause-breach`) |
| `{{attach:}}` | 6.4 | `simple/nda`, `advanced/msa`; in Czech in `advanced/czech` |
| Definitions — sectioned, inline, auto-derived id | 7.2 | `advanced/msa` (`acceptance-criteria` omits its id) |
| Definitions introduced in an amendment | 7.5 | `advanced/amendment` (`personal-data`) |
| Definition import from an amended original | 7.5 | `simple/amendment`, `advanced/amendment` — both use the original's terms without redeclaring them |
| `{{term:}}` with `label` (inflected form) | 7.3 | `advanced/msa` (`Deliverables`), `advanced/czech` |
| Guillemets and Czech quotation marks around terms | 7.2 | `advanced/bilingual` (fr), `advanced/czech` |
| Emphasis, code spans | 8.1 | `advanced/msa` (§ Interpretation) |
| Lists — unordered, nested, ordered | 8.2–8.3 | `advanced/msa`, attachment `service-description` |
| Block quotes (recitals) | 8.4 | `advanced/msa` |
| Horizontal rule | 8.5 | `advanced/msa` (end of body, before the appended schedules) |
| HTML comments | 8.6 | `advanced/msa` |
| Links and images | 8.7 | attachment `service-description` |
| Tables | 9.1 | `advanced/msa`, attachment `pricing` |
| `{{date:}}` | 10.2 | every example except `advanced/template`, which uses `{{placeholder: …, type=date}}` instead |
| `{{money:}}` | 10.3 | `advanced/msa`: `includes/payment-terms.lgd`, `attachments/pricing.lgd` |
| `{{party:}}` | 10.4 | every example except `simple/amendment`; with `label` in `advanced/czech` |
| Party that does not sign | 3.3 | `simple/notice` |
| `{{duration:}}` — all seven units | 10.5 | `advanced/msa` and its files cover seconds to months; `simple/amendment` covers years |
| Comment that explains a value | 8.6 | `advanced/msa`: `attachments/pricing.lgd` |
| `{{placeholder:}}` — text, date, money, duration | 10.7 | `advanced/template` |
| `{{include:}}` | 12.1–12.2 | `advanced/msa` (`includes/payment-terms.lgd`) |
| Attachment files (body-only, no `#`) | 12.4 | `simple/nda`, `advanced/msa` |
| Bilingual primary/translation pair | 14 | `advanced/bilingual` |
| Template questions — value and decision | T2 | `advanced/template` |
| Conditional section, item, and paragraph (`when=`) | T3 | `advanced/template` ("Non-Solicitation", the item on Client Data, the "Client Data" definition) |
| Conditional attachment (`attachments[].when`) | T3 | `advanced/template` (`dpa`) |
| Alternatives sharing an identifier | T4 | `advanced/template` (the two `disputes` sections) |
| `{{choose:}}` inline choice | T5 | `advanced/template` (Governing Law) |
| Drafting notes | T6 | `advanced/template` |
| Answers set and assembly | T7 | `advanced/template/consulting-agreement.answers.yaml`; byte-exact cases in [`fixtures/assembly/`](../fixtures/assembly) |

---

## License

The examples are released under CC0 1.0 (see [LICENSE](../LICENSE)): copy them into your own documents
without attribution. They illustrate the format and are not legal advice. The parties are invented.

---

## Notes for implementers

- **Included files and attachment files** carry no frontmatter. Their first heading is `##`: in the
  included file because it stands below a `#` heading of the main document, in an attachment because its title counts as
  level 1 (§12.2).
- **Binary placeholders.** The `.pdf` and `.png` files are minimal but structurally valid — the
  PDFs carry a correct cross-reference table, `/Size`, and `/Length`, so a renderer that opens them
  gets a parseable one-page document rather than a parse error. They exist so file-existence checks
  (§16.10) have something to resolve; their visible content is irrelevant.
- **Expected diagnostics.** These documents validate with **no Errors** under any conforming
  implementation (`advanced/czech` with its style, see below). Warnings and Info notes depend on render-time configuration and are expected in
  some setups — for example, `ref-ambiguous` (§16.3) depends on how the style template numbers
  paragraphs. "No Errors" is the portable bar; the rest is configuration-dependent.
  A tool that does not read attachment files cannot resolve a reference into one, as in `advanced/msa`
  and `advanced/czech`: a validator reports `check-not-performed` for it (§17.2). `legaldown-validator` reads
  them; `legaldown-render` reads attachments with `--attachments`, and no included files yet.
- **The template** (`advanced/template/`) validates with no Errors as a template (§15). Assembling
  it with `consulting-agreement.answers.yaml` answers every blank, so the result is a final
  document; no assembled copy is kept here, since the byte-exact assembly cases live in
  [`fixtures/assembly/`](../fixtures/assembly). Rendered without answers, it shows the template
  view (§T8): conditions marked, both `{{choose:}}` phrases, and the drafting notes.
- **Rendering** these documents requires choosing a numbering scheme and style template (§13). They
  are not part of the documents. `advanced/czech` comes with a style, because its references to
  paragraphs are Errors (`ref-not-enumerated`) under a style that does not number paragraphs.
