# Implementation debrief

**STATUS: READY.** There are eight commits on branch 1 (`tool_security_static_findings` at `9e7076ae5c8`). The head is `e7ec3e56ae3`, pushed to `jmchilton/tool_security_unsure_docs`. The coordinator merges them into branch 1.

## What it does

`doc/source/admin/tool_security_review.md` has a new generated section, "When the review is unsure". It is built from `spec/unsure_docs.yml` by the findings-docs mechanism in `spec/finding_docs.py`. Every example in it is a spec case the tests review.

The section covers:
- **The definition** (John, binding). For every rule, each place gets a finding, clean, or unsure. Silence is no fourth result.
- **Terms.** Plain value, unchecked location, uncheckable code, failed review, not analysed. It covers the `unchecked_locations` / `uncheckable_locations` naming.
- **The four reasons a location is unchecked.** Each has a shape, what a tool author can do, and a spec example with its tool and the review's output.
- **The five uncheckable codes.** Each has its shape, its examples, and a fix linked to the findings page.
- **Template code the review follows.** Template code by itself is not unsure.
- **Known gaps.** Every spec case with a `known_gap`, with what the review should give.
- **Outside the review's claims.**
- **What each design does with each kind of tool.**
  - The design columns are the review (CLI), the per-job check (branch 3 at its defaults) and the refusal after patching (branch 4 at `high`).
  - There are notes on the non-default settings.
  - A generated table gives each example's unchecked reasons, codes, kind and findings at `high` or above.

## Commits

To port back to `tool_security_review_spec`, after the findings-docs commits `4f5b3fbb58c` and `9e7076ae5c8`:
1. `e1ae64d71c8` "Baseline tests: spec cases where a sed command or Perl code makes letters alone code". Two spec tools.
2. `9907188631d` "Document what the tool security review is unsure about, backed by spec cases". Adds `unsure_docs.yml`, `finding_docs.py` (`unsure_problems`, `unsure_markdown`, and `--unsure <path>`, which rewrites the section in place), the tests and the generated section.
3. `82604745c30` "Name a variable's name and a sed command in uncheckable-letters-are-code". `classify.DESCRIPTIONS`. On the spec branch, this is `codes.py`.
4. `2950734322c` Review 1 fixes. The design columns are optional. The CLI column is checked through `FailOn`.
5. `e19ce2db751` "Baseline tests: spec cases for each shape a rule names, and the review's known gaps".
   - Ten claim tools.
   - Eight gap tools.
   - The `known_gap` expectation on `ReviewExpectation` (`spec/__init__.py`).
6. `5674b99fa8c` "Pin each shape a rule's description names to a spec case".
   - `claims` in `finding_docs.yml`, checked by `_claim_problems`.
   - Known gaps can't be examples.
   - `rules.DESCRIPTIONS` no longer names `os.path` (`template-file-io`) or `.dataset` (`template-model-access`).
7. `c62e4616c99` The definition, the known gaps and the outside-claims list in the account. `mutator_passed_on` becomes the every-rule gap G0.
8. `e7ec3e56ae3` Review 2 fixes.
   - User-value variants of the gaps.
   - `gap_here_string` and `gap_setuid`.
   - The pipe-into-python gap moves to `nested-interpreter`.
   - `expect` is validated and defaults to the rule.
   - Shapes are matched as whole words.

**Regenerate:**
- `python -m galaxy.tool_util.security.spec.finding_docs --unsure doc/source/admin/tool_security_review.md` for the section;
- `python -m galaxy.tool_util.security.spec.finding_docs > doc/source/admin/tool_security_findings.md` for the findings page;
- the `docs.py` spec section as before.

### Port-back notes

- **No `classify.py` on the spec branch.** The analyser-coupled parts of `finding_docs.py` must be adapted there, or the catalog modules ported first:
  - `UNCHECKED_REASONS` (`NOT_CHECKABLE` and `READS_BY_NAME` come from `classify`);
  - `Reviewed.kind()` and `fails_on()` (the CLI's `FailOn`);
  - `SECTIONS` and `DESCRIPTIONS`.

  There, the per-job column could be computed from the real runtime, not stated.
- **`test_every_case_has_jobs`.** The 22 new cases need jobs on the spec branch.
  - Claim cases: green jobs, plus red jobs with a code where they refuse.
  - Gap cases: green jobs, since they run today.
- **The new fields.** `known_gap` on `ReviewExpectation` is new, so the spec's `SpecCase` needs it.
- **Python 3.9 typing.** `Rule | None` and `str | None` in pydantic fields need `Optional`. `main(argv: list[str] | None)` is fine under `from __future__ import annotations`.
- **Description text.** Port it to `codes.py`: the `letters-are-code`, `template-file-io` and `template-model-access` descriptions.
- **Expected conflicts.** Re-sort `MANIFEST.in`. Append to `cases.yml`. Regenerate the docs sections.

## Consistency and proposals

`consistency_report.md` holds the definition, a summary of each branch against it, and the claims table (#1 to #22).

It also lists the known gaps, G0 to G10, each with a spec case.

It has the analyser items for the spec branch (S1 to S9), with blast radius over `~/tool_security/corpus`. Of 3,698 tools reviewed:
- **S1.** 12 not-analysed tools gain `uncheckable-not-analysed`.
- **S2, file operands.** As a tool-level unsure code, at least 383 tools (text values) or 700 (any user value). As a modelled `path-traversal` for the reading programs, at least 68.
- **S3 to S9.** `os.path` calls: 7 tool files and 1 macro. `.dataset`: 5. `.history`: 3. The env dump: at most 1. Base64 blobs, process substitution, here-strings, piping into interpreters and setuid: 0 each.

It has the proposed changes for branches 3 and 4 and for the artifact page, all unmade.

## Checks

- **Tests.** `test/unit/tool_util/security` passes: 1,083 tests at `e7ec3e56ae3`, up from 1,032.
- **Lint.** ruff, black and isort are clean. mypy is clean on `finding_docs.py`, `spec/__init__.py` and `rules.py`.
- **Sphinx build.** A minimal build with Galaxy's MyST settings built both pages with `-n` and no warnings. The links to the findings page's code anchors resolve.

## Not done here

- **Analyser changes.** They are S1 to S9, for the spec branch. The analyser is unchanged on this branch, apart from description text.
- **Claims for the uncheckable codes' named shapes** (`chr()`, a decoder, `re.sub`, ...).
- **Edits to branch 3, branch 4 and the artifact page.** These are proposals only.
- **The parent record.** `tool_security_static_findings` should list `tool_security_unsure_docs` in `child_branches`. I did not touch it, because only this branch directory is mine to write.

**Reviews.** See `subagents/review_1.md` and `subagents/review_2.md`.
