# Review of the first expansion

Acted on nearly everything: the More panel's id listing retries while Vue re-renders; the tests wait for the bar itself before using it; the anonymous test checks the More button by its own selector and shows that every id it asserts absent exists once logged in; the masthead tests lost a wait and a slice that proved nothing, and the Help test now checks the About page; two commit messages were corrected; two existing tests use the new helpers.

Not acted on:

- **Click interception on adjacent stars** in the reset test. The reviewer asked to watch the Selenium pass; it passed, so nothing changed.
- **Scoping every `settings` selector to the panel class.** Row selectors already carry the row class and id; a comment in `navigation.yml` now says what `settings` is.
- **Splitting `test_anonymous_bar`.** The reviewer advised against it: the registered half is the control for the anonymous half.

The reviewer's suspected product bug (a second Reset restores nothing) was confirmed with a throwaway test and recorded as an [incubating issue](../../../../issues_incubator/incubating/activity_bar_second_reset_no_effect/index.md).

## Details

Run via claude-fable-5-2 at unspecified effort.

# Expansion review: selenium_activity_bar_tests (18 commits on origin/dev)

Code review only. Nothing was run in a browser; ruff and black pass on the changed Python files. Line numbers are for the branch head (`8c9d1037f3f` + `e8dd6e73faf`).

**Verdict: good to harden after small fixes.** No blocking problem. Two robustness fixes are worth making before the Selenium pass is read as final (findings 1 and 2); the rest are optional polish.

## Checks that came out clean

- **Removed and renamed selectors have no remaining users.** `git grep` for `masthead.username`, `masthead.workflow`, `preferences.activity`, `preferences.activity_expand` and `muli_operation` over the whole tree finds nothing. The only `activity_expand` left is `invocations.activity_expand` (navigation.yml:1659, used at navigates_galaxy.py:2016), which is a different selector.
- **Tours.** The stock tours use `masthead.home`, `masthead.help`, `masthead.window_manager`, `masthead.login`, `upload_activity.*` and `tools.activity`. None is changed by this branch, so no tour needs updating.
- **Commit coherence.** `activity_bar.more` arrives in commit 2 with its three users. The rest of the selectors and `activity_bar_open_more` arrive in commit 3, `wait_for_path` in commit 4, and its first user in commit 7. `_home_with_own_bar` arrives with the first test and `_wait_for_listed_ids` with the search test. No test uses something that arrives later.
- **Product change is inert.** The change is one `data-activity-id`, three `data-description` attributes and one class. `ActivitySettings.test.js` matches on classes, so the additions do not affect it.
- **Sibling independence.** I re-fetched both siblings. `git merge-tree --write-tree HEAD jmchilton/selenium_tool_form_tests` (0fca66147da) and `... jmchilton/selenium_interactive_tool_tests` (1f665297e92) both exit 0, and both are on current origin/dev. Neither sibling adds `wait_for_path`, an `activity_bar` section or a list:list:paired flatten test.
- **Anchors in the anonymous and masthead tests are sound.** `.loggedout-only` is rendered under `v-if="isAnonymous"` (Masthead.vue:202-215), and `isAnonymousUser(null)` is false. So `logged_out_only.wait_for_visible()` and `login_masthead_button.wait_for_text()` do prove the anonymous user has loaded.

## Findings

### 1. Medium: `activity_bar_more_listed_ids` can raise a stale-element error while the list re-renders

`lib/galaxy/selenium/navigates_galaxy.py:1918-1920`, used in the polling lambda at `lib/galaxy_test/selenium/test_activity_bar.py:193-194`.

The helper calls `items.all()` and then `get_attribute` on each element. `_wait_for_listed_ids` polls it right after typing or clearing the search, which is when Vue removes and re-adds the `<li>` elements. `_wait_on` (navigates_galaxy.py:758-769) does not swallow exceptions. An element detached between the two calls therefore raises `StaleElementReferenceException` on Selenium, or the Playwright equivalent, and fails `test_search_more_panel` instead of polling again.

The window is a few milliseconds, so it will show as a rare flake. The fix is to decorate the helper with `@retry_during_transitions`, as `get_grid_entry_names` (navigates_galaxy.py:910) and `libraries_index_table_elements` do.

### 2. Medium: negative checks after a reload are not anchored on the bar having rendered

`_home_with_own_bar` (test_activity_bar.py:188-191) waits for the masthead and `.loggedin-only`. Neither proves the Activity Bar is in the DOM, and neither proves the per-user storage has been applied. The hash is an async `crypto.subtle.digest` that resolves after `currentUser` is set, and the sync follows 10 ms later.

Most tests are protected because a later positive check proves the state. For example, the `show` star for libraries can only exist if the hidden state was loaded. One place has no such protection:

- `test_toggle_and_close_side_panel`, lines 155-157. After the reload the test runs `panel.wait_for_absent_or_hidden()` and then an immediate `close_panel.assert_absent()`. Before the user's storage loads, `toggledSideBar` is the default `"tools"`, so the panel is open and the badge has `.sidebar-opened`. Two outcomes are possible:
  - Both checks run before the bar renders. They pass without testing that "closed" was saved.
  - The wait passes before the bar renders and the assert runs during the default-state window. The test fails spuriously.

Suggested fix: make `_home_with_own_bar` also wait for a bar element, for example `activity_bar.more.wait_for_visible()` or `item(id="tools")`. Every later negative check then has a rendered bar under it. In this test, also replace the immediate `close_panel.assert_absent()` with `wait_for_absent_or_hidden`, or put a positive anchor first.

Even with that fix, the "closed is persisted" assertion can only be proven by waiting. `wait_for_absent_or_hidden` on the panel does that correctly once the bar is known to be rendered.

The residual race in `activity_bar_open_more` is acceptable. If the click lands before the stored `toggledSideBar` is applied, the panel can open and then be replaced. `_ensure_panel_open` only retries when its own wait fails. `wait_for_logged_in` makes that window a few milliseconds, so I would not add more.

### 3. Low-medium: Selenium click interception from star tooltips (watch the Selenium pass)

`test_reset_restores_default_activities` (lines 91-92) clicks `hide(libraries)` and then immediately `show(rules)`. These are adjacent rows, and both buttons are `GButton tooltip`. On Selenium the tooltip opened by the first click can cover the neighbouring star and raise `ElementClickInterceptedException`. Playwright's actionability wait hides this.

If the Selenium pass fails there, the fix is to wait for `libraries` to leave the bar before clicking the second star. The test already does that wait two lines later, so it only needs reordering.

### 4. Low: `test_anonymous_bar` details

- `activity_bar.item(id="settings")` is the More button (`#activity-settings`), not a Settings activity. Use `activity_bar.more` so the test says what it checks.
- Line 204, `libraries.wait_for_absent_or_hidden()`, is redundant after the `logged_out_only` wait and can pass before the bar renders. It is harmless. Moving it after the `shown` loop would make it a real check.
- The second half checks only four ids for the registered user. `historygraph`, `multiview` and `recent-downloads` are asserted absent for the anonymous user but never shown to exist. A typo in one of those ids would make its `assert_absent` vacuous. Reusing the `not_shown` list minus `admin` for the registered check closes that.

### 5. Low: small vacuous or misleading bits in the masthead tests

- `test_masthead_logged_out_and_home_logo` (test_login.py:24) ends with `self.wait_for_masthead()`. The masthead is already visible on `/about`, so this proves nothing. `wait_for_path("")` carries the test. Either drop the last line or wait for something only the home page has, such as `activity_bar.item(id="tools")` or the center panel.
- `test_masthead_logged_in` (test_login.py:33-34). The username is `test` plus 10 random characters, 14 in all. The `[:24]` slice and the comment "the masthead cuts a long username short" describe a case the test never reaches. Drop both and compare with `==`, or register a long username if truncation is what should be covered.
- `test_masthead_help_opens_about` is real but thin. It would be stronger with one element of the About page after the URL wait.

### 6. Low: `wait_for_path` is exact-match only

`navigates_galaxy.py:389-396`. The helper compares the whole URL, so a query string or hash makes it time out. That is right for its four callers. The docstring should say it (for example "exactly at `path`, with no query"), so nobody reaches for it on `workflows/run?id=...`.

Its placement next to `get` is right, and using `build_url`, which gives the `for_selenium` base, is correct.

### 7. Low: naming and scoping in navigation.yml

- The button is `activity_bar.more`, the panel is `activity_bar.settings`, and the helpers are `activity_bar_open_more` and `activity_bar_more_listed_ids`. That is two names for one thing, and the editor calls it "Options". It is workable because the client itself says "settings". A one-line comment on the `settings:` block ("the More / Options panel") would settle it. I would not rename.
- `items`, `open`, `hide` and `show` are not prefixed with `.activity-settings-panel`, while `search`, `clear_search`, `reset` and `no_matches` are. The class names are unique, so this is only a consistency nit.
- `.activity-settings-panel` is the right choice. `ActivityPanel` already binds `data-description` to the localized title, which differs between the analysis bar and the editor. A title selector would be a text selector, and a second `data-description` would collide. The class matches the existing `activity-settings-item/-open/-title` family.
- The many per-feature `X.activity: '#activity-...'` selectors duplicate `activity_bar.item(id=...)`. Leave them: consolidating would churn files the siblings touch.

### 8. Low: commit messages

