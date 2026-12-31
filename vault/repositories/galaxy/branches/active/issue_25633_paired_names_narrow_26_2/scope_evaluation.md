Run via Claude Fable 5.2 at default effort.

**Keep the scope as it stands: add nothing, drop nothing.** The seven commits fix all three points of #25633 and the same fit-once fault in the three other grids that shared it, and each behavior has a browser test that fails on the base. The two hardening commits that tidy `pairedOrUnpairedRows.ts` are not part of the bug, but they are behavior-preserving, pinned by tests committed first, and sit with the other two no-behavior commits at the front of the history, so John can split them off when the PR is opened without any code change. One thing found on the way belongs in its own issue, not here: a nested list of pairs (`list:list:paired`) appears to be built without its outer list. That is read from code and was not run.

This is the second scope evaluation. The first recommended the expansion to the other grids, which is now on the branch.

| Item | Verdict | Main reason |
| --- | --- | --- |
| The fix and the three other grids | Keep | One cause, one shared default, tested on each screen. |
| The move to `pairedOrUnpairedRows.ts` | Keep | Unchanged since the first evaluation; keeps the component under 1,000 lines. |
| Baseline tests and simplification of that module | Keep, splittable | Same output, pinned first; a split is a packaging choice. |
| Back to the builder-only alt | Leave out | Leaves three screens with the fault the issue describes. |
| `list:list:paired` built without an outer list | Separate issue | Not layout, not run, and older than this release. |
| Grid stops filling after both text columns are dragged | Leave out | The cost of keeping a dragged width; a design choice. |
| `useAgGrid` argument used by `RuleGrid` only | Later, on `dev` | Any edit to `RuleGrid.vue` conflicts with `dev`. |
| A narrower minimum for the data landing's checkbox columns | Leave out | `dev` already sets 100 px there and wins on merge forward. |
| Discard and Status in view at 400 px | Leave out, John's call | As in the first evaluation. |
| `.fasta` list identifier | Separate issue, already drafted | `issues_incubator/incubating/paired_list_identifier_only_extension`. |

## Possible Decompositions

The branch adds 517 lines and removes 166. Product code: the move is 125 added and 107 removed, the simplification 34 and 74, the fix 44 and 38, the other grids 37 and 26. Tests and selectors are 407 added and 51 removed.

**One PR (as it stands)**

All seven commits on top of #25634. Reviewers read the commits in order; the first four change no behavior.

**Two PRs: refactor, then fix**

1. `656786e3c15`, `cd9ec190da1`, `b99d58784ac`, `3610d1d1025`: baseline tests, the move and the simplification. Passes on `release_26.2` alone. It could target `dev` instead, since nothing in it fixes a bug.
2. `495e1523f02`, `3e5393e823e`, `f8cc6419c18`: the fix, the other grids and the run form test. Needs #25634 for the clipping assertion. It needs PR 1 only if PR 1 lands on `release_26.2`; if PR 1 goes to `dev`, the fix commit has to be redone against the unmoved component, which puts it back over 1,000 lines until the merge forward.

Order: #25634, 1, 2.

**Three PRs: refactor, builder, other grids**

1. The four no-behavior commits, as above.
2. `495e1523f02`: the builder only. This is the issue as filed.
3. `3e5393e823e`, `f8cc6419c18`: `FLEXED_COLUMN_DEFAULTS` and the sample sheet, collection sheet and data landing grids. This one could reference #25617, which has the same cause.

Order: 1, 2, 3. Between 2 and 3 the builder passes `useAgGrid` a do-nothing function to switch off the default fit.

**Only the newest two split off**

`b99d58784ac` and `3610d1d1025` go to `dev` after the merge forward, and the branch keeps the move. `git rebase` drops them cleanly: nothing later touches `pairedOrUnpairedRows.ts`.

## Scope: as implemented (recommended)

The paired builder's columns get minimum widths and flex, the pair cell gets per-line ellipsis and tooltips, the sample sheet, collection sheet and data landing grids take the same flexed defaults from `useAgGrid`, and the identifier builders move to a tested module and are simplified there.

| Pros | Cons |
| --- | --- |
| <ul><li>Covers every point of the issue and the same fault in the three grids that shared the code.</li><li>Four browser tests fail on the base at their own assertions, on both backends.</li><li>Removes the workflow run form's forced redraw and the default fit from `useAgGrid`.</li><li>Merges into `dev` and `release_26.2` without conflicts.</li><li>All reviews and test runs so far are of this tree.</li></ul> | <ul><li>Four of seven commits change no behavior, in a PR that says "Fixes #25633".</li><li>The simplification rewrites the code that builds the collection request, on a release branch.</li><li>Three screens the issue doesn't name change, and get a 125 px column minimum ahead of #25617's branch.</li><li>Eight files conflict with `issue_25617_sample_sheet_narrow_26_0` when that merges forward.</li></ul> |

<details><summary>Details</summary>

**Why the tidy commits stay.** The chain is: the fix's `minWidth` lines took the component past 1,000 lines, the first strict review moved two functions out, and the second strict review found four copies of one expression in the moved code. Each step is reasonable, and the result is a 76 line module with five unit tests where there were none. The risk is in `3610d1d1025`, which changes how the request's elements are written. The unit tests pin `list:list`, `list:paired` and `list:paired_or_unpaired`, and the builder E2E tests assert the identifiers of the collections created. `list:list:paired` is not pinned; see below.

**What stays valid.** Everything: the rescope review, the second Codex review (of `0a20b6eb1c1`, so not the last two test-only commits or the simplification), the strict review, the test challenge and the E2E polish.

**For the PR description.** The Codex finding about a grid that stops filling after both text columns are dragged; the 125 px minimum on the data landing's checkbox columns; and that `dev`'s `minWidth: 100` line in `FetchGrid.vue` can go after the merge forward.

