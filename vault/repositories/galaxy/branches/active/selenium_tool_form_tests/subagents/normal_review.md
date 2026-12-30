# Normal review

Nothing blocking. I acted on nine of the eleven findings and left two small ones.

Acted on:

- **A list for a field without a Multiple datasets mode** kept only the last item. `tool_form_fill` now raises `ValueError`, with a unit test on the `data_hid.html` fixture.
- **Commit message and docstring** said `multi_data_param`'s `f1` has no Multiple datasets mode. It has one; both are reworded.
- **Data mode selectors matched a title** that a tooltip blanks. The mode buttons gain inert `data-source` and `data-multiple` attributes, and the four `parameter_data_input_*` targets match those, keeping the title as a fallback for servers without them.
- **`favorited_tool_button` matched a styling class.** The panel's star gains an inert `data-favorite` and the target matches it.
- **The `search.clear()` guard** moved into `PlaywrightElement.clear()`, which now leaves an empty input alone, with unit tests on both backends.
- **`tool_form_select_version`** asserts the version was found.
- **Populator helpers** became `add_favorite(object_type, object_id)` and `favorites()`, read the user from `users/current`, and replace the hand-rolled calls in `test_tool_panel_search.py`.
- **`assert_disabled`** asserts with messages.
- **Typing**: one `DataSelection` alias in place of the repeated union.

Not acted on:

- **Asserting a non-favorite is hidden in the favorite test.** `tool_open` leaves `id:cat1` in the search, so another tool is hidden before the toggle too and the assert would prove nothing. The unfavorite test covers the filter: its second favorite shows only once the panel is filtered to favorites.
- **A test passing option labels in a list.** The label path is the existing `tool_set_value` call; the docstring still says labels work.

<details>
<summary>Full review</summary>

Run via Fable 5.2 (claude-fable-5-2); effort not known to the reviewer.

# Normal review: selenium_tool_form_tests

Reviewed `git diff origin/dev...HEAD` (11 commits, HEAD 611ecdd2cee) by reading code only. No browser
tests, Galaxy servers or client builds were run, so every behavioural claim below comes from reading
the client and helper sources and is marked where it is an inference.

Overall: the branch is small, well ordered (baseline, infrastructure, helpers, one test per commit)
and stays within the rules (one inert `data-description`, no product behaviour change). `git merge-tree`
against `jmchilton/selenium_workflow_tests`, `jmchilton/selenium_upload_history_tests` and
`jmchilton/selenium_paired_list_swapped_26_2` exits 0 for all three, and none of them adds favorites,
`tool_form_select_version`, `assert_disabled` or `tool_form_filler.py` changes, so nothing is redone.
The findings are mostly about the list fill silently accepting fields that cannot hold a list, one
wrong commit message, and selector robustness.

## Findings, by priority

### 1. A list for a field with no multiple mode silently keeps only the last item (medium)

`lib/galaxy/selenium/tool_form_filler.py:83-87` and `_enter_data_mode` at `:138-148`.

For a list value, `_enter_data_mode` returns quietly when the "Multiple datasets" button is absent,
and the loop then calls `_select_data` once per item. On a single select each pick replaces the
previous one, and the check at the end of `_select_data_by_hid` only asserts the hid just picked is
shown, so `data={"x": [1, 2]}` on a field that cannot hold two datasets passes with only hid 2
selected.

Which fields have no "Multiple datasets" button: `FormDataContextButtons.vue:107-109` renders mode
buttons only when the variant list has more than one entry, so a `data_collection` parameter and the
`workflow_*` flavours have none (`variants.ts:68-100`).

The same silent skip happens when the button exists but its `title` is blank because the pointer is
over it (`v-g-tooltip` removes the title on hover, as the comment at `:147` notes): `is_absent` is
then true and the fill carries on in single mode.

Suggested fix: after the list path's mode switch, require `self._is_multiple(key)` and raise a
`ValueError` (not `AssertionError`, which the values loop treats as "not shown yet") naming the
parameter; and after the loop assert that every requested hid is among `parameter_data_selected`,
not only the last. This follows the review focus on rejecting never-working input instead of keeping
it alive.

