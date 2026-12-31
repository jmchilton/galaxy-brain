# Review of the extraction

Acted on four of the six findings: the hide and show test now waits for the logged-in masthead and for Libraries to go away after a reload; the masthead test polls the URL after the logo click; the edit to the unused `workflow_editor_click_options` was reverted.

Not acted on:

- **Apply Rules test repeats five set-up lines** of the nest test. The reviewer asked for no change: `selenium_tool_form_tests` rewrites that file, so a shared helper would conflict.
- **`preferences.activity_expand` has no caller.** Left for the expansion, which cleans up dead masthead and preferences selectors.
- **A short window remains** between the user's bar loading and its 10 ms sync, in which a click on More could be undone. Waiting for the logged-in masthead narrows it; a later helper can close it.

## Details

Run via claude-fable-5-2 (effort not known).

# Implementation review: selenium_activity_bar_tests

Reviewed `git diff origin/dev...HEAD` (six commits, e4c9a9866a5 at the tip, on current `origin/dev` 83f14d24a3d) by reading code only. No tests, servers or browsers were run. Timing claims below come from reading the client code, not from observation.

Verdict: sound extraction, no blocking problems. Two timing weaknesses in the new tests are worth fixing before hand-off (findings 1 and 2); the rest is minor.

## Findings

### 1. Medium: the post-reload check in `test_hide_and_show_activity` is an immediate assert behind a guard that does not cover it

`lib/galaxy_test/selenium/test_activity_bar.py:22-24`

```python
self.home()
self.components.tools.activity.wait_for_visible()
libraries.assert_absent_or_hidden()
```

What the client does after a reload:

- `activityStore.ts:26` starts `activities` as `[]`. The per-user localStorage value is only attached once `hashedUserId` is set (`userLocalStorageFromHashedId.ts:19-27`).
- `hashedUserId` needs the `/api/users/current` answer (`App.vue:155-158`, `userStore.ts:317-327`) and then an async `crypto.subtle.digest` (`hashedUserId.ts:52-61`).
- Meanwhile the store's `watchImmediate` (`activityStore.ts:208-213`) runs the 10 ms debounced `sync()`, which fills `activities` with the defaults. Libraries is `visible: true` there (`activitySetup.ts:191-198`).
- `isInBar` (`ActivityBar.vue:182-184`) is `activity.visible && (activity.anonymous || !isAnonymous)`, and `isAnonymousUser(null)` is false (`api/index.ts:301-303`), so with no user loaded yet Libraries is rendered.

So from about 10 ms after mount until the user answer and hash arrive, both `#activity-tools` and `#activity-libraries` are visible from defaults. The `tools.activity` wait is satisfied in that window, and `assert_absent_or_hidden` (`has_driver.py:235-238`, `has_playwright_driver.py:386-390`) does not wait. If the driver gets there before the user loads, the test fails although the product is right. It passes locally presumably because page load plus two driver round trips outlast the user request; that margin is not guaranteed on CI.

This is a false-failure risk, not a vacuous pass: the final `settings.show(id="libraries")` click only succeeds if the hidden state was read back from storage, so the test still fails if persistence breaks.

Suggested change: wait for a signal that the user is loaded, then wait rather than assert.

```python
self.home()
self.wait_for_logged_in()
libraries.wait_for_absent_or_hidden()
```

`wait_for_logged_in` (`navigates_galaxy.py:1231`) waits on `.loggedin-only`, which only renders with a loaded registered user (`Masthead.vue:213-216`). After it, the defaults have long been applied, so the wait cannot pass on the empty first 10 ms, and it tolerates the short gap until the hash resolves.

### 2. Low-medium: the More click can be undone by the per-user sync; the existing guard does not prove what its comment says

`test_activity_bar.py:15-18` and `:26-27`; same pattern in `test_upload_activity_collection.py:40-47` (pre-existing, only renamed here).

When the per-user state attaches, `toggledSideBar` is overwritten with the stored value, and the following `sync()` resets a `"settings"` side bar to the first panel activity (`activityStore.ts:114-129`; this is also why the More panel is closed again after the reload even though `"settings"` was stored). A More click that lands before that point is undone, and the wait for the star then times out.

The guards used (`libraries.wait_for_visible()` in phase one, `tools.activity.wait_for_visible()` in phase two) are satisfied by the default-activities sync before the user loads, so they do not confirm the per-user sync. `self.wait_for_logged_in()` before each More click is a closer signal. A window of roughly the hash plus the 10 ms debounce remains after it; the product exposes nothing deterministic to wait on. With finding 1's change in place, phase two already gets this for free; phase one would need the same call after the first `self.home()`.

The comment in `test_upload_activity_collection.py:40-44` overstates the guard in the same way. It is pre-existing and I would leave it alone on this branch, maybe note it in the debrief.

### 3. Low-medium: the home-logo URL assertion does not wait for the navigation

`lib/galaxy_test/selenium/test_login.py:22-24`

