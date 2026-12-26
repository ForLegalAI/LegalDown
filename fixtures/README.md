# LegalDown Validation Fixtures

A conformance test corpus for LegalDown validators. Each fixture is a document engineered to
exercise one validation rule from [§16](../spec/legaldown-spec.md) or [§T10](../spec/legaldown-templates.md), paired with the
diagnostic a conforming validator must produce.

This corpus is part of the **specification**, not of any implementation: it is the operational
definition of what the rules mean, so every implementation can verify against neutral ground.
It is licensed under [CC BY 4.0](../LICENSE), and may be used by implementations under any license.

---

## Layout

```
fixtures/
  valid/                       documents that MUST produce no Errors
    <case>.lgd
    <case>.expected.json
    <case>/                    supporting files of a multi-file case, or the whole case with
                               expected.json, as under invalid/
  invalid/
    <rule-id>/                 one directory per rule id of §16 or §T10
      <case>.lgd               single-file case
      <case>.expected.json     (may name another entry point in "entry")
      <case>/                  supporting files of this case
    <rule-id>/                 multi-file case
      main.lgd                 entry point named by "entry"
      <supporting files>
      expected.json
  assembly/
    <case>/                    one template assembly (§T7)
      template.lgd             a template that MUST produce no Errors
      answers.yaml             the answers set
      case.json                {"files": "all"} — required when the template has included files,
                                 LegalDown attachment files, or translations; otherwise optional
      expected.lgd             the exact bytes assembly MUST produce — or, when assembly writes
      expected/                  several files, a tree of every output file: template.lgd plus
                                 each included file and LegalDown attachment file at its relative path
```

Directory names are **rule ids** as defined in §16.1 — stable identifiers that survive section
renumbering.

## Expectation format

```json
{
  "entry": "main.lgd",
  "diagnostics": [
    { "rule": "heading-skip", "level": "error", "line": 7 }
  ],
  "exhaustive": false,
  "requires": "validate",
  "spec": "16.2",
  "note": "Level 1 followed by level 3 with no intervening level 2."
}
```

| Field | Meaning |
|---|---|
| `entry` | File the validator is pointed at. Optional for single-file cases (defaults to the sibling `.lgd`) |
| `diagnostics` | Diagnostics that MUST appear. Matching is on `rule` + `level` (+ `line` when given, + `file` when given). `file` is the path, relative to the case directory, of the file the diagnostic is reported in; without it, the diagnostic is in the entry file |
| `exhaustive` | When `true`, the listed diagnostics are the **only** ones permitted. Default `false` |
| `requires` | The capability (§17.1) that the case needs: `validate`, `render`, or `assemble` |
| `files` | `"all"` where the implementation has to read, or look for, other files than the entry file. Left out where one file is enough |
| `requires_config` | Optional. Configuration the case depends on, e.g. `{"document_root": "."}` (paths relative to the case directory), `{"answers": "answers.yaml"}` (assemble with this answers set, §T7), or `{"final": true}` (validate under the final option, §16.12). Runners that cannot supply it skip the case and report it as skipped |
| `spec` | Section the rule is defined in — informational |
| `note` | Why the case trips the rule — informational |

**Message text is never asserted.** §16.1 leaves diagnostic wording to implementations; a fixture
that pinned message strings would fail conformant validators. Only rule id, severity, and location
are normative.

**`exhaustive` defaults to `false`** because a document that violates one rule frequently trips
adjacent advisory checks — an unreferenced definition, a paragraph without a heading. Cases that are
genuinely isolated set it to `true`.

## Running the corpus

Implementations supply their own runner; this repository defines the data, not the harness. A
runner must:

1. For each `valid/` case — validate and assert **no Error-level diagnostics**, and with
   `exhaustive: true` no diagnostics at all beyond those listed. A case
   without `"files": "all"` may refer to other files: an implementation that does not read them must not
   report Errors because of that (§17.2).
2. For each `invalid/` case — validate `entry` and assert every listed diagnostic is present,
   matching on rule id and level (and line, where given). With `exhaustive: true`, assert nothing
   else is reported.
3. For each `assembly/` case — validate `template.lgd` and assert no Error-level diagnostics, then
   assemble it with `answers.yaml` and assert the output is **byte-identical** to `expected.lgd`
   — or, for a case with an `expected/` tree, that the set of output files is exactly the files in
   that tree (a file absent there must not be written; an empty file there is written as zero
   bytes) and each is byte-identical. Validate the output and assert no Error-level diagnostics
   (§T7.2 step 8). These cases need Assemble, for all files where the case's
   `case.json` says so (§17.1).
4. Run every case that the implementation's claim covers (§17.1): Render and Assemble include Validate, and
   all files include one file. Skip a case that the claim does not cover, or whose configuration the
   implementation cannot supply, and report it as skipped rather than passed — §17.2 forbids reporting
   checks that were not run.

