Run via claude-opus-5-6 at high effort.

**Keep John's narrow scope, with one addition inside it: when a step takes a whole inner list and all the `when` values in that list agree, use that value.** This is still the bug in #25644, and the branch leaves it in place. With the values `[[true, true], [false, false]]`, a step that takes whole inner lists runs for both lists, although every dataset of the second is to be skipped. The fix is about 10 lines in `when_values_from`, the method this branch adds. It makes no workflow fail and doesn't touch John's open questions, which are about values that differ and lists that are empty.

The other two bugs should stay out, as John decided. Most of their fixes don't wait on a decision either, so they could be a small second PR. That would leave only the decisions in `conditional_subworkflow_map_over_26_2`.

| Scope | Verdict | Main reason |
| --- | --- | --- |
| As implemented | Good base, with the addition below | Fixes the issue's example, but not every nested list case with a clear answer. |
| Plus inner lists whose values agree | **Recommended** | Same issue, same method, only one possible answer. |
| Plus the `IndexError` when the values are all the same | Next PR, or here if John wants it | Three lines and no decision, but a separate issue that John left out. |
| Plus skipped nested subworkflows | Next PR, or here if John wants it | One changed line and a small method, but another cause and a separate issue. |
| The full parent branch | No | Makes some workflows fail, which is what John is still deciding. |
| #24168 / #23676 | No | Changes how many jobs run and the shape of outputs. |
| A smaller patch to the old lookup | No | Steps that map over deeper lists need the coordinates. |
| Target `release_26.0` | No | Would be a hand port, and John chose `release_26.2`. |

## Possible Decompositions

The branch adds 317 lines and removes 38. In `lib/galaxy` it is 72 added and 38 removed; the rest is tests.

**One PR, two commits (as it stands)**

1. `a519dfb951d`: baseline unit tests that also pass on `release_26.2`.
2. `ea864a6dbc3`: the fix, a framework workflow and unit tests.

The recommended addition fits in commit 2, or in a third commit with its own tests.

**One PR, three commits**

1. Baseline tests.
2. No behavior change: `walk_coordinates`, `element_at` and `rank` in `structure.py`, and the values move from `Tree` to `MatchingCollections`, still looked up by outermost position.
3. The fix: `when_values_from` uses the coordinate, with the tests that fail on the base.

**Two PRs**

1. Commits 1 and 2 above, as a refactoring.
2. Commit 3. It needs the first PR.

## Scope: as implemented

Each dataset of a nested list follows its own `when` value when the step inside runs per dataset. Steps that take whole inner lists, or map over an unrelated collection, keep the lookup by outermost position.

| Pros | Cons |
| --- | --- |
| <ul><li>Fixes the workflow in #25644 as written.</li><li>One bug and one idea to review: an execution's coordinate starts with that of its subworkflow execution.</li><li>No workflow newly fails.</li><li>Takes no side on #23676.</li><li>`lib/galaxy/workflow/modules.py`, which merged #25608 also changes, isn't touched.</li></ul> | <ul><li>The issue's opening sentence stays true for a step that takes whole inner lists, even where the right answer is clear.</li><li>A PR that says "Fixes #25644" would have to explain that exception.</li></ul> |

## Scope: plus inner lists whose values agree (recommended)

If a step's execution covers several subworkflow executions and their values are all the same, use that value. If they differ, or the inner list is empty, keep the lookup by position, as now.

| Pros | Cons |
| --- | --- |
| <ul><li>Same silent wrong result as in the issue, in the method the branch already adds.</li><li>Likely in practice: a condition per group gives every dataset of an inner list the same value. A tool that merges a list, with a `multiple="true"` input, is such a step.</li><li>No open question changes the answer. The parent branch gives the same one.</li><li>What stays wrong is then exactly what John is deciding.</li></ul> | <ul><li>About 10 more product lines and two or three unit tests, and preferably a second framework workflow.</li><li>An unrelated flat list inside a nested mapping can get a different value than before, because coordinates can't tell it apart. Neither value means anything there.</li><li>The commit message, docstring and debrief say that these steps are unchanged, and need an edit.</li></ul> |

<details><summary>What was checked</summary>

I ran the planner through the helpers in `test_map_over.py`, on a scratch copy of `ea864a6dbc3`, with and without the change. Inputs that take a `list` and `multiple="true"` inputs gave the same results. It was not run through a server.

| Values per inner list | `ea864a6dbc3` | With the addition |
| --- | --- | --- |
| `[true, true], [false, false]` | run, **run** | run, skip |
| `[true, true, true], [false]` | run, **run** | run, skip |
| `[true, false], [true]` | run, **skip** | run, run |
| `[true, false], [false, true]` | run, skip | the same |
| `[true], [false, false], []` | run, skip, skip | the same |
| `[true, true], [false, false]`, step over an unrelated list of 2 | run, run | run, skip |