The logo is a plain anchor (`Masthead.vue:141-147`), so the click is a full page load. `self.wait_for_masthead()` is satisfied by the masthead of the `/about` page still on screen, so it adds nothing, and `current_url` is read once straight after. Selenium's click normally blocks for the navigation; the Playwright wrapper's `current_url` evaluates `location.href` in the page (`has_playwright_driver.py:292-298`), which can still be the old document if the navigation has not committed.

Suggested change, following `test_command_palette.py:39`: poll the URL, then wait for the masthead of the new page.

```python
masthead.home.wait_for_and_click()
home_url = self.build_url("").rstrip("/")
self._wait_on(lambda: self.current_url.rstrip("/") == home_url, "the logo to lead home")
self.wait_for_masthead()
```

The test is meaningful otherwise: Login and Register only render once an anonymous user has loaded (`Masthead.vue:199-211`), so the `masthead.user.assert_absent()` that follows is not racing the page; and the URL check fails if the logo stops navigating. Register depends on `allow_user_creation`, which holds for the stock test config.

### 4. Low: `workflow_editor_click_options` change is untestable; revert it here

`lib/galaxy/selenium/navigates_galaxy.py:1746-1747`

The hunk is not in source commit 2a601f1b71e. `workflow_editor_click_options` is only called by `workflow_editor_click_option` (`:1730`), which has no callers on `HEAD`, on galaxy_ui_driver (3b733c46181) or on the two sibling branches. Nothing can show the change works.

Recommendation: revert the hunk on this branch, so the branch only contains changes a test exercises and touches `navigates_galaxy.py` only for the `muli` rename. Record the dead chain (`workflow_editor_click_option`, `workflow_editor_click_options`, `workflow_editor_options_menu_element`) in the debrief as a cleanup candidate. Removing it would be the better end state, but the class docstring at `navigates_galaxy.py:327` uses `workflow_editor_click_option` as its naming example, and that cleanup is not part of this extraction. Leaving the hunk in is harmless; this is a preference, not a defect.

### 5. Low: placement of the new Apply Rules test

`lib/galaxy_test/selenium/test_tool_form.py:922-946`

The test is correct and not vacuous. `nested_collection_identifiers` (`populators.py:4168-4189`) names the outer list `test_level_2` and the inner `test_level_1`, so column A + B gives `test_level_2test_level_1`, and the default column selections of the mapping editors (A) differ from the requested C and D, so a selector that sets nothing changes the result. It ends on API state, which is the same on both backends.

It repeats the five set-up lines of `test_run_apply_rules_nest_from_menus` (`:876-886`). A shared helper would be tidier, but the sibling selenium_tool_form_tests rewrites much of this file, so keeping the test self-contained is the right call for independence. No change requested.

### 6. Nit: selectors and naming

- `client/src/utils/navigation/navigation.yml:98-105`: the new `activity_bar` component with a nested `settings` sub-component matches the file's conventions, and `data-description="hide activity"` / `"show activity"` match the existing `"delete activity"` in the same template (`ActivitySettings.vue:108`). `data-activity-id` is a new attribute name with no other use in the client.
- Dropping the source's `activity_bar.item: '#activity-${id}'` in favour of the existing `libraries.activity` and `tools.activity` is right: twelve components already carry an `activity` selector.
- `preferences.activity_expand` (`navigation.yml:109`) is another Activity Bar selector left under `preferences`. It has no caller (the used one is `invocations.activity_expand`). Out of scope; mention in the debrief if you like.
- The product change is three inert attributes. No behaviour change.

## Checked and fine

- Rename `muli` to `multi`: no leftover references (`git grep`), all four call sites updated.
- Rename `preferences.activity` to `activity_bar.more`: no leftover references in `lib`, `client/src`, `doc`, `test`. The selector value `#activity-settings` is unchanged, and no tour under `config/plugins/tours` uses it or the new selectors.
- Hide persistence timing: the localStorage write happens in a pre-flush watcher (`persistentRef.ts:48-54`), so it is done by the time the DOM shows Libraries gone; `self.home()` right after `wait_for_absent_or_hidden` is safe.
- Storage is keyed by a salted hash of the user id, and `ensure_registered` registers a fresh user per test, so runs and retries do not see each other's state.
- Source coverage: everything in the four source commits is here. Changes from the source are improvements (title/tooltip XPath replaced by id and data-description selectors; a screenshot added to the Apply Rules test; the masthead and Apply Rules tests split into two commits). Dropping the GTN FAQ docstrings loses nothing a reader of the test needs.
- Commit order: renames, then selectors, then one test per commit.
- Imports are at module top level; no needless comments.

## Sibling merges

- `jmchilton/selenium_interactive_tool_tests` (fetched during this review): `git merge-tree` is clean.
- `jmchilton/selenium_tool_form_tests` at b537b47fa37 (fetched during this review): conflict in `navigation.yml`, in the `tool_form.parameter_data_input_*` lines. That conflict is between the sibling and `origin/dev` itself (`git merge-tree origin/dev jmchilton/selenium_tool_form_tests` gives the same one; its merge base is an older dev). This branch's hunks, including `test_tool_form.py` and `navigates_galaxy.py`, merge automatically. Check again once the sibling's rebase is pushed.
