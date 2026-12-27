# Contributing to LegalDown

LegalDown is an open specification. Contributions are welcome — from typo fixes to new language
features.

The released version is **v0.2**. The specification in this repository is a draft of the next one:
breaking changes are still possible between draft revisions, and are recorded in
[`CHANGELOG.md`](CHANGELOG.md).

---

## Where to start

| You want to… | Go to |
|---|---|
| Ask a question, float an idea, or discuss a design | [Discussions](../../discussions) |
| Report an error, ambiguity, or contradiction in the spec | [Issues](../../issues) |
| Propose a concrete change | Discussion first, then a pull request |

**Design changes start in Discussions.** A pull request that changes the language itself is much
more likely to land if the design was agreed first — the specification's job is to be unambiguous,
and that is easier to settle in prose than in a diff.

Small corrections — typos, broken links, a validation row that contradicts its own section — can go
straight to a pull request.

---

## What makes a good specification change

LegalDown has a few standing commitments. A change that conflicts with one of these needs a strong
argument:

- **No hardcoded numbers in source.** Section numbers, list markers, and cross-reference text are
  generated at render time (§1.2). Anything that puts them back into the document is a regression.
  There are two exceptions: text quoted in a block quote, which is reproduced as written (§8.4), and
  the `number` of an attachment, which the author writes (§3.9).
- **Content and presentation stay separate.** How something *looks* belongs to the style template
  (§13.7), not the document.
- **Determinism.** Two conformant implementations must produce the same result for the same input.
  If a rule leaves room for interpretation, it is not finished — the identifier algorithm (§5.3)
  and the directive grammar (§11.2) are the reference standard for the level of precision expected.
- **Minimal extensions.** LegalDown extends CommonMark only where legal drafting genuinely needs
  it. Prefer reusing an existing mechanism over adding a new directive.
- **Every rule needs a severity.** A new requirement belongs in the tables of §16 or §T10 as an
  Error, Warning, or Info — otherwise implementations will disagree about what to do with it.
- **Say who reports a rule.** A validator reports every rule (§17.1), unless its row or table says that only renderers or an
  assembly do, as for `ref-not-enumerated`, which depends on the style template. Whether a check needs other
  files than the document need not be said: §17.1 says once what that means.
- **Templates have a document of their own.** What concerns only questions, conditions, choices, drafting notes, or
  assembly belongs in `spec/legaldown-templates.md`. A rule of the main document that differs in a template gets a row
  in §T1.2, not a remark in the main document.

---

## Pull request checklist

A specification change usually touches more than the specification. Before opening a PR:

- [ ] **[`spec/legaldown-spec.md`](spec/legaldown-spec.md)** or
      **[`spec/legaldown-templates.md`](spec/legaldown-templates.md)** — the normative change, including any
      validation rows (§16, §T10)
- [ ] **[`llm/legaldown-spec-llm.md`](llm/legaldown-spec-llm.md)** — the short reference for AI models, if
      an author must know the change to write a document. It has syntax and advice, no list of rules, and
      at most 2,500 words (`python fixtures/verify.py` counts them): when something goes in, look for
      something that can go
- [ ] **[`README.md`](README.md)** — if the change affects the introductory material or examples
- [ ] **[`examples/`](examples)** — if the change adds a feature, add or extend an example, and
      update the feature-coverage table in [`examples/README.md`](examples/README.md)
- [ ] **[`CHANGELOG.md`](CHANGELOG.md)** — a dated entry under `[Unreleased]` (format below)
- [ ] **The `Revision:` date** — bump it in both documents when either changes
- [ ] **[`fixtures/`](fixtures)** — a fixture per new or changed rule (see below); if the change
      touches template assembly (§T7), add or update a byte-exact case in `fixtures/assembly/`
- [ ] Cross-references still resolve — section numbers shift when sections are added
      (`python fixtures/verify.py` finds references to sections that do not exist)

If you deliberately skip one of these, say why in the PR description. Reviewers check for this.