The seven unit tests in `test_map_over.py` pass either way.

The third row was also seen on a server: the parent's polish debrief says that `[[true, false], [true]]` ran one job and skipped one on the base.

`when_values_from` in the parent (`78bbace061c`) already collects the values per shared prefix. This would be the same code, with the lookup by position where the parent raises the error. The fallback can apply per execution, as in the table, or to the whole step. Per execution fixes the third row too.

</details>

## Scope: plus the `IndexError` when the values are all the same

A step inside that maps over a longer list fails even without a condition, because the values are then `[None, None]`. If all values are the same, apply that one to every execution. Different values with a longer list would still fail.

| Pros | Cons |
| --- | --- |
| <ul><li>Three lines in `when_values_from`: test whether the values are all the same, instead of whether there is only one.</li><li>Only turns failures into completed runs. In the unit check, a list of 3 in a subworkflow mapped over 2 then gets three values.</li><li>Hits workflows without any `when`, so probably more users than #25644.</li></ul> | <ul><li>John left it out of this branch by name.</li><li>A different symptom with its own issue draft, `mapped_subworkflow_longer_inner_list_fails`, so the PR would explain two bugs.</li><li>Its test workflow expects a flat output, which #23676 changes to one list per sample. Reviewers may start that discussion here.</li><li>Different values with a longer list still fail, and that part does wait on a decision.</li></ul> |

## Scope: plus skipped nested subworkflows

The parent's third commit, `6d75b15e341`: a nested subworkflow sets its `when` values on a copy, so that later steps don't read them.

| Pros | Cons |
| --- | --- |
| <ul><li>One changed line in `modules.py` and an 11 line method. The test workflow is already written.</li><li>No design question: unrelated steps should not be skipped.</li><li>Also a silent wrong result.</li></ul> | <ul><li>John left it out of this branch by name.</li><li>Another cause, sharing an object, and it also happens with flat lists.</li><li>Brings in `modules.py`, which #25608 also changes, though not on that line.</li><li>Has its own issue draft, `skipped_nested_subworkflow_skips_later_steps`.</li></ul> |

<details><summary>A second PR with both</summary>

This and the previous scope together are about 15 product lines and two test workflows that exist on the parent. They could follow this branch as one PR or two. The parent would keep the error message for ambiguous steps, its API test, and the empty inner list question. The parent's index already says that only some of its parts wait on John.

</details>

## Scope: the full parent branch

`conditional_subworkflow_map_over_26_2`: all three bugs, and a failure with a message where no single value applies.

| Pros | Cons |
| --- | --- |
| <ul><li>Everything about these values in one review, already polished.</li><li>No step silently uses a value picked by position, except over unrelated collections.</li></ul> | <ul><li>Some workflows that completed now fail, on a release branch.</li><li>Fails for an empty inner list where the base was sometimes right. John hasn't decided that case.</li><li>Its record says to wait until #25608 is merged forward to `release_26.2`, which hasn't happened.</li><li>606 lines added against 317. #23369 covered similar ground, and its reviewer couldn't tell which bug it fixed.</li></ul> |

## Scope: #24168 or #23676

Run every step of a mapped subworkflow once per execution of the subworkflow. Then a step can't combine executions, and most of these lookups go away. mvdbeek's #24168 did this on `release_26.2` and is closed. #23676 is John's open draft on `dev`.

| Pros | Cons |
| --- | --- |
| <ul><li>Answers what the narrow fixes can't: which value a step gets when it covers several executions.</li><li>Matches what the workflow editor shows.</li></ul> | <ul><li>More jobs, and an extra level in some outputs, for existing workflows.</li><li>Over 5,000 lines and a database migration each.</li><li>#23676 is not hardened and has five open questions.</li><li>Leaves #25644 unfixed on `release_26.2`.</li></ul> |

This branch doesn't block that work. The coordinate helpers come from the same line of branches.

## Scope: a smaller patch to the old lookup

Leave the values on the tree and count datasets instead of outer lists in `_walk_collections`.

| Pros | Cons |
| --- | --- |
| <ul><li>A few lines, in one file.</li></ul> | <ul><li>Breaks a case that works: a subworkflow mapped over a flat list, with a step inside that maps over a nested one. All datasets of an inner list need the same value there.</li><li>Handling both cases needs the coordinates, which is what the branch adds.</li></ul> |

## Scope: target `release_26.0`

The lookup is the same on `release_26.0`, and mvdbeek's scheduling fixes in #25608 went there.

| Pros | Cons |
| --- | --- |
| <ul><li>Reaches servers on 26.0 and 26.1.</li></ul> | <ul><li>`workflow/map_over.py` doesn't exist there, so it is a hand port and a harder merge forward.</li><li>John chose `release_26.2` on 2026-12-27, and there is no user report.</li></ul> |