</details>

## Scope: back to the builder only

Contract to the alt `issue_25633_paired_names_narrow_26_2_alt_original_scope` (`de2328ced87`): the builder and pair cell only, with the other three grids left to #25617's branch.

| Pros | Cons |
| --- | --- |
| <ul><li>One screen changes, the one the issue names.</li><li>No 125 px minimum on the other grids before #25617's branch brings it.</li></ul> | <ul><li>The sample sheet, collection sheet and data landing keep the empty space after a panel closes. #25617's branch adds minimum widths, not flex, so it doesn't fix that.</li><li>The builder keeps a do-nothing function passed to `useAgGrid`.</li><li>Loses three browser tests and the shared width helpers.</li><li>The first evaluation chose against it, and nothing found since changes that.</li></ul> |

Valid under this option: the first round's reviews in `earlier_drafts/1/`, and the builder tests. The second Codex review, the rescope review and the three `columns_follow_grid_width` tests no longer apply. The baseline tests and simplification could be rebased onto it unchanged.

## Scope: split out the no-behavior commits

Keep the behavior, and move the two newest commits, or all four no-behavior commits, to their own PR. See "Possible Decompositions".

| Pros | Cons |
| --- | --- |
| <ul><li>The fix PR is the fix: about 80 product lines and its tests.</li><li>A rewrite of request-building code is reviewed on its own, and could go to `dev`.</li></ul> | <ul><li>A third PR in a stack that already has #25634 under it.</li><li>If the move goes to `dev`, the component is over 1,000 lines on `release_26.2`.</li><li>The commits are already separate and first, so a reviewer can read them apart today.</li></ul> |

Valid under this option: all reviews and all tests. No code changes; only the last two commits' unit tests travel with the commits they pin. The trial merges with `dev` would need running again on each piece.

## Scope: `list:list:paired` built without an outer list

For "Nested List of Dataset Pairs", `pairedListIdentifiers` returns one `paired_or_unpaired` element per row and never groups by outer identifier, where `list:list` goes through `flatListIdentifiers` and does.

| Pros of fixing it here | Cons |
| --- | --- |
| <ul><li>It is in the module this branch moved, simplified and wrote tests for.</li><li>If real, it makes a wrong or refused collection, which is worse than a layout fault.</li></ul> | <ul><li>Read from code only. Nobody has built this type in a browser, here or in the strict review that first noted it.</li><li>Nothing to do with column widths, so it would not fit under "Fixes #25633".</li><li>The code is unchanged from before the move, so the fix likely targets an older release than this branch.</li><li>It would turn a behavior-preserving refactor into a behavior change and void its baseline tests' claim.</li></ul> |

<details><summary>What was read</summary>

`WhichBuilder.vue` offers the `list:list:paired` card, and `CollectionCreatorIndex.vue` sends that type to this builder. In the builder, only `list:list` takes the `flatListIdentifiers` branch. `pairedListIdentifiers` sets the element type to `paired` only for `list:paired`, so `list:list:paired` gets `paired_or_unpaired`, and the rows' `outerIdentifier` is not used. The pre-move code did the same. No unit or Selenium test names this type.

Not checked: whether the server accepts, rejects or reshapes such a request, and whether the grid shows the outer identifier column for this type.

</details>

Queue it per `GX_QUEUING_ISSUE_CREATION.md` once someone has tried it.

## Scope: keep the grid filling after every flexed column is dragged

Codex's one finding: after the user drags both Dataset(s) and List Identifier, no column is left to take up new width.

| Pros | Cons |
| --- | --- |
| <ul><li>No empty strip after a panel closes, whatever the user dragged.</li></ul> | <ul><li>Any fix overrides a width the user chose, or flexes the icon columns.</li><li>Before this branch the grid never followed its width, so it is no regression.</li><li>It takes two drags and a sideways scroll to reach.</li></ul> |

## Scope: `useAgGrid` without its sizing argument

Make `useAgGrid()` take nothing and let `RuleGrid.vue` call its own sizing function.

| Pros | Cons |
| --- | --- |
| <ul><li>The composable stops carrying one caller's policy. It was the strict review's largest open finding.</li></ul> | <ul><li>The two lines to change in `RuleGrid.vue` sit directly above a block `dev` adds; the edit conflicts on merge forward.</li><li>No user-visible effect.</li></ul> |

Do it on `dev` after the merge forward.

## Scope: the overlap with #25617's branch

`issue_25617_sample_sheet_narrow_26_0` is READY on `release_26.0` with no PR. It adds the same `READABLE_COLUMN_MIN_WIDTH` and `minWidth` lines to these grids, and calls a `resize()` that this branch removes.

| Pros of leaving both as they are | Cons |
| --- | --- |
| <ul><li>Different release branches, so neither can be stacked on the other.</li><li>The constant and its comment are word for word the same.</li><li>The conflicts exist against this branch's parent too; the re-scope added hunks, not files.</li></ul> | <ul><li>Whoever merges `release_26.0` forward resolves eight files, and must take this branch's side and drop that branch's `resize()` calls.</li><li>The resolution is written down only in this branch's notes.</li></ul> |

Nothing to change in either branch. The PR description should say which side wins.

## Scopes carried over from the first evaluation, unchanged

- **Discard and Status in view at 400 px**: leave out; pinning costs name width and a compact cell is a redesign.
- **Stop closing the Upload panel in the two screenshot tests**: leave; the swap test covers the narrow layout.
- **Back to the refit design** (alt `refit_on_resize`): leave out; the flex design has since been extended to three more grids and reviewed by Codex.
- **`.fasta` list identifier**: separate issue, drafted in the incubator.
