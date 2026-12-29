# Implementation debrief

```
created .../stock_tools_review_clean/differential-review/snapshots/20261128T185021Z-revision-08ce32c304e5.json
  revision @ 08ce32c304e5 vs origin/release_25.1 (merge-base fa9176afc8f9)
  since 20261128T030250Z-revision-22ff539f97ab:
    commits: 38 same, 0 rebased, 0 changed, 3 new, 0 dropped
    hunks:   61 carried, 0 changed, 6 new, 0 dropped
    new     b12912b4fc2d Baseline tests for the sample sheet to tabular tool
    new     2116bb3b9229 Keep one row per element in sample sheet to tabular output
    new     08ce32c304e5 Quote select values in the optional select and splitter test tools
```

**STATUS: READY**, with the decisions below. This pass measured the stock tools and the framework test tools with the newest analyser, against John's acceptance criterion: fixes pushed, and every finding either addressed or, for test tools, recorded as an explicit known failure. The previous debrief is `earlier_drafts/6/implementation_debrief.md`, and its content still applies.

- **Head:** `08ce32c304e` on `jmchilton/stock_tools_review_clean`, 41 commits on `origin/release_25.1`. The 3 new commits are a fast-forward over `22ff539f97a`.
- **26.1 alt:** `a5565d6c7f9`, with the same 3 commits on `d7fce338706` (`d38f3128975`, `7b28ba51f9a`, `a5565d6c7f9`). Also a fast-forward.
- **New branch:** `stock_tools_known_findings` at `bb67a7136b0`, off branch 1 (`590a784bd04`), pushed to `jmchilton`. It has its own record, `../stock_tools_known_findings/index.md`.

## What changed

| 25.1 | Subject | What |
|---|---|---|
| `b12912b4fc2` | Baseline tests for the sample sheet to tabular tool | An API test runs `__SAMPLE_SHEET_TO_TABULAR__` on int, string and boolean columns, with and without headers. It passes on the old tool. |
| `2116bb3b922` | Keep one row per element in sample sheet to tabular output | A tab, CR or LF in an element identifier, column name or value becomes a space. A red/green API test uses identifiers with a newline and a tab. |
| `08ce32c304e` | Quote select values in the optional select and splitter test tools | `select_optional{,_legacy}` quote label and value as one word, and the two splitter tools quote the value. The values are sanitized selects, so they print as before. |

- **sample_sheet newlines (deferred item):** fixed. Galaxy doesn't restrict element identifiers. Its column check, `has_special_characters` in `sample_sheet_util.py`, uses `re.match(...$)`, and `$` also matches before a trailing newline. The red test covers identifiers only, because a red case for values would depend on that check staying wrong.
- **HiGlass `uploaded_genomes` (deferred item):** not fixed. The variable starts as `""` and is then assigned by key, so every path that would fill it, or read a custom genome from it, raises before a command is rendered. The two lows on it can't reach a job. Making it a dict would switch on an untested feature with its own bug (it checks the identifier but removes the species name). The tool has no runnable tests, so that needs the image. This is left for John, or for upstream.
- **Interactive tools (private exclusions report, option 1):** nothing new to do. The clean heads already fix those templates, and under the newest analyser the interactive tools there have lows only. Details are in the private report the coordinator holds.

## Measurement

Analyser: `tool_security_review_spec` `e4da83767c8`, from a detached worktree at `~/tool_security/analyser_stock`. Branch 1 `590a784bd04` was run for comparison. Vulnerability findings, high/medium/low (no criticals):

| Group | 25.1 before | 25.1 after | 26.1 before | 26.1 after | origin/dev `4fe4a849d13` |
|---|---|---|---|---|---|
| `lib/galaxy` tools (collection operations, imp/exp, set metadata, data fetch, sample sheet) | 1/2/9 | 1/2/7 | 1/2/9 | 1/2/7 | 1/3/9 |
| Converters | 0/0/5 | 0/0/5 | 0/0/5 | 0/0/5 | 0/0/5 |
| `tools/` without interactive | 0/0/71 | 0/0/71 | 0/0/71 | 0/0/71 | 0/16/74 |
| `tools/interactive` | 0/0/6 | 0/0/6 | 0/0/6 | 0/0/6 | 15/16/21 |
| `test/functional/tools` | 1/18/74 | 1/6/58 | 1/19/80 | 1/7/64 | 37/26/89 |