The thirteen `assembly/` cases:

| Case | Exercises |
|---|---|
| `consulting` | Removing conditional sections, an alternative, an item, and a paragraph; stripping `when=` from anchors; `{{choose:}}` for a boolean and a choice; `text`, `date`, and `money` blanks (with a comment) in body and frontmatter, also in fields of its own (`tags`, `tax_number`) and in a list; decision defaults; removing drafting notes and `questions`; an unanswered blank left in place; blank-line collapse |
| `answers-as-written` | Values without quotation marks in an answers set and a default: `007`, `1200.00 EUR`, `500.10 EUR`; a number alone that takes its unit from the blank; one space before a currency or unit, and the singular for `1` only, also in frontmatter; a quoted `"false"`; a `null`, which is no answer (§T7.1) |
| `same-headings` | Headings with the same text: two that can appear together, of which neither has an automatic identifier, and two alternatives that share one, with a reference to it (§5.5, §T4) |
| `unusual-answers` | Answers inserted as `{{text: "…"}}` (§T7.3): with emphasis and link characters, quotation marks, and a backslash; with a heading marker at the start of a list item; and with digits at the start of a line, which the template text would complete to a list item |
| `frontmatter-and-defaults` | Removing an attachment and a remaining attachment's `when` entry; deleting an empty `{when=}` marker; a `duration` blank filled from a `default`; single- and double-quoted YAML escaping; a `{{choose:}}` phrase with brackets, inserted as `{{text: "…"}}`; an empty phrase alone on a line, `{{text: ""}}` |
| `draft-and-line-starts` | An unanswered declared blank keeps its type inline (a draft); an empty phrase at a line start before `2.`, a phrase of one space alone on a line, and a phrase that ends a line with spaces, all inserted as `{{text: "…"}}` |
| `plain-or-directive` | Each condition of §T7.3 at least once, met and not met: filled emphasis, a directive or comment before a blank, text that only looks like one (after a backslash, in code), table cells, `&` on both sides, spaces at the ends of a phrase, and empty phrases, also two in a row at the end of a line |
| `insertion-positions` | The same answers in different places of a draft: plain within a line and in a whole emphasis, in `{{text: "…"}}` after a bracket, at the start of a line, beside `*`, and after `&`; hard line breaks in an address; an empty phrase left out after a directive and before a comma, and kept as `{{text: ""}}` alone on a line, at the end of a line, and in a block quote; a table cell; leading spaces kept |
| `removal` | What takes the place of removed text: nothing between items of a list; an empty line where the first item of a list is removed, and before a line that would turn text into a heading; and `<!-- -->` where two lists, or a list and an indented paragraph, would join; a marker on its own line; conditional items before the first heading |
| `removal-beside-files` | Removed notes and paragraphs before and after an `{{include:}}` and at the start of an attachment file; a list after an `{{include:}}` whose file ends with a list; a heading inside a list item, which does not end a removed section |
| `ordered-lists` | Renumbering the remaining items of ordered lists that lose some: a first item directly after paragraph text, `10.` becoming `09.` with its nested list kept, a list numbered all 1, and a quoted list left alone |
| `marker-lines` | A deleted marker at the start of a line: the indentation stays before a comment, so the nested list stays nested; a line left blank is deleted, with the `\` that ended the line before it |
| `multi-file` | A kept included file filled with a blank and a `{{choose:}}`; a removed conditional include (its file not written); a conditional attachment file emptied by a removed section (written as zero bytes); a non-LegalDown attachment left out of the output |

## Coverage

**114 of the 115 rules in §16 and §T10 have fixtures.** The remaining one is recorded in
[`coverage.json`](coverage.json) with a reason, so the corpus never implies coverage it does not
have:

| Rule | Why there is no fixture |
|---|---|
| `content-not-rendered` | Depends on the files a renderer reads and on its style template, not on the document |

`coverage.json` is the machine-readable form, and every rule id appears in exactly one of its
three lists.

## Checking the corpus itself

[`verify.py`](verify.py) checks that the corpus is well-formed and honest — that every directory
names a real rule id of §16 or §T10, every expectation has the required fields and legal values, every
referenced file exists, every asserted line is in range and not blank, every assembly case has its
template, answers set, a valid optional `case.json`, and either `expected.lgd` or an `expected/`
tree whose files all correspond to input files and are free of template constructs, and `coverage.json` matches what is
on disk — including its total rule count against §16 and §T10. It also checks that every section
cited with § exists, and that both documents of the specification have the same version and date, and that the reference for AI models has at most 2,500 words. It does **not** validate or assemble LegalDown documents; that is an implementation's job.

```
$ python fixtures/verify.py
OK — corpus is self-consistent
```

Run it after editing fixtures, and after any change to the specification — it will catch a rule id
that was renamed out from under a fixture directory, and a reference to a section that is gone.