### Changelog entries

Entries follow [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) with a few local
conventions. Look at existing entries for the shape:

- A short paragraph explaining **why** — what was broken, ambiguous, or missing
- `#### Added` / `#### Changed` / `#### Removed` sections as needed
- A `#### Validation changes` table with **Rule | Before | After** whenever severities move
- A `#### Files touched` list
- Breaking changes get a blockquote at the top of the entry and a migration note

---

## Examples

Every document in [`examples/`](examples) must be **valid** under the current specification — no
Errors. Warnings and Info notes may be configuration-dependent (see the notes in
[`examples/README.md`](examples/README.md)), so "no Errors" is the bar a contributor can actually
verify. When you add a feature, add or extend an example that exercises it, and
update the feature-coverage table in [`examples/README.md`](examples/README.md) so the claim and
the file agree.

## Fixtures

[`fixtures/`](fixtures) is the conformance corpus: one directory per rule id, holding a
document that trips that rule and the diagnostic a validator must produce. It is what lets
independent implementations verify they agree.

When you **add or change a validation rule**:

- Give it a **rule id** in a table of §16 or §T10 (§16.1) — stable, lowercase, never renamed or reused
- Add `fixtures/invalid/<rule-id>/` with a case that trips it, and an expectation file recording
  rule id, level, and line — **never message text**, which §16.1 leaves to implementations
- If the rule cannot be exercised by a document — because it depends on a style template or on the
  implementation rather than the input — record it in `fixtures/coverage.json` under
  `not_mechanically_testable` with a reason, rather than writing a fixture that does not test it
- If the rule is checked only when assembling a template, or only under the final option (§16.12),
  say so in the expectation with `"requires": "assemble"` or `"validate"`, and `requires_config`
  (`{"answers": "answers.yaml"}` or `{"final": true}`)
- Run `python fixtures/verify.py`, which checks the corpus is self-consistent and that every rule
  id is accounted for
- Write `"files": "all"` into the expectation where the case needs other files than its entry file
- Run `python tools/reader.py`, which reads the fixtures, the examples, and the samples in the README and the
  reference for AI models, and compares what it finds with what
  they expect. It knows only the rules listed at its top (needs `pip install markdown-it-py pyyaml`)
- When a change makes existing documents invalid and a script can convert them, extend `tools/migrate.py` and its
  tests (`python tools/test_migrate.py`)

When you **change how assembly works** (§T7), add or update a case in `fixtures/assembly/` — a
template, an answers set, and the exact output a conforming assembler must produce. Assembly is
specified to be byte-identical across implementations, so these cases are compared byte for byte.

---

## Style

- **Conformance keywords** — MUST / MUST NOT / SHOULD / SHOULD NOT / MAY, per §1.5. Use them
  deliberately; prose that sounds normative but uses none of them will be read inconsistently.
- **Say who is bound.** "Renderers MUST…", "Validators SHOULD…", "Authors MAY…" — a requirement
  without a subject is ambiguous.
- Reference sections as `§5.3`, and keep a link to the section where the reader may need it.
- **Match the surrounding file's line-wrapping.** `spec/legaldown-spec.md` and
  `llm/legaldown-spec-llm.md` keep each prose paragraph on a single line, so that an edit produces a
  one-line diff instead of a reflow; `CHANGELOG.md`, `CONTRIBUTING.md`, and the example documents
  wrap at roughly 100 characters. Do not reflow a paragraph you did not otherwise change.
- Examples should look like real legal documents, not `foo`/`bar`.

---

## Licensing

The specification is licensed under [CC BY 4.0](LICENSE). By contributing, you agree that your
contribution is licensed under the same terms. The documents in [`examples/`](examples), and the samples in
the README and in the reference for AI models, are released under CC0 1.0, so that anyone can copy them into a contract; by contributing one, you agree to that.

These licenses cover this repository's contents. They do **not** cover
software that implements LegalDown — parsers, validators, renderers, and editors may be released
under any license their authors choose.
