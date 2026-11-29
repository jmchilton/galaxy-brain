# Review debrief: sweep fixes phase 2 (t28), batch 5 (FP-color, FP-B)

I acted on the review's should-fix and on nits 2–4, folding each into its cause commit. A related pre-existing gap the review found became its own commit. The range is `f21d695968b..c5f1d0174e7`, pushed as a checkpoint.

These two items came from the framework test tools' known-findings list on another branch:
- **FP-color** follows John's decision (2026-11-28) that every supported Galaxy validates color params (`afa302dc95d`).
- **FP-B** is about static `<data>` elements of an output `<collection>`.

The `color_value` and `collection_output_element` entries are removed from that list on its own branch, not here.

Not acted on:
- **A Galaxy-core question for John.** The review recorded a finding privately and rated it should-fix for Galaxy, not for this branch. It concerns which accessors of a color param read a value that Galaxy may not have checked. `$col` and `${col}` always go through Galaxy's check. Under John's decision the analyser still reads every color param as validated.
- **Nit 5.** An input and a top-level output share a name. The model lets the input win, but in Galaxy the output wins, except for filtered outputs. The model's reading over-reports at worst, and it is exact for filtered outputs, so it stays.
- **Nit 6.** An element is named like a configfile. Both readings are paths Galaxy chose, so it doesn't matter.
- **Catalogue item M (new, pre-existing FN, found by the phase 2 test challenge).** A local that is a container on one path and a string on another, then sliced or indexed, loses the string side's text. The details are in the private notes.

<details>
<summary>Review (non-sensitive)</summary>

The reviewer was a general-purpose subagent (Claude Opus 5.5), working read-only with probes. It reviewed `f21d695968b..82538a624f8`.

1. **should-fix, FP-B:** Galaxy binds element names only for collections it creates. A collection whose `<filter>` fails is never created, so its element names keep their earlier binding. That binding is a request parameter in a tool that keeps job parameters, or an input of that name otherwise. The first version cleared both.
   - Done: for a filtered collection, an element is read as an output only if its name is otherwise unbound and the tool doesn't keep job parameters.
   - New spec cases: `collection_filtered_request_parameter` and `collection_filtered_element_named_like_input`.
   - The spec runner now skips filtered outputs and builds collection elements the way Galaxy does (`filter_output`, `known_outputs`).
   - Done, as a separate commit (`c5f1d0174e7`): the same guard for a filtered top-level `<data>` in a tool that keeps job parameters. That was a pre-existing FN. Its spec case `output_filtered_request_parameter` does harm at the parent.
2. **question, FP-color: is there a route where an unvalidated color is rendered?**
   - `$col` and `${col}`: no, on every route. Galaxy checks a color as it reads the request (`from_json`) and again as it renders (`to_param_dict_string`).
   - Other accessors: see the private note above.
   - Done: the wording of the comment and the commit message is corrected.
3. **nit:** the spec runner's element creation. Done with item 1.
4. **nit:** the two new color reds pin unchanged behaviour. The commit message now says so, and the unit test is renamed `test_color_and_directory_uri_params`.
5. and 6. As listed above.

Checked and fine:
- **Color forms.** These are checked against Galaxy's validator:
  - empty;
  - ASCII alphanumeric names and bare hex;
  - `#rrggbb` (`#RGB` is rejected);
  - with `rgb="true"`, six hex digits rendered as a tuple.

  The model's charsets match. `colors_validated` is gone from code, tests and docs.
- **The FP-B binding.**
  - The quoted Galaxy code is confirmed (`ToolEvaluator.__populate_output_collection_wrappers`). Elements are bound last, so they win over inputs and top-level outputs.
  - `structured_like` parts and discovered elements stay undeclared.
  - Locals, `${x}` and `getVar`, `from_work_dir`, `format_source`, nested `list:paired` and names shared with conditionals all behave as in Galaxy.
- **Red at the parent.** Four FP-B review cases fail at the parent.

</details>

## Commits and regression (per commit, against the previous run)

| commit | cause | removed | added | changed | tool events |
|---|---|---|---|---|---|
| `cb5fb1716ae` | FP-color (`colors_validated` option removed) | 0 | 0 | 0 | 0 |
| `43b824eceb3` | FP-B, static collection elements are output paths | 14 in 3 tools (5 argument-injection medium, 6 option-injection low, 3 path-traversal medium) | 0 | 0 | 3 (medium to none) |
| `c5f1d0174e7` | a filtered top-level output in a tool that keeps job parameters (pre-existing FN) | 0 | 0 | 0 | 0 |

The 3 tools are 2 functional test tools and 1 corpus tool, and every removed finding names a static element of an output collection. FP-color changes nothing on this branch, because phase 1's FP-2 already read colors as validated by default.

At `c5f1d0174e7`:
- 1312 security unit tests pass;
- 133 tests in `test_security_review.py` and `test_security_review_datasets.py` pass;
- 5715 spec job tests pass, run alone.

Lint is clean, and mypy matches the parent.