- **Branch 1's analyser** gives the same stock-tool counts, except one extra Qiskit low on 25.1. On the test tools it gives 8/19/80, then 8/7/64, on 25.1, and 8/20/86, then 8/8/70, on 26.1. The difference is the spec's newer false-positive fixes (colors, `$__user__`, `paths_as_file`) minus one new spec false positive (`exit_code_from_file`).
- **Only removed findings.** Every per-tool difference between before and after is a removal: 2 sample sheet lows, 4 splitter mediums, and all 24 findings of `select_optional{,_legacy}`.
- **dev:** every high and medium on dev's stock tools is gone on both clean heads. Dev differs only because this branch isn't merged. The dev-only tools that have findings are test tools, listed below.

## Every remaining finding

**Stock tools (25.1 and 26.1 alike):**

| Findings | Tools | Decision |
|---|---|---|
| 1 high, 1 low | set_metadata: the server-built `__SET_EXTERNAL_METADATA_COMMAND_LINE__` | Exempt (own tool) |
| 2 medium, 3 low | history export: the server-built option string and `__EXPORT_TO_URI__` | Exempt; analyser FP-K |
| 2 low | history import: `b64encode()` output | Exempt; FP-G |
| 1 low | data_fetch: `request_json` | Exempt; FP-H |
| 1 low | upload1: `$paramfile` | Exempt |
| 45 low | Positional arguments to shipped scripts with no option parser: 5 converters, cellxgene's configfile script, and 38 in `tools/` | FP-E |
| 27 low | `data_column` values "only when the referenced dataset is empty", in joiner, mergeCols, sorter, the MAF tools, phenotype tools, bar_chart, grouping, and HiGlass `valuecol` | FP-D |
| 3 low | Values after `--` (Extract_features1, vcf_to_maf_customtrack1) | FP-C |
| 2 low | grep pattern files | FP-H |
| 1 low | gpass `${extra_files_path}/${base_name}` | FP-I |
| 1 low | HiGlass dbkey inside `#if dbkey in [literal list]` | FP-F |
| 2 low | HiGlass `uploaded_genomes` | Unreachable (above) |

**Framework test tools.** All remaining findings are listed as known failures on `stock_tools_known_findings`, as below. The 25.1 and 26.1 sets are subsets of dev's, minus the dev-only tools.

## Known failures for test tools

- **List:** `test/unit/tool_util/security/framework_tools_known_findings.yml`. Each entry names a tool (relative to `test/functional/tools`), a rule, a severity, a count and a reason, one line each. A `reasons:` map explains every reason, and an `unanalysed:` list pins the tools the review can't fully analyse.
- **Check:** `test_framework_tools_known_findings.py` reviews every XML tool there, in about 16s. It fails on any finding that isn't listed, any count that changed or went stale, a change in the unanalysed set, or a reason that is undescribed or unused. Its message prints the entries to add or remove in YAML form.
- **Where it lives:** with the analyser, on `stock_tools_known_findings`, a child of branch 1, because this branch has no analyser.
  - The list describes dev's test tools after this branch's test-tool commits. So the branch cherry-picks them from the 26.1 alt, which has the dev-only `collection_type_source_*` tools.
  - The three identifier tools take `22feb23fb4b`'s dev form, as the forward-merge note says. The dev regex commit's message says so.
  - The select quoting commit is included. The sample sheet commits are not, because they change stock tools.
