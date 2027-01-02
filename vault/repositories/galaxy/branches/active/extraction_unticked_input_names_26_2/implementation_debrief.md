# Implementation debrief

**The workflow extraction form no longer chooses equal names for two inputs or two starred outputs, and an input that isn't checked no longer takes a name.** Two causes are left, both older: two files from one upload, and a double quote in a name. Polished since, see the [polish debrief](polish_debrief.md). It is one fix in one form, on `release_26.2`. The server didn't change.

## What the form does now

| Case | Before | Now |
| --- | --- | --- |
| A deleted Table, unchecked, and a Table that is used | The used one is called `Table (2)` | It is called `Table` |
| The same from a notebook that doesn't use the first Table | `Table (2)` | `Table` |
| Check an input whose name is taken | It already had a number | The input just checked gets one. No other name changes |
| Rename an input to a taken name | It gets a number, and the form says "Input renamed" | It gets a number, and a message says why |
| Star the outputs of two runs of a tool on one dataset | **Create Workflow** is disabled: labels must be unique | The second gets a number |
| Star an output and its copy in the history | The form blocks | The star moves to the one just starred, with its label. Both are one workflow output |
| Star a mapped output and an element of it that was copied into the history | The server refuses the workflow | Only the collection has a star. Added while polishing |

A label that the user **types** for an output or a step is still refused if it is taken. It can get a number only when the form chooses again: if its star is removed and set again, or its step was unchecked when it was typed.

## Where it is

Under `client/src/components/History/`:

- `WorkflowExtractionForm.vue`: `nameInput` and `labelOutput` number one input or output against the others that count.
- `WorkflowExtraction/labels.ts`: the rules for text (255 characters, spaces, numbers), which copy those of the server.
- `WorkflowExtraction/types.ts`: `starOutput`, and for each name both the plain one (`ownName`, `ownLabel`) and the one with a number (`newName`, `label`).

## Open questions

The field guides coordinator made the first two choices. They are not John's yet.

1. **Is a separate branch right?** It is a small branch on `release_26.2`, not a commit on draft PR #24225. So the fix can go into 26.2 without that PR, but the two conflict (see below).
2. **Which input gets the number?** The one just checked. The other choice is to number in the order of the list, which would rename an input that the user didn't touch.
3. **Should a number go away when its reason does?** Check both Tables, then uncheck the first: the second stays `Table (2)` if it had the number. I left it, because otherwise unchecking one input would rename another. Unchecking and checking it again removes the number.
4. **Should typed output labels get a number too,** as input names do? I kept the refusal. The [scope evaluation](scope_evaluation.md) calls this the closest call.

## Scope

Expanded once, after the [first evaluation](earlier_drafts/1/scope_evaluation.md): labels of starred outputs, and the message. See the [re-scope debrief](implementation_rescope_debrief.md). The [second evaluation](scope_evaluation.md) says to keep it as it is. The first version is an [alternative branch](alts/original_scope.md).

The [prepared issue](../../../issues_incubator/incubating/extraction_unticked_input_takes_name/index.md) speaks only of inputs. The PR text and its titles cover both.

Left out: two files from one upload request block extraction. It is another task, and #24225 seems to cover it.

## Conflicts with draft PR #24225

Tried against `f65c07955a2`. There are two conflicts in `types.ts`, three in the form, and some in its test. `navigation.yml` merges by itself.

| Where | What to do |
| --- | --- |
| `types.ts` | Keep `ownLabel` and `label` from here and `referenced_by_report` from there. Drop that branch's line for `label`, which isn't normalized. |
| Form, `selectedInputSteps` | Same code. Take the comment from #24225. |
| Form, opening | Keep this branch's, with `props.fromPageId`. Drop `uniqueInputLabel` and its loop. |
| Form, `exposeOutput` | Keep this branch's. |

**These merge without a conflict but are then wrong:**

- `onJobSelect` in #24225 calls `exposeOutput(output)`. It needs `exposeOutput(job, output)`. `vue-tsc` and one of its tests report it.
- **Starring a copy takes the star from an output that #24225 locks.** No test fails. The copies have to be locked too; the code is in [finding 5](thermo_nuclear_review.md).
- The tests here that open the form from a notebook must call `mountForm("history-1", "page-1")`.
- #24225 stars only one copy from a notebook, so `starOnce` may no longer be needed. `starOutput` is.

## Tests

| What | Result |
| --- | --- |
| Vitest: the form and `labels.ts` | 62 passed |
| Browser, Playwright, built client and real server: the 2 new tests, and 4 old ones for stars, labels and copied inputs | 6 passed |
| `vue-tsc`, eslint, prettier, black, ruff, isort | Nothing to report |

These ran on `6eea1ee688d`. For the two commits since then, see the [polish debrief](polish_debrief.md). Selenium wasn't run here, because this machine has no Chrome. CI runs it.

## Hardening

| Step | Result |
| --- | --- |
| [Normal review](subagents/rescope_review.md) | An output and its copy: fixed |
| [Test challenge](test_challenges_debrief.md) | Two weak checks made stricter, helpers shared |
| [Browser tests](polish_e2e_tests_debrief.md) | Uses the existing rename helper |
| [Codex](codex_review.md) | 5 of 6 findings fixed |
| [Strict review](thermo_nuclear_review.md) | 4 of 5 done, 1 is for the merge |
| [Baseline refactor](baseline_refactor.md) | Squash into 5 commits before a PR; a tested recipe is there. It needs a force push, so I left it to John |
| [Scope](scope_evaluation.md) | Keep |
| [Screenshots](screenshot_debrief.md) | 3 |
| Performance | Not run: no queries, endpoints or polling changed |

`6eea1ee688d`, which applies the Codex and strict reviews, was reviewed again while polishing. That found a mistake with mapped steps, fixed in `039e0dd0f40`.

## Snapshot

```
created .../differential-review/snapshots/20270102T172600Z-hardening-6eea1ee688d8.json
  hardening @ 6eea1ee688d8 vs origin/release_26.2 (merge-base 11dcd0b704f7)
  since 20270102T165502Z-implementation-e7f2b6a8c007:
    commits: 11 same, 0 rebased, 0 changed, 6 new, 0 dropped
    hunks:   9 carried, 11 changed, 17 new, 8 dropped
```
