Follow-up to 🔀 #24113 - backport it to `release_26.2`, where nine icon controls ignore clicks, and fix the paired list Swap button it revives.

On `release_26.2` the click handlers on these controls never run:

| Where | Dead control |
|---|---|
| List of pairs builder | Swap, Unpair and Remove in each row |
| Rule Based Data Import | The upload icon in the title, for a click or a dropped workbook |
| History export | Copy export URL |
| Dataset details | Copy URI |
| Object store filter | Remove Filter |
| Person and organization forms | Hide Attribute |

#24113 fixed this on `dev`, and the discussion there agreed that 26.2 needs it. Commits 1-4 are that PR, cherry-picked unchanged. ***The button markup is #24113's own; the only markup added here is two `data-description` attributes for a test.***

***Commits 5-9 are new here and not on `dev`: one test for the backport, then a fix for Swap.*** With only the backport, Swap becomes clickable and misbehaves: the row doesn't change, and Unpair afterwards adds two unpaired rows while the pair stays.

| Swap, then Unpair | |
|---|---|
| Backport alone | ![Two unpaired rows, and the pair row still there below them](screenshots/backport_only_swap_then_unpair_grid.png) |
| This PR | ![Two unpaired rows and nothing else](screenshots/swapfix_after_swap_then_unpair_grid.png) |

***The Swap fix goes to 26.2 first because the backport is what makes Swap clickable here; `dev` has the same bug and gets the fix when this merges forward.***

***26.1 runs Vue 2, where these icons already respond to clicks, so the backport doesn't apply there.***

<details><summary>Why the icons were dead</summary>

26.2 runs the client in Vue 3 compat mode, which keeps `@click` and other listeners on a `<FontAwesomeIcon>` from reaching its `<svg>`. Commit 1 opts `FontAwesomeIcon` out of that; commits 2-4 move the handlers onto real buttons and links, which are also reachable by keyboard. Two unit tests show it on unmodified `release_26.2`: `compat-config.test.ts` clicks a bare icon with a listener, `BuildFileSetWizard.test.ts` clicks the workbook upload icon, and neither handler runs. With the backport, the workbook icon, Unpair, Remove and Copy URI were also checked by hand in a browser; export copy, Remove Filter and Hide Attribute were not.

</details>

<details><summary>Why Swap was broken, and the fix</summary>

`onSwap` in `PairedOrUnpairedListCollectionCreator.vue` exchanged `forward` and `reverse` on the pair object in place. Two things followed:

- The grid row's id is built from the forward dataset, so it went stale. Unpair, Remove and the history reconcile find a row by rebuilding that id, and they missed.
- AG Grid saw the same object under the same id and didn't redraw the row.

`onSwap` now replaces the row with one that has the exchanged datasets and the new id, in the same position, keeping its list identifier and status. Remove after Swap now removes the row. The row text after Swap, read from the page:

```
FORWARD 2: becausethenamesarentalike.fasta REVERSE 1: thisdoesnotmatch.fasta
```

</details>

<details><summary>Commits</summary>

