Run via Claude Opus 5.6 at high effort.

**Recommendation: keep everything, and add a modest set of related fixes: 10 source files (6 already in the diff) and about 8 test files.** Each is a defect the notes already list, in code this branch changes or right beside it, with no design to settle.

| # | Add | Source files | Tests |
| --- | --- | --- | --- |
| 1 | Connect the labels the form commit missed: `label-for` on both "Height" fields; drop the dead `label-for` on "Action Links", as was done for the two dates; name the `FormValueList` group by its title | `ConfigureVisualization.vue`, `ConfigureVitessce.vue`, `BroadcastForm.vue`, `FormElement.vue`, `FormValueList.vue` | 3 existing specs |
| 2 | Remove the two wrappers in the record field editor that put "move down" on both buttons; the column editor beside it has none | `FormRecordFieldDefinitions.vue` | None exists |
| 3 | Fill the empty "select" header at the root of the remote file browser, for screen readers only. The upload panel's table has the same gap | `RemoteFileBrowserContent.vue`, `RemoteFilesUpload.vue` | 1 |
| 4 | Clicks inside an expanded upload batch no longer collapse it | `BatchUploadGroup.vue` | 1, new |
| 5 | Dropping a dataset or workflow on the activity bar adds its shortcut again, in its own commit | `ActivityBar.vue` | 1 existing spec |
| 6 | Run the existing axe check on a history panel with items, and on the history cards | None | `test_history_panel.py`, `test_histories_list.py` |