The messages are accurate and in Galaxy's imperative style.

- `fd9a954214f` "Make test_logout check the masthead, and drop selectors nothing matches". The title fits `masthead.username` only. `masthead.workflow` and `preferences.activity_expand` were unused rather than unmatched, and `.activity-panel-footer` still exists. The body says so correctly. Consider the title "... and drop unused selectors", or split the commit in two.
- `518a69ac412` "Rename history_panel_muli_operation_select_hid to ..._multi_...". This is fine, though spelling out the new name would help a search.
- `4d54fc9e314`. The body says "its star a data-description and the panel a class". Mention the fourth attribute, the "no matching activities" one, or say "the list".

## Answers to the specific questions

### 1. Are the tests meaningful, non-vacuous and robust?

| Test | Assessment |
|---|---|
| `test_hide_and_show_activity` | Sound. Persistence is proven after the reload by the `show` star existing, not only by absence. |
| `test_show_activity_hidden_by_default` | Sound. `rules.assert_absent()` is anchored on `libraries` visible. The click, the route and the active state are each checked. |
| `test_open_activity_from_more_panel` | Sound. It covers both branches of `executeActivity` (route and panel). `item(rules).assert_absent()` is immediate but anchored. |
| `test_search_more_panel` | Meaningful: title match, description match, clear and the empty state. "Librar" and "advanced import" each match exactly one default activity. Failure mode: finding 1. A minor one: `all_ids` would go stale if an availability gate (unprivileged tools) resolved after the first read. That cannot happen in the default test config. |
| `test_reset_restores_default_activities` | Sound, including the cancel path. Selenium risk: finding 3. |
| `test_bar_is_saved_per_user` | Sound and valuable. It would catch storage that is not keyed per user, and a login that stops doing a full page load, since `useUserLocalStorageFromHashId` binds once per page. The second user's checks can pass on defaults, but the check on returning to the first user cannot. |
| `test_toggle_and_close_side_panel` | Good up to the reload. The last three lines are finding 2. |
| `test_workflow_editor_bar_is_separate` | Sound. The return to the analysis bar is anchored on `tools` and the `show` star. |
| `test_anonymous_bar` | Sound after the `logged_out_only` anchor. See finding 4. |
| `test_masthead_*` (3) | Real but light. See finding 5. |
| `test_logout` (changed) | Now non-vacuous: `logged_out_only` visible, then `user` absent. |
| flatten test | Meaningful. It drives the rule builder menus and asserts the result through the API: collection type, the concatenated identifier, and forward/reverse. It cannot pass if a mapping was not set. No concerns. |

### 2. Are the helpers the right abstractions, and should existing code use them?

- `activity_bar_open_more` is the right abstraction, and it sits next to the other Activity Bar helpers. `activity_bar_more_listed_ids` is fine once finding 1 is fixed.
- `wait_for_path` is right: see finding 6.
- Reuse that is safe (neither sibling touches these files):
  - `lib/galaxy_test/selenium/test_command_palette.py:36-40`. Replace the `_wait_on(... endswith("/datatypes"))` block with `self.wait_for_path("datatypes")`.
  - `lib/galaxy_test/selenium/test_upload_activity_collection.py:47-55`. The comment describes exactly the race `_ensure_panel_open` handles. Replace the `tools.activity` wait plus the raw `more` click with `self.activity_bar_open_more()`. This gives the helper a real second consumer.
- Reuse I would not do:
  - `upload_activity_helpers.py:323-328`. It is a last-resort fallback with `is_absent`/`is_displayed` guards. Swapping in the helper changes its semantics for no test benefit.
  - The `... in self.current_url` asserts in `test_histories_list.py` and `test_workflow_*`. They carry query strings, which `wait_for_path` cannot match.

### 3. Selector naming and placement

Good. See finding 7.

### 4. Would I split `test_anonymous_bar`?

No. The registered half is the control that makes the anonymous half's absences meaningful. Strengthen it as finding 4 describes, and consider the name `test_anonymous_bar_hides_user_activities`.

### 5. Commit messages

Fine. See finding 8.

## Possible product bug (not for this branch; unverified, read from code only)

`activityStore.restore()` (client/src/stores/activityStore.ts:65-67) assigns `currentDefaultActivities.value.slice()`. That is a shallow copy, so the store then holds the same objects as the module-level `defaultActivities`. A star toggle after a reset (`onFavorite` sets `activity.visible`) would therefore mutate the defaults themselves. A second Reset in the same page load would then not undo that toggle.

No test here does reset, toggle, reset, so the branch does not hit it. It is worth a manual check, and an incubating issue if confirmed. A "reset twice" step in `test_reset_restores_default_activities` would be the test once it is fixed.

No security concerns found.
