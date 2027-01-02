# Implementation debrief

**STATUS: READY.** The last scope evaluation keeps the scope, and no review left anything that blocks the branch.

Base `release_26.2` (`6452a70cad8`), head `589f02d874a`, 4 commits, pushed. No PR, and the [prepared issue](../../../issues_incubator/incubating/run_form_same_dataset_several_inputs/index.md) isn't filed.

## What it does

The form for running a workflow put the newest dataset into every required input that accepts it, and ticked each as done. A workflow with two tables could run with the same table twice, without a message.

- **If several required inputs would start on the same dataset or collection, they stay empty.** A note says why, and the run waits until each has a choice. This works in the simple and the expanded form, also when datasets arrive while the form is open.
- **If only one of them takes it as it is, that one keeps it.** A new FASTA file still fills the genome input, although a table input could convert it.
- **Everything else stays:** single inputs, optional inputs, inputs that start on different datasets, values from a rerun or a landing request in the simple form, the user's own choice, tool forms, and tool steps in the expanded form.

The server compares what the inputs would start on and sends `default_to_first_option: false`, as [#25255](https://github.com/galaxyproject/galaxy/pull/25255) does for text inputs. `FormData` now respects it.

## Questions for John

The branch follows the recommendations. None of them is confirmed by John.

| Question | My recommendation |
| --- | --- |
| Should all inputs stay empty, not only the second? | **Yes.** The form can't know which one the dataset is for |
| Should one input keep the dataset if the others would have to convert it or map over it? | **Yes.** Without this, a new FASTA file also empties the genome input. It was added by the first expansion |
| Is the same dataset sometimes right for both? | **Yes, and then it takes two choices.** The IWC workflow `hi-c-map-for-assembly-manual-curation` says to use haplotype 1 twice if there is no second one |
| Is `release_26.2` the right base? | **Yes.** #25255 went there, and it takes PRs. The bug is in 25.1 too |
| Should tool forms do the same? | **No.** They have no tick, and other fields such as column lists need a dataset |
| Should `enable_unique_workflow_defaults` be removed? It has done nothing since 2016 | **Yes, separately on `dev`** |
| A chosen dataset can be replaced by the newest one while the form is open (see below). Should it get its own issue? | **Yes, soon.** It is worse than this bug |

## Limits

- **Only what the inputs would start on is compared.** A landing request or the user can put a dataset into one input that another one holds too. That was so before. A note for every repeated dataset would be a new feature for `dev`.
- **Sometimes an input stays empty without need:** with tag filters, or if a landing request names a dataset that was converted before. That costs one choice.
- **A rerun in the expanded form** ignores the old values ([#24176](https://github.com/galaxyproject/galaxy/issues/24176)). Inputs that would repeat a dataset are empty there.

No existing browser test relied on the old behavior. One comment in the test of custom reports described it and was changed.

## Scope

One of two allowed expansions was used.

| Evaluation | Result | Version before it |
| --- | --- | --- |
| [First](earlier_drafts/1/scope_evaluation.md) | Expanded: [a note, and one direct match keeps the dataset](implementation_rescope_debrief.md) | [original scope](alts/original_scope.md) |
| [Second](scope_evaluation.md) | As implemented | – |

## Merging

Trial merges of `589f02d874a`, without running tests on the result. Only conflicts that plain `release_26.2` doesn't have:

| With | Conflicts |
| --- | --- |
| `dev` | `FormData.vue` and its test (since the [polish](polish_debrief.md)), `FormElement.vue` and its test, imports in `managers/workflows.py` |
| `fetch_import_failures_26_2` | `FormData.vue`, `navigation.yml` |
| `workbook_header_words_26_2` | None |
| [#25546](https://github.com/galaxyproject/galaxy/pull/25546) | As with `dev` without `FormData.vue`, and two new tests at the same place in `test_workflow_landing.py` |
| [#24786](https://github.com/galaxyproject/galaxy/pull/24786), [#25498](https://github.com/galaxyproject/galaxy/pull/25498) | As with `dev` without `FormData.vue`, which conflicts with plain `release_26.2` too |

Mostly, keep both sides. In detail:

- **`FormData.vue` on `dev`:** the condition needs `!acceptsEmpty.value && props.defaultToFirstOption`, and `FormSelect` both props. In the defaults, keep `modelValue` and drop `value`.
- **`FormElement.vue` on `dev`:** keep `isRequired` from `dev`, and drop the import of `linkify`.
- **The new client tests on `dev`:** use `modelValue` instead of `value`, and in `FormData.test.ts` `update:modelValue` instead of `input`.
- **`FormData.vue` with `fetch_import_failures_26_2`:** both the condition and the prop of `FormSelect` become `defaultToFirstOption && !awaitingSelection`.
- **Default files on `dev` (#24986):** these inputs start without a value, so they aren't compared. Nothing to do.
- **`navigation.yml`:** take the other branch's `selected_value`, and keep `no_selected_value` and `left_empty`.

## Found on the way, not in this branch

- **A chosen dataset can be replaced while the form is open.** If it isn't among the first 50 options and the history changes, the form takes the newest dataset instead, without a message. Seen in a component test and in the code, not in a browser. [What a fix needs](scope_evaluation.md#2-keep-a-chosen-dataset-that-isnt-in-the-first-50).
- **The server's first value for a collection input ignores the collection type.** The form corrects it, but a tool request without the parameter uses it.
- **Server and form filter tags differently.**

## Checks

| | Result |
| --- | --- |
| API tests of the run form | 18 pass, 4 of them new, with CI's strict check |
| New browser tests | 3 pass with Playwright and with Selenium, with the strict check. Without the fix, all 3 fail |
| Existing browser tests of run form, rerun and landing | 14 pass with Playwright, before the last review fixes. They were chosen by name, not the whole files |
| Vitest, `Form` and `Workflow/Run` | 409 pass |
| `test_data_parameters.py` | 23 pass |
| Types, lint, formatting | `vue-tsc`, ESLint, prettier, black, isort and ruff pass. Mypy reports one error, in `managers/notification.py`, which the branch doesn't change |
| CI on the fork | Queued on 2027-01-02. Two runs, Pulsar packages and CWL, are skipped because Galaxy has switched them off |

An earlier, longer browser run was stopped when the scope changed. In it, the two workflow export tests failed, because the local server has no Celery and doesn't offer those formats.

## Snapshot

```
created vault/repositories/galaxy/branches/active/run_form_repeated_datasets_26_2/differential-review/snapshots/20270102T032439Z-hardening-589f02d874a8.json
  hardening @ 589f02d874a8 vs origin/release_26.2 (merge-base 6452a70cad88)
  since 20270102T022321Z-implementation-2bc5b95a342f:
    commits: 1 same, 0 rebased, 1 changed, 2 new, 0 dropped
    hunks:   6 carried, 5 changed, 25 new, 7 dropped
    new     fd1b92e3e25e Build the option of a matched dataset in one place
    new     614d98d649e6 Say which data options only match through a conversion
    changed 589f02d874a8 Leave workflow inputs empty that would start on the same dataset (16 differing hunks)
```
