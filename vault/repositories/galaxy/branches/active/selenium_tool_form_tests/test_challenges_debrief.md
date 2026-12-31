Run via Fable 5.2 (claude-fable-5-2) at unknown effort.

# Test challenges debrief

Second hardening round, after the second scope expansion. Every test on the branch stands as written; I changed nothing. The branch is still `11b022f9ce2`, 27 commits on `origin/dev`, with a clean worktree.

I redid every check from scratch and did not reuse the first round's results:

- **Unit tests:** run at `HEAD` and again against `dev`'s driver code.
- **E2E tests:** challenged by reading them against the client and helpers, then run once on each backend at `HEAD`.

## Unit tests

All five run on real browsers against HTML fixtures, with no mocks of their own, and sit in existing test files.

| Test | Commit | Without the branch's change | Verdict |
|---|---|---|---|
| `test_assert_disabled_fails_when_enabled` | Baseline `ebcaa0c306a` | passes on all three backends | keep |
| `test_clear_empties_an_input` | Baseline `ebcaa0c306a` | passes on all three backends | keep |
| `test_assert_disabled_by_aria_disabled` | `83d030277d7` | fails on `selenium` and `proxy-selenium` at `assert_disabled`; passes on `playwright` | keep |
| `test_clear_of_an_empty_input_presses_no_key` | `4841f7e5ac0` | fails on `playwright` with `assert 'Delete' == ''`; passes on both Selenium backends | keep |
| `test_fill_refuses_a_list_for_a_field_without_multiple_datasets_mode` | `14f85448144` | fails on both backends with `DID NOT RAISE ValueError` | keep |

How they were checked:

- **At `HEAD`:** `-k "assert_disabled or TestClear or refuses_a_list"` over `test_has_driver.py` and `test_tool_form_fill.py` gives 17 passed.
- **Without the changes:** I restored `origin/dev`'s `has_driver.py` and `playwright_element.py`, replaced the list guard in `tool_form_filler.py` with `elif False:`, and ran the same selection: 12 passed, 5 failed, the five failures being those in the table. The three files were then checked out again.
- **The list refusal test** was checked with only its guard disabled. With the whole commit removed, `dev` raises `AttributeError` on `list.isdecimal`, which also fails the `pytest.raises(ValueError)`.

Challenges considered and not acted on:

- **`test_assert_disabled_by_aria_disabled` overlaps two E2E tests under Selenium** (`test_favorite_button_needs_login` and `test_run_disabled_until_required_dataset_available`). Kept: it takes seconds, it pins the backends to the same answer, and the E2E tests only reach Selenium in the weekly run.
- **The list refusal test covers a guard in test infrastructure.** Kept: it is one test in an existing file, not a dedicated file, and the error it pins is what a test author sees when they pass a list to the wrong field.
- **No fixture test of a successful list fill.** Three E2E tests cover it against the real widget, which a hand-written fixture would only imitate.

## E2E tests

The eleven tests in `test_tool_form.py`, each in its own commit, plus the edited `test_rerun_with_non_latest_version`. Each fails without what it covers, setup goes through populators, and selectors come from `navigation.yml`.

| Test | Fails without what it covers because |
|---|---|
| `test_tool_form_fill_multiple_datasets_runs_one_job_each` | with one dataset selected there is no batch hint, hid 4 never appears and the job count is 1 |
| `test_tool_form_fill_multiple_data_parameter_runs_one_job` | hid 4 would not read `first\nsecond\n`; a batch run would give two jobs |
| `test_tool_form_fill_multiple_datasets_by_label` | the label path asserts the labelled dataset shows as selected, and hid 4's content needs both |
| `test_tool_form_fill_collection_for_multiple_data_parameter_runs_one_job` | a mapped-over or unselected collection would not give `a1\na2\n` in one job |
| `test_run_disabled_until_required_dataset_available` | an enabled Run with no dataset fails `assert_disabled`; a form that ignores the new dataset keeps its error |
| `test_favorite_button_needs_login` | a star shown to an anonymous user fails `assert_absent`; an enabled favorites filter fails `assert_disabled` |
| `test_newer_version_badge_switches_to_latest` | no badge on 0.1 fails the wait; a badge that does nothing on a rerun leaves the form on 0.1 |
| `test_rerun_restores_multiple_datasets` | a rerun that restores one dataset, or the wrong order, never satisfies `restored()` |
| `test_favorite_tool_from_tool_form` | without a saved favorite the star's state never flips, the filter does not swap the two links and the API list is empty |
| `test_unfavorite_tool_from_tool_form` | `cat1` would stay listed and stay in the API list |
| `test_favorite_tool_from_tool_panel_search` | the panel star and the form star never reach `data-favorite="true"`, and the API list is empty |

Points I checked and left alone:

- **The two `assert_absent` calls are not races.**
  - The badge and the version span render from the same template (`FormCardSticky.vue`), and the test reads the version first.
  - The star renders with the options menu the anonymous test waits on.
  - Both targets are used positively by other tests, so a drifted selector would be caught.
- **The badge test does not pin the recorded bug.** It clicks the badge on a rerun's form, where it works, and its comment says why.
- **No test pins the empty-filter behaviour.** The unfavorite test keeps a second favorite so the filtered panel never becomes empty.
- **No `@managed_history`.** The new tests follow their neighbours in `TestToolForm`: a fresh anonymous session, or a freshly registered user, with its own history.
- **Hid literals** are correct in a fresh history and match the neighbouring tests; the collection test derives its hids from `third["hid"]`.
- **The exact error text** in the Run test names which validation error is showing, and has precedent in the file.

Both favorite tests that toggle assume a fresh user, which per-test registration gives. With `GALAXY_TEST_SELENIUM_USER_EMAIL` set to a reused account they would toggle the wrong way.

### `test_tool_panel_search.py`

The edit is a refactor of the Playwright-only `test_tool_panel_favorites_reorder_my_panel`: raw favorites API calls become `add_favorite` and `favorites`, and literal selectors become `navigation.yml` targets. It asserts what it did before. The drag still builds Playwright locators from the targets' selectors, which is right for a `@playwright_only` test.

## API tests

None on the branch. `lib/galaxy_test/api/test_users.py` still writes the favorites URLs out by hand; those tests are about that API's responses and error cases, are untouched by this branch, and I left them.

## Runs at `HEAD`

| Run | Result |
|---|---|
| Playwright, the 12 `test_tool_form.py` tests | 12 passed |
| Selenium, the same 12 | 12 passed |
| Playwright, `test_tool_panel_favorites_reorder_my_panel` | 1 passed |
| Browser unit tests, 17 selected | 17 passed |

The Selenium run overlapped another agent's browser run for a few minutes: theirs started 25 seconds after mine. About 6 GB stayed available throughout and nothing failed.

## Gaps worth a test (not implemented)

- **A favorite surviving a reload**, and unfavoriting from the panel's own star.
- **Removing the last favorite** while the panel is filtered. It is the behaviour recorded in `tool_panel_no_results_lists_all_tools`, so a test should wait for the decision there.
- **The newer version badge after a versions-menu switch.** Same: recorded in `tool_form_newer_version_badge_noop`, to be tested with its fix.
- **A `multiple="true"` parameter with `min`/`max`** refusing too few or too many datasets in the form. I did not look for a test tool that has one.

## Not done

- No vitest: the client changes are inert attributes and one extra value returned from a composable.
- No run of the whole `test_tool_form.py` file, only the tests the branch adds or changes.