- **Counts on that branch** (branch 1's analyser, dev test tools): 9/9/73, in 70 entries.

  | Reason | Entries |
  |---|---|
  | `echo_value` | 48 |
  | `color_value` | 8 |
  | `collection_output_element` | 4 |
  | `feature_under_test` | 4, plus the 2 unanalysed tools |
  | `galaxy_written_path` | 3 |
  | `file_named_by_test` | 2 |
  | `user_object` | 1 |

- **Verification:** framework tests of every changed test tool on the dev base, 28 of 28. The 972 security unit tests pass. ruff, black, isort and mypy are clean on the new test.
- **Cost of re-syncs:** the counts follow branch 1's analyser. A re-sync from the spec at `e4da83767c8` would turn the 12 color, `$__user__` and `paths_as_file` entries stale and add `exit_code_from_file`. The re-sync updates the list in the same change, which is the point of the check.
- **`color_value` caveat:** the reason cites `afa302dc95d`, which checks color values on every execution path. It is on dev and 25.1 but not on branch 1's base `ce63095e7a8`. On that base alone, the color findings aren't yet false.

## Analyser false positives (for the spec branch)

New in this pass:

- **FP-A** (spec only; branch 1 doesn't report it): `sh -c "exit \$(cat '$input')"` is reported as a high `nested-interpreter`, as if the dataset content were sh program text. In the inner shell, the output of a command substitution is only word-split and globbed, never parsed as code. Tool: `exit_code_from_file`.
- **FP-B:** the static `<data>` elements of an output `<collection>` (`$forward`, `$one`, `$two`) are output paths that Galaxy binds. The analyser reads them as undeclared job parameters: medium `path-traversal` and `argument-injection`, low `option-injection`. Tools: `collection_creates_pair`, `job_properties`.
- **FP-L** (branch 1 only; fixed on the spec by `3f6be6a07ad`, and the reviewer flagged it as an inconsistency): `$__user__.email` and `$__user__.addresses[0].desc` are read as unsanitized, while `$__user_email__` is read as sanitized.

Still open from the initial debrief:

| FP | What the analyser gets wrong |
|---|---|
| FP-C | `--` ends options for the next word only. |
| FP-D | Since `52c5f9dc180`, Galaxy rejects non-numeric `data_column` values. |
| FP-E | A leading dash can't make an option of a positional argument to a script that parses none. The analyser could read the tool-directory script. |
| FP-F | No narrowing by membership in a literal list. |
| FP-G | `b64encode` output is read as able to start with `-`. |
| FP-H | A data configfile that holds only one user value. |
| FP-I | A value inside a word that starts with a placeholder counts as leading the word. |
| FP-K | The server-built multi-word option string of the export tools. |

Fixed on the spec since branch 1: color params, `$__user__`, `paths_as_file`, and Qiskit's configfile low.

## Tests

All runs used `-p no:postgresql` and `~/tool_security/.galaxy-tests.lock`, one at a time. On 26.1 the runs used the `issue_25004_mapped_job_outputs_26_1` venv, as before.

| | 25.1 | 26.1 alt |
|---|---|---|
| API: the sample sheet tests in `test_tools.py` | 6/6. The new red test fails on the old tool. | 6/6 |
| Framework: `filter_attribute_value_splitter` (scratch conf) | 4/4 | 4/4 |
| Framework: `filter_multiple_splitter`, `select_optional{,_legacy}`, `gx_select_optional` | 6/6 | 6/6 |
| XSD, changed XMLs | 5 valid | 5 valid |

- **Render comparison** of the sample sheet configfile, with plain, empty-row and Unicode values, gave identical output. Identifiers and values that contain tabs, CR or LF are the only change.

**Review:** `subagents/review_stock_tools_acceptance.md` found nothing blocking. Its should-fixes are taken (populator reuse, split reasons, pinning unanalysed tools, the color caveat), apart from the validator fix and the trailing-newline red case.

**Test challenges** were not regenerated. The 3 new tests are the sample sheet API tests, and the rest of the change is a one-line quoting change in each of four test tools.

## Decisions for John

1. **The known-failures design:** a YAML list plus a unit test on a child of branch 1. It carries dev-adapted copies of this branch's test-tool commits. If both land, those copies fold into the forward merge.
2. **HiGlass `uploaded_genomes`:** leave it, as above, or make it a dict and fix the species check. The second option needs the HiGlass image to verify.
3. **Galaxy's sample sheet column check:** `has_special_characters` uses `re.match(r"^...$")`, which accepts a trailing newline. `re.fullmatch` would reject input nothing relies on. That change is outside this branch.
4. **PR grouping:** the sample sheet pair is a stock-tool change but sits after the test-tool group, to keep the push a fast-forward. Reorder it when the PR is split.
5. **Still open** from `earlier_drafts/6/implementation_debrief.md`: the `collection_type_source*` collisions, the 26.2/dev identifier exception, and the rest of that list.