Related, lower: a list containing a collection hid presses "Multiple datasets", where collections are
not listed, and fails on an option timeout. A `ValueError` up front ("lists select datasets, not
collections") would read better, or the docstring should say so.

### 2. Commit 611ecdd2cee's message is wrong about `multi_data_param` (medium, message only)

The message says `f1` "has no Multiple datasets mode". It does: `multiple="true"` data parameters use
`VARIANTS.data_multiple` (`variants.ts:52-66`), whose two entries are "Multiple datasets" (batch
disabled) and "Dataset collection", and both buttons render. So the test goes through the same
`_enter_data_mode` click as the `cat1` test, on a button that is already pressed; the "when it has
one" early return is not exercised by any test on the branch. What differs is that the mode is not a
batch mode, so one job gets both datasets.

Suggested fix: reword to something like "A list for multi_data_param's f1, whose Multiple datasets
mode is not a batch mode, selects both datasets for one job." Also reword the `tool_form_fill`
docstring (`navigates_galaxy.py:2844-2845`) and the bf4e4063ebb message if finding 1 is taken, since
"when it has one" would no longer describe a silent fallback.

### 3. Mode buttons are matched on a localized, tooltip-blanked `title` (medium, selector quality)

`client/src/utils/navigation/navigation.yml:1096` `parameter_data_input_multiple`, following the
existing `parameter_data_input_single` / `_collection` entries.

The title comes from `localize(v.tooltip)` (`FormDataContextButtons.vue:115`) and is removed while
the tooltip shows. The filler already works around this once (`tool_form_filler.py:147`), and
finding 1's silent skip is a second consequence. The new entry is consistent with its siblings, so
this is not a regression, but the branch is allowed inert attributes and this is the place one pays
off.

Suggested fix: add inert attributes to the mode `GButton` in `FormDataContextButtons.vue`, for
example `:data-src="v.src"` and `:data-multiple="String(v.multiple)"` (or a single
`data-description="form data mode"` plus those), and point `parameter_data_input_single`,
`_multiple`, `_collection` and `_collection_pressed` at them. No stock tour under
`config/plugins/tours` references these titles (grep for "Multiple datasets", "Single dataset" and
"Dataset collection" finds nothing there), so no tour needs updating. If that is judged too wide for
this branch, leave as is and record it; `tool_form_job_count` and
`issue_20657_input_processing_mode` (both unmerged) also touch these selectors, so check merge-tree
against them before widening.

### 4. `.tool-favorite-button-hover` used as "is a favorite" state (low to medium, selector quality)

`navigation.yml:605` `favorited_tool_button`.

The class is a styling hook whose name describes hover behaviour (`Panels/Common/Tool.vue:83,109-127`);
it happens to be set only when `isFavorite`. A rename or restyle breaks the test for no behavioural
reason, and the name tells a reader nothing about favorites.

Suggested fix: add an inert `:data-favorite="String(isFavorite)"` beside the existing `:data-tool-id`
on that `ToolFavoriteButton` and match
`.tool-favorite-button[data-tool-id="${tool_id}"][data-favorite="true"]`.

`favorite_button: '.tool-card-buttons #favorite-tool'` (`navigation.yml:1081`) is acceptable: the id
is shared by every panel star, and the scope class is the form's button group. A
`data-description="tool favorite button"` on the `ToolFavoriteButton` in `ToolCard.vue:183` would be
a little clearer and would survive a class rename, but this is optional.

`show_favorites: '#toolbox-panel [data-description="show favorites"]'` is good; the scope is needed
because `WorkflowPanel.vue:166` uses the same component.

### 5. `test_favorite_tool_from_tool_form` does not really prove the panel is filtered (low)

`lib/galaxy_test/selenium/test_tool_form.py:803-812`.

`tool_open("cat1")` leaves `id:cat1` in the panel search, so the `cat1` link is already visible
before `tool_panel_show_favorites()`; `tool_link(...).wait_for_visible()` would pass even if the
favorites toggle did nothing. `favorited_tool_button` and the API assertion do cover the favoriting
itself (the class is set from the store, which is updated only after the PUT returns,
`userStore.ts:353-359`), so the test still fails without what its name covers. The unfavorite test
is properly discriminating.

Suggested fix: seed a second, non-favorite tool into view or, simpler, also assert a non-favorite
link is absent after the toggle (for example `tool_link(tool_id="multi_data_param")
.wait_for_absent_or_hidden()`), mirroring the unfavorite test.

### 6. Flakiness review (no blocking issue found; notes)

- Favorite PUT versus API assertion: both tests wait on a DOM state derived from the store after the
  PUT response before calling `favorite_tool_ids()`, so the API read is ordered after the write. Fine.
- Unfavorite test: favorites are added by API before `home()`, which reloads the user. Fine.
- Default dataset after `tool_open`: the list path waits for the select, presses the mode, clears
  tags, then picks. In "Multiple datasets" mode the form does not auto-select a default
  (`FormData.vue:195,204` guard on `!currentVariant.multiple`), so a late default landing after the
  clear looks unlikely; whether the single-mode default is carried into the multiple mode on switch
  is handled by `_clear_multiselect_tags`. Residual risk: the clear loop ends as soon as it sees no
  tags, so a value carried over asynchronously after the switch would survive. Inference only; if
  the Selenium run shows three outputs in the `cat1` test this is where to look.
- Ordering: both tests select in ascending hid order, so they pass whether the form submits in
  selection order or sorted order. Acceptable, but then the `"first\nsecond\n"` and hid 3/4 content
  assertions do not pin selection order. Do not reverse the order here unless the product is known
  to honour selection order.
- `test_tool_form_fill_multiple_datasets_runs_one_job_each` asserts on hint text
  (`startswith("This is a batch mode input field")`), like the neighbouring map-over test. The
  unmerged `issue_20657_input_processing_mode` rewrites these hints; expect a conflict of meaning
  there, not a flake.

### 7. `search.clear()` guard belongs in the Playwright element wrapper (low)

`tool_form_filler.py:112-114`.

The comment is accurate: `PlaywrightElement.clear()` is `fill("")`, which on an empty input selects
and presses Delete, and vue-multiselect removes the last tag on Delete in an empty search box.
Selenium's `clear()` never sends a key. The guard fixes this one call site; the divergence remains
for every other `clear()` on a multiselect search input.

Suggested fix: make `lib/galaxy/selenium/playwright_element.py:119-125` skip the fill when
`input_value()` is already empty, with the same comment, and drop the guard in the filler. That
leaves a reusable fix rather than a local workaround. Scalar behaviour versus dev is otherwise
unchanged: the order (collection mode, clear tags if multiple, select) is the same for hids, and
label values still skip the collection-mode switch as on dev.

### 8. `tool_form_select_version` ignores a missing menu item (low)

`navigates_galaxy.py:2876-2879`.

`select_dropdown_item` returns `None` when nothing matches, and the helper carries on, so a wrong
version string shows up later as an unrelated failure. `workflow_editor_set_tool_version`
(`:1683-1684`) asserts on the same call. Note also that the match is a substring test, so "0.1"
would match "Switch to 0.1+galaxy6".

Suggested fix: `assert self.select_dropdown_item(...), f"No 'Switch to {version}' in the tool
versions menu"`. Reuse on dev: `test_tool_form.py:401` opens the same menu to read the "Selected"
entry, which is a different need; `workflow_editor_set_tool_version` uses the editor's own component
and `selenium_workflow_tests` rewrites that area, so leave it.

### 9. Populator helpers: reuse and shape (low)

`lib/galaxy_test/base/populators.py:1827-1837`.

- `lib/galaxy_test/selenium/test_tool_panel_search.py:20-26` and `:106-111` hand-roll exactly what
  these helpers do (PUT `favorites/tools`, read `preferences.favorites`, parse the JSON string). A
  `favorites()` helper returning the whole dict, with `favorite_tool_ids()` built on it, would let
  that test drop `_favorite_order_from_api` and its inline PUT. It also needs a tag favorite, so
  either generalize to `add_favorite(object_type, object_id)` or leave the tag PUT inline. Worth
  doing in the helper commit: it gives the new helpers a second consumer on dev.
- `add_favorite_tool` uses `self.user_id()`, which does `GET users` and asserts exactly one user,
  so it fails for an admin session. Getting the id from `users/current` (as `favorite_tool_ids`
  already calls it) avoids that.

### 10. `assert_disabled` (low)

`lib/galaxy/selenium/has_driver.py:240-245`.

The change is right and reuses `ARIA_DISABLED_SCRIPT`, matching Playwright's enabled semantics. Two
small points: the asserts carry no message (the Playwright twin has one for the empty case), so a
failure reads as a bare `AssertionError`; and the comment could be a line shorter. The unit tests
are not trivial: the aria-disabled one fails without the change, and the baseline one pins the
negative case. The added fixture button is not counted by any other unit test.

### 11. Typing (nit)

`data: dict[str, int | str | list[int | str]]` is repeated in `navigates_galaxy.py:2837-2839` and
`tool_form_filler.py:48-50`. A module-level alias in `tool_form_filler.py` (for example
`DataSelection = int | str | list[int | str]`) with `Mapping[str, DataSelection]` would say it once
and accept `dict[str, int]` variables, which the invariant `dict` rejects under mypy.
`_enter_data_mode`'s quoted `"Callable[..., SmartTarget]"` annotation is fine.

### 12. Commit structure and messages

- Order is right: "Baseline tests" first, then `assert_disabled`, helpers, populators, one test per
  commit.
- 611ecdd2cee message: see finding 2.
- 728c4a5d90f sits before the helpers although only the anonymous test (85119f9b02f) needs it; that
  is fine and keeps it splittable.
- 1b1314d6f31 carries the one product-file change (`data-description`), as the rules require for a
  selector and its helper together.
- f1bf1c803d1 replaces an inline version switch with the helper and has a consumer; good.
- The docstring claims a list of option labels works; no test passes labels in a list. Either add
  one label to an existing list test or trust it; the code path (`tool_set_value(..., multiple=True)`)
  is the pre-existing one.

## Not issues

- Imports are at module top level; the new `SmartTarget` import is under `TYPE_CHECKING` as its
  neighbour is.
- No obvious comments beyond the ones explaining non-obvious behaviour.
- Tests use `@selenium_test`, components and populators, no sleeps, and nothing backend specific;
  nothing is `playwright_only`.
- The anonymous test waits for the form's options button before asserting the star is absent, so the
  absence check is not racing the render, and it fails if `v-if="hasUser"` is dropped.

## Scope expansion ideas (adjacent, untested as far as a grep of lib/galaxy_test/selenium shows)

1. Rerun of a batch or multi-dataset job restores the selection and mode in the form.
2. A `multiple="true"` parameter with `min="1"` cleared to nothing (`multi_data_param` `f1`) blocks
   execution with a validation message.
3. A collection reduced into a `multiple="true"` data parameter (collection mode on `f1`) runs one
   job; pairs with the map-over test already present.
4. Two batch inputs: linked versus unlinked (cross product) job counts. Check `tool_form_job_count`
   first; it adds batch job counts and should not be redone.
5. Favorite star state survives a reload and shows in the form (needs the `data-favorite` attribute
   from finding 4); unfavoriting from the panel's star updates the form's star.
6. The anonymous favorites toggle's title ("Log in to Favorite Tools") and the tool form options
   menu entries (copy link, citations), which have little coverage.
7. The "newer version available" notice on a non-latest version and its click-through to the latest,
   next to the new `tool_form_select_version`.
8. An optional data parameter left or set empty and submitted.

## Security

Nothing found that needs a private report.

</details>