1. Run `FontAwesomeIcon` in Vue 3 compat mode so icon listeners fire (#24113).
2. Buttons for the copy, remove filter and hide attribute icons (#24113).
3. Buttons for the remove, swap and unpair icons in collection builders (#24113).
4. Move the workbook upload click and drop handlers onto the anchor (#24113).
5. A unit test that clicks the workbook upload icon. It fails on `release_26.2` and passes with commit 1 or commit 4.
6. Baseline unit tests for Swap, which pass before the fix: the created collection has forward and reverse exchanged, and an edited list identifier survives.
7. The Swap fix, with two unit tests that fail without it (Remove after Swap, and a swapped pair whose dataset leaves the history).
8. `test_build_paired_list_swapped`, a Selenium test: swap, check the row, unpair and re-pair, create the collection, and check forward and reverse through the API. It fails at the first check after Swap with the fix reverted.
9. Selects the swap button by its icon class again, like the link and unlink buttons beside it, so the pair cell merges into `dev` without a conflict.

</details>

## Risks

Risks are minimal - this change doesn't lock Galaxy into particular difficult to change choices (a two-way door). Two things are visible to users: eight of the icons become small buttons, with a button's padding and focus ring, and Swap now refreshes the grid. From reading the code, a refresh puts manually dragged rows back in their original order, as Unpair, Remove and Pair already do; that was not tried in a browser.

<details><summary>Risk Review Advice</summary>

Merging forward to `dev` conflicts in `compat-config.js`, `FilterObjectStoreLink.vue` and `ExportLink.test.ts`, where `dev` already has #24113; keep `dev`'s side. The Swap commits merge without conflict.

The `onSwap` change is ten lines and worth reading in full. The invariant it restores is that a pair row's id always matches its current forward dataset.

</details>

## Context

Builds on 🔀 #24113. Alternative kept on 🌿[`backport_24113_icon_listeners_26_2_alt_original_scope`](https://github.com/jmchilton/galaxy/tree/backport_24113_icon_listeners_26_2_alt_original_scope) - the first five commits only, a pure backport that leaves Swap clickable and broken. Developed with [John's Galaxy Brain Branch Factory](https://galaxy-brain.jmchilton.net/factory/galaxy-branches/).

## Human Review

(PUBLISHING_AGENT: Please include the contents of BRANCH_DIRECTORY/human_review.md before publishing this. If that file doesn't exist please double check that this PR should be published - if user confirms yes publish without this section.)

## Agentic Checks

### ✅ [Scope Evaluation](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/GX_PROCESS_SCOPE_EVALUATION.md)

<details><summary>Keep the scope: the backport of #24113 plus the Swap fix is the right size for one <code>release_26.2</code> PR.</summary>

- Swap was the one repaired control that looked broken on its first click. The fix can only be seen in a browser on 26.2 with the backport under it, so the two belong together here.
- Not taken:
  - Three older bugs behind the workbook upload icon (an empty workbook, a second workbook keeping the first one's mapping, a rejected drop leaving the icon highlighted). Two are reachable on 26.2 without this PR, and only one was seen in a browser.
  - Keeping a manually dragged row order across Swap, which every other grid action also loses.
  - Going back to a pure backport, which ships a button that misbehaves.
- Open: `onSwap` is the same on `release_26.1` and older, where the swap icon has always been clickable, so the stale row id is reachable there. That was read, not run, and would be its own PR.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/backport_24113_icon_listeners_26_2/scope_evaluation/). Run via Fable 5.2 (claude-fable-5-2) at unknown effort.

</details>

### ✅ [Cursor's Thermo Nuclear Review](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/prompts/thermo-nuclear-code-quality-review.md)

<details><summary>The Swap fix is the right shape for a release branch: one function, no new abstraction.</summary>

- It restores the invariant every lookup relies on: a row's id matches its forward dataset.
- The fix first took the component from 991 to 1,002 lines; a shorter comment put it at 999.
- Building the row with `{ ...row, datasets: swapped }` and not `pairedRow(swapped)` is deliberate: the latter would reset the identifier and status.
- Follow-ups for `dev`: move the row model into a composable, and stop deriving the row id from state that Swap changes.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/backport_24113_icon_listeners_26_2/thermo_nuclear_review/). Run via Fable 5.2 (claude-fable-5-2) at low effort.

</details>

### ✅ [John's Galaxy Test Challenges](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/GX_PROCESS_CHALLENGE_TESTS.md)

<details><summary>Two unit tests dropped as restating the implementation, one widened; 11 of 13 pass before the fix and all 13 with it.</summary>

- Dropped: a test asserting the new row id and object identity, which proves nothing about a redraw with AG Grid stubbed, and an unpair test the Selenium test repeats.
- Widened: the baseline test swaps the first of two pairs and checks both in order, which pins that a swapped row keeps its place.
- With the fix reverted, the two remaining fix tests fail at their own assertions (`['pair:a']` is not `[]`; `['pair:a', 'single:b']` is not `['single:b']`).

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/backport_24113_icon_listeners_26_2/test_challenges_debrief/). Run via claude-fable-5-2 at low effort.

</details>

### ✅ Second Frontier Model Review

<details><summary>No defect found in the Swap fix; one of three findings acted on.</summary>

- Acted on: the unit tests reuse the existing `DatasetPair` type.
- Not acted on: Swap resets a manually dragged row order (see Risks), and shared setup helpers that would mean editing existing tests on a release branch.
- The review read the diff and the surrounding code; it ran no tests.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/backport_24113_icon_listeners_26_2/codex_review/). Run via gpt-6.3-astra at the effort Codex reported as "none".

</details>

### ✅ [Refactoring of base branch](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/GX_PROCESS_REFACTOR_BASELINE.md)

<details><summary>No refactoring of the base branch was performed; one test moved into the baseline commit.</summary>

The cherry-picks stay identical to upstream, and the fix extracts no helper and moves no code. The baseline commit touches one test file that the earlier commits don't, so it applies to `release_26.2` on its own.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/backport_24113_icon_listeners_26_2/baseline_refactor/). Run via Fable 5.2 (claude-fable-5-2) at low effort.

</details>

### ✅ [John's Agentic Checklist](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/gx_pr_checklists/GENERAL.md)

<details><summary>All 6 items pass.</summary>

- [x] What does the user see when it fails? A rejected workbook shows a dismissible error alert; a swap, remove or unpair that can't find its row does nothing and shows no message.
- [x] Is the diff free of unrelated or stale generated changes? Yes!
- [x] Are unit tests not just testing the literal implementation? Yes.
- [x] Are baseline tests in their own leading commits (if applicable)? Yes: `463ea263bf2` is test-only and directly precedes the fix, though it is sixth on the branch, not first.
- [x] Are the comments free of excess archeology? Yes.
- [x] If comments contain some description of previous implementation, bugs, etc.. - what purpose do they serve? N/A

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/backport_24113_icon_listeners_26_2/pr_checklist/). Run via Claude Fable 5.2 at medium effort.

</details>

## How to test the changes?
- [x] I've included appropriate [automated tests](https://docs.galaxyproject.org/en/latest/dev/writing_tests.html).
- [x] Instructions for manual testing are as follows:

<details><summary>Manual steps</summary>

1. Build a list of pairs from two datasets and pair them. Swap should exchange forward and reverse in the row; Unpair after that should leave two unpaired rows.
2. Export a history to a link. Clicking the link icon next to the export URL should copy it.

</details>

## License
- [x] I agree to license these and all my past contributions to the core galaxy codebase under the [MIT license](https://opensource.org/licenses/MIT).