Remove nothing. The rest is separate work, and four items need John: see [Questions for John](#questions-for-john).

Evaluated `fb9c5c3aa8f..6f50af82c7f`: 114 files, +1852/−797, of which 38 are tests (+742/−32). I read code and did trial merges; I ran no tests and no browser.

## Possible Decompositions

For John to choose from, not a recommendation. Sizes are after squashing the fixups, and without the additions above.

**The pieces**

| Piece | Content | Size |
| --- | --- | --- |
| **N** Nesting | Empty headings, cards, history items, activity bar, tool sections, and the baseline E2E tests | 28 files, +995/−394 |
| **L** Names and structure | Heading order, form labels, drilldown, multiselect patch, table headings, chart menu, job and dataset lists | 57 files, +507/−215 |
| **V** Look | Red buttons, 24px targets, library buttons, underlined links, page diffs, tool source colours | 25 files, +221/−172 |
| **W** Warnings | `FormSelect` types, AG Grid, data dialog search | 7 files, +129/−16 |

**What depends on what**, from trial merges (text conflicts only):

- The four pieces each apply to the parent alone, and merge together without conflicts to the same final tree in the two orders tried.
- 20 of the 21 original commits apply to the parent alone. "Underline links" needs "Use buttons to expand library descriptions".
- The baseline E2E tests conflict without the history item and tool section commits, whose markup carries their hooks. "Find selected history items…" needs the baseline tests. The shared remote file columns and the shared hidden-text rule need the table commit.

| Option | PRs, in landing order | What it gives | What it costs |
| --- | --- | --- | --- |
| **A. One PR** | Everything | One review and one round of CI; the commits already read by area | 114 files; one disputed colour or underline holds up the rest |
| **B. By kind of defect** | W, L, V, N; any order works | Each has one question: is the warning gone, is the name right, does it look right, does it still behave | Four PRs. L is wide but shallow |
| **C. Quiet, then noticeable** | (1) L without the job details, plus W: 59 files, +608/−215. (2) N, V and the job details: 57 files, +1244/−582 | The first changes little that sighted mouse users notice, except drilldown spacing | The second still mixes looks and behaviour |
| **D. Shared package first** | (1) Buttons, 24px, multiselect patch, tables: 33 files, +324/−184. (2) The app: 83 files, +1528/−613 | Shared components get their own discussion | The second is nearly the whole branch |
| **E. By area of the client** | (1) Cards, history, activity bar, tool panel: 30 files, +1002/−396. (2) Forms: 30 files, +343/−39. (3) Tables, libraries, rendered links: 33 files, +302/−195. (4) Buttons, charts, details, diffs: 22 files, +205/−167 | Each goes to whoever knows the area; testing stays in one place | Themes such as contrast are spread over several PRs |
| **F. Risky parts alone** | (1) Everything but N. (2) Cards with selection. (3) History items. (4) Activity bar and tool sections | A regression in selection, dragging or focus can be reverted alone | The baseline tests must be divided too |
| **G. One PR per commit group** | About 10 PRs | Minutes each | Ten rounds of CI, and repeated rebases above |

**What a split means for the three branches on top**

| Branch | Needs from here | Under a split |
| --- | --- | --- |
| `vitest_story_foundation` (14 commits, 2 stories) | Nothing. It was polished directly on `stacked_checkbox_target_size`, and shares only `pnpm-lock.yaml` with this branch | Under any option it can move back onto the parent and stop waiting. Regenerate the `vue-multiselect` patch hash |
| `vitest_readability` | It changes 21 specs that this branch changes too, across N, L, V and W | Needs all the pieces, or its specs go back to the old markup for the missing ones |
| `vitest_story_play` (100 story files) | Everything. All its accessibility exceptions are gone, and any console warning fails a story | Red until the last piece lands, unless exceptions return |

Option A keeps the stack as it is. Under B to G the simplest arrangement is to keep this branch as the sum of the open pieces, leave the two larger lanes on it, and rebase as pieces merge. If foundation leaves the stack, `vitest_readability` needs both it and this branch as parents. The new commits also mean one more rebase of the lanes, which the squash already requires.

## Scopes considered

| Scope | Size of work | Needs John? | Verdict |
| --- | --- | --- | --- |
| [As implemented](#as-implemented) | | No | Sound; the base |
| [Remaining labels, tooltip and headers](#remaining-labels-tooltip-and-headers) | Small, 8 source files | No | **Do here** |
| [Clicks inside an upload batch](#clicks-inside-an-upload-batch) | Small, 1 source file | No | **Do here** |
| [Activity bar drop](#activity-bar-drop) | Small, 1 source file | Only for a backport | **Do here**, own commit |
| [Automated accessibility checks](#automated-accessibility-checks) | Small for axe's default rules; separate for target size | No | **Do the small part here** |
| [Bar chart legend](#bar-chart-legend) | Small, but a component not touched here | No | First follow-up |
| [Green, yellow and orange](#green-yellow-and-orange) | Buttons: 1 file. `text-success`: 17 files | **Yes** | Separate |
| [Shared 24px token](#shared-24px-token) | 18 files, two in #25547 | **Yes** | Separate, after #25547 |
| [Drag handle beside panels](#drag-handle-beside-panels) | 1 component, used by every panel | **Yes** | Separate |
| [One pattern for cards and history items](#one-pattern-for-cards-and-history-items) | 4 or more source files plus tests | **Yes** | Separate |
| ["Show full section"](#show-full-section) | Backend search index | Minor | Separate bug |
| [Narrower](#narrower) | | No | No; a split covers it |

### As implemented

The causes of the 124 failing accessibility checks and 7 console warnings that lie in the client, plus the refactoring that hardening added.

| Pros | Cons |
| --- | --- |
| <ul><li>Defined by evidence: each fix answers a failing story</li><li>Fixed in shared components where possible (`GButton`, `GTable`, `GCard`, `v-sanitize-html`)</li><li>Seven E2E tests now guard keyboard, selection and section behaviour that had none</li></ul> | <ul><li>The boundary is what the stories render, so near-identical neighbours were missed</li><li>Visible changes sit beside invisible ones</li></ul> |

### Remaining labels, tooltip and headers

Additions 1 to 3: the rest of the "found and left alone" list that is a missing name.

| Pros | Cons |
| --- | --- |
| <ul><li>Same defect and same remedy as commits already here</li><li>`FormNumber` only began to use its `id` in this branch, so the "Height" labels can finally be connected</li><li>A reviewer would otherwise ask why two of three broadcast groups were fixed</li></ul> | <ul><li>Four source files the branch doesn't touch yet</li><li>No story covers "Height" or the record editor</li></ul> |

<details>
<summary>What I checked, and what stays open</summary>

- **Height:** both fields already pass an `id`; `FormElementLabel` takes `label-for`. One attribute each.
- **Action Links:** `label-for="broadcast-action-link"` matches no element. Without it, `BFormGroup` renders a fieldset with a legend, as the branch's own test shows for the dates.
- **`FormValueList`:** the field's label points at a `div`. `FormElement` can pass `aria-labelledby` as it does for `FormSelection`, and the list needs `role="group"`. Naming each row as well means passing a label through `FormNumber` and `FormText`; leave that out.
- **Record editor:** the wrapper of "move up" and the wrapper of "move down" both say "move down". `FormColumnDefinitions` has the same buttons without wrappers.
- **Empty header:** the `head(select)` slot renders nothing at the root, so a label on the shared column alone would not show. The fix belongs in the slot of both tables; `index.md` names only one of them.

</details>

### Clicks inside an upload batch

Stop clicks at the list of files inside an expanded `BatchUploadGroup`, and give that list the normal cursor.

| Pros | Cons |
| --- | --- |
| <ul><li>One wrapper element. The batch's cancel and dismiss buttons already stop their clicks for this reason</li><li>Completes this branch's own change: file rows without parts should no longer look clickable, but they inherit the batch's pointer and still collapse it</li></ul> | <ul><li>Needs a spec for a component that has none</li></ul> |

The code shows a wider bug than the review noted. Any click in the expanded list reaches the batch's card, so using "Copy link" on a file in the batch should collapse it too. It is the same on the base, and not reproduced in a browser. I don't think this needs John: nobody would want it.

### Activity bar drop

Mark each list item with its activity's id, look that up in `onDragOver`, and write the result through the `activities` computed.

| Pros | Cons |
| --- | --- |
| <ul><li>Restores a feature from 2023 that broke by accident in March 2025 (`40360da055a`) and has been broken since 25.0</li><li>The branch rewrote this list's markup, and a marker made for the purpose can't break the same way</li><li>`ActivitySettings` can already remove such shortcuts</li></ul> | <ul><li>Neither an accessibility fix nor a warning</li><li>Users get back something most have never seen</li><li>Needs a try with a real mouse; a unit test can't show the bar moving under the pointer</li></ul> |

<details>
<summary>The data loss, checked</summary>

The review is right that fixing only the lookup is harmful. `onDragOver` filters the *available* activities and assigns the result to the full stored list. The computed's setter puts the unavailable ones back, and an existing test covers it.

The loss would be limited: unavailable activities are always built in, and the store adds missing built-in ones again when it next syncs. The user would lose their position and whether they were hidden.

The unit test should drop onto an item while an activity is unavailable, and check both the new shortcut and the kept activity. The workflow editor uses the same bar, so try a drop there too.

</details>

As its own commit it can move to a separate PR or a release branch. The handler is the same on `release_26.2`.

### Automated accessibility checks

This branch can have some now. The rest arrives with the Storybook branches.

| Option | Pros | Cons |
| --- | --- | --- |
| **Scoped axe checks in two E2E tests** (recommended) | <ul><li>`test_history_panel.py` already runs axe at "moderate", but only on an empty panel. The same call after the three datasets load would cover the nested buttons fixed here, and colours</li><li>A few lines in two files</li></ul> | <ul><li>Not run yet. Unrelated violations may need a listed exception</li><li>Can't check target size</li></ul> |
| **Target size in E2E** | <ul><li>Tests real pages</li></ul> | <ul><li>The rule is off by default, and `axe_eval` takes no options: 5 files under `lib/galaxy/selenium`</li><li>The Storybook setup already turns it on</li></ul> |
| **Shrink the known violations list** in `axe_results.py` | <ul><li>Applies to every page the baseline check visits</li></ul> | <ul><li>Needs full E2E runs to see what can go; tracked as #16185</li></ul> |

"None for contrast" is slightly too strong. `tokens.test.ts` already requires 4.5:1 for `--color-danger-foreground` on `--color-danger`, which is the red button's new pair (4.74:1). It doesn't check that `GButton` uses that pair. Until `vitest_story_play` lands, the 24px sizes have no automated check, and the PR should say so.

### Bar chart legend

Turn the legend entries in `BarChart.vue` into buttons with a pressed state when selection is enabled.

| Pros | Cons |
| --- | --- |
| <ul><li>A real keyboard gap that axe can't find: they are plain `div`s with a click handler</li><li>One component and its spec</li></ul> | <ul><li>Separate from the chart code this branch touches (`VegaWrapper`)</li><li>`vitest_story_play` drives the legend in a play, which may need to follow</li></ul> |

The closest call. If John wants one more fix here, take this one.

### Green, yellow and orange

| Pros | Cons |
| --- | --- |
| <ul><li>Confirmed: 3.1, 2.0 and 2.5:1 at rest</li><li>`fill-text-color()` from this branch is the natural place. The -900 shade as text gives 4.8, 7.6 and 6.5:1 without changing the fill</li></ul> | <ul><li>Dark text on green is a brand decision, and hover needs its own answer</li><li>`text-success` is a different mechanism, in 17 components</li><li>Outline and transparent buttons in these colours fail as well</li></ul> |

Transparent red on `gray-100` is 4.49:1, as noted. Decide it at the same time.

### Shared 24px token

| Pros | Cons |
| --- | --- |
| <ul><li>One name for the rule instead of a number and a comment</li></ul> | <ul><li>This branch added the literal in 5 files. The others are older, and two are in #25547</li><li>`--spacing-6` is already 24px at the default font size, so the question is whether a target size should be a token of its own, and in px or rem</li></ul> |

### Drag handle beside panels

`DraggableSeparator` is 6px wide. This branch gave two of its neighbours a gap instead.

| Pros | Cons |
| --- | --- |
| <ul><li>Would replace the gap now repeated in `TextEditor` and `CustomToolEditorWorkspace`</li></ul> | <ul><li>A wider hit area covers the content or scrollbar beside it; a gap moves the layout of every panel</li><li>Also affects the workflow node inspector</li></ul> |

### One pattern for cards and history items

`GCard` has a button that stands for the card and takes focus. `ContentItem` keeps focus on a group, with a hidden button for screen readers.

| Pros | Cons |
| --- | --- |
| <ul><li>One keyboard model, and `selectedItems.ts` would no longer need to know about the card's button</li></ul> | <ul><li>Decides what is announced when moving through a long history, so it needs a screen reader user's view</li><li>Touches `GCard`, `ContentItem`, `selectedItems.ts` and `HistoryPanel`, including dragging and converted items</li><li>Both work now and have E2E tests</li></ul> |

### "Show full section"

| Pros | Cons |
| --- | --- |
| <ul><li>The button gives a wrong result today, and the branch moved that button</li></ul> | <ul><li>The cause is in the backend: the search index stores one section per tool, from `get_section_for_tool`, which has none for a tool also listed outside a section</li><li>Fix it by indexing every section, or by filtering in the client. Either is unrelated to accessibility</li></ul> |

Worth an issue of its own. It is probably rare outside test configurations.

### Narrower

Leave out the warning fixes, the visible changes, or the refactoring from hardening (diff components, remote file columns, hidden-text rule).

| Pros | Cons |
| --- | --- |
| <ul><li>A smaller first review</li></ul> | <ul><li>`vitest_story_play` needs the warning fixes and the visible changes</li><li>The refactoring removed copies this branch had touched or added, and fixed a line missing from page diffs</li><li>Every piece separates cleanly, so a split does this better</li></ul> |

## Questions for John

None blocks the additions above.

1. **Split:** which option, and may `vitest_story_foundation` go back onto #25547?
2. **Activity bar drop:** fix it here only, or also on a release branch? Say so if you would rather leave the feature off.
3. **Green, yellow and orange:** dark text on the same fill, or darker fills?
4. **Design follow-ups:** do you want any of these: a 24px token, a wider drag handle, one pattern for cards and history items?
