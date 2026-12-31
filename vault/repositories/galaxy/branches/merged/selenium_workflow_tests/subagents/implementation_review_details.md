Run via Fable 5.2 (claude-fable-5-2) at low effort.

# Implementation review: selenium_workflow_tests

Static review of the six commits on `bdcf3575aba` (`c636ca09acd`..`65bf6c3d26c`). No server, browser or E2E test was run. Checked locally: `test/unit/selenium/test_workflow_index.py` passes; `ruff`, `black` and `isort` are clean on the six changed Python files; `git merge-tree` of this branch with `jmchilton/selenium_upload_history_tests` merges cleanly (the sibling's hunks in `navigates_galaxy.py` and `navigation.yml` are in other regions: history panel, histories, upload activity).

No selector changed here is used by a tour under `config/plugins/tours`. Nothing security-sensitive was found.

## Answers to the domain questions

### 1. What happens when the search box gets "GTN Training: X"

The helper is needed; the earlier note that colon titles open fine is wrong for the current client.

- `getWorkflowFilters` builds `Filtering` with `quoteStrings = false` (`client/src/components/Workflow/List/workflowFilters.ts`). In that mode `splitPairs` (`client/src/utils/filtering.ts:409-422`) treats any `\S+:` as the start of a `key:value` pair, so the text parses as leading text `GTN` plus a pair with key `Training`.
- `Training` is not a valid filter, so `useFilterTextValidation` reports `hasInvalidFilters` (`client/src/composables/filterTextValidation.ts:23-25`).
- `WorkflowList.vue` `load()` then returns without fetching (`:187-202`), and the template shows the "Invalid filters in query" alert in place of the card list (`:532-553`). No card is ever rendered, so the card lookup times out.
- The server would have coped: `parse_filters_structured` only reserves the known keys, so `Training:` would be a plain word. The block is entirely in the client.

Helper behaviour on edge cases (`workflow_search_term`, `lib/galaxy/selenium/navigates_galaxy.py:308-310`):

| Name | Term | Result |
| --- | --- | --- |
| `a: b: c` | `a` | Under 4 chars, server drops it, list unfiltered; exact-title pick still finds the card on the first page |
| `10:30 run` | `30 run` | Same: both words under 4 chars |
| `name:foo` | `name` | Fine |
| `x: 'quoted part'` | `'quoted part'` | Client strips the surrounding quotes, server searches the phrase; fine |
| `John's workflow` | unchanged | Unpaired quote is plain text on both sides; fine |
| `:` or empty | empty | Clears the search; exact-title pick only |

So the helper is correct, and a short longest part degrades to the exact-title path from commit 2 rather than failing.

It is not yet justified for Galaxy's own tests: see finding 1.

### 2. Picking an exactly-titled card before the search has filtered

- The docstring is accurate. `filter_terms` drops unquoted raw terms shorter than `DEFAULT_MIN_RAW_TERM_LENGTH = 4` (`lib/galaxy/util/search.py:13`, `:135-137`), and the workflow index applies it (`lib/galaxy/managers/workflows.py:359`). "Cat run" yields no terms and no filter.
- Stale elements: cards are keyed by workflow id (`WorkflowCardList.vue:109`) and a search reload uses the overlay (`load(true)`), which keeps the list mounted, so the picked element normally survives the reload. `_workflow_card_action` and `workflow_card_download_href` wrap the lookup and the click or attribute read in `retry_call_during_transitions`, which covers the overlay intercepting the click.
- Duplicates: two cards with the exact title fall through to the containment branch and return `None` unless there is one card, so the lookup times out loudly. Good.
- Residual risks are in findings 6 and 7.

### 3. The tests

See findings 2 to 5 and 8 to 10. Short version: all five assertions are meaningful and would fail if the feature broke; the weak spots are waits, not assertions.

- Selectors: `.mark-terminal-visible` / `.mark-terminal-hidden` are state classes set by `NodeOutput.vue:378-379` and scoped under `[data-output-name]`; `.ui-form-field` under `#form-element-<name>` is the same family as the existing `collapse_icon` / `connect_icon`; `[id^="g-card-action-workflow-download-"]` is an existing id-based selector. None needs a new test id. `.markdown-wrapper` / `.markdown-component` are the classes the existing report and page tests already use.
- `test_publish_workflow`: `workflows.dropdown(id=...)` is the same proof `test_published_workflows.py::test_index` uses, so it is consistent, with the caveat in finding 4.

### 4. gxui-only code, dead helpers, obvious comments

- Both helper commits currently have no Galaxy test that needs them (finding 1).
- No dead helpers: every new selector and helper has a caller. Removing `workflow_sharing_click_publish` is right; `make_accessible_and_publish` appears nowhere in `client/src`.
- No obvious comments were added.

## Findings, ranked

### 1. Helper commits 1 and 2 have no red/green proof in Galaxy's own suite (medium)

`lib/galaxy/selenium/navigates_galaxy.py:308-310`, `:2339-2358`; `test/unit/selenium/test_workflow_index.py`.

No test under `lib/galaxy_test/selenium` opens a workflow by a name with a colon, or by a name whose words are all under four characters while the user owns a second workflow. Names are random 10-character strings, `TestWorkflow1`, `fordelete` and `forbookmark`. As extracted, both commits serve only gxui callers, which the branch rules exclude. The unit test only restates the split; its second assert (`"Cat run" == "Cat run"`) is trivial.

Suggested fix: add one E2E test per helper commit (or fold each into its commit), for example in `test_workflow_management.py`:

- Colon: upload a workflow through the API named `f"Colon: titled {random}"`, call `workflow_index_open_with_name(name)`, assert the editor opens. Red on dev (invalid-filter alert, no cards), green with commit 1.
- Short words: upload two workflows, one named `Cat run`, call `workflow_index_open_with_name("Cat run")` (or bookmark it). Red on dev (list stays unfiltered and the other title fails the containment check), green with commit 2. This needs a fresh user so `Cat run` is unique.

With the colon E2E in place, drop the unit test or cut it to the one colon assert.

### 2. `test_report_tab` waits on the absence of the word "Loading" (medium)

`lib/galaxy_test/selenium/test_workflow_invocation_details.py:99-105`.

The poll is sound only if every nested element is already showing a loading span when the first component becomes visible. An element that has rendered nothing yet passes the check early, and the assertions then fail instead of waiting. It is also text-based, which the branch rules discourage, and would hang on a report that legitimately contains "Loading". `report.wait_for_visible().text` inside `_wait_on` can also raise on a stale element while the markdown re-renders; `_wait_on` does not retry exceptions.

Suggested fix: make the expected content the wait condition and drop the "Loading" check:

```python
expected = ("Workflow Inputs", "text_input", "split_up")

def rendered_report():
    text = invocations.report.wait_for_visible().text
    return text if all(e in text for e in expected) else None

report = retry_call_during_transitions(lambda: self._wait_on(rendered_report, "invocation report to render"))
```

If a loading check is still wanted, use the existing stable hook `[data-description="loading message"]` (`LoadingSpan.vue`) scoped under `.markdown-wrapper` and wait for it to be absent.

### 3. `workflow_editor_set_output_hidden` silently does nothing when the toggle is not rendered (medium-low)

`lib/galaxy/selenium/navigates_galaxy.py:1701-1712`.

`if before(name=output).is_absent: return` is an immediate check. If the node has not rendered, the output name is wrong, or the step shows no eye toggle (`showCalloutVisible` false), the helper returns as if the state were already set. The test hides this by waiting for `output_visible_toggle` itself first (`test_workflow_editor.py:650`).

Suggested fix: wait for the target state when the "before" toggle is absent, so a missing toggle fails:

```python
if before(name=output).is_absent:
    after(name=output).wait_for_present()
    return
```

Better, add one selector matching either state (`[data-output-name='${name}'] .mark-terminal-visible, [data-output-name='${name}'] .mark-terminal-hidden`), wait for it, then branch. The test's own pre-wait can then go.

### 4. `test_publish_workflow` can be satisfied by the My workflows card (low)

`lib/galaxy_test/selenium/test_workflow_sharing.py:112-113`.

`navigate_to_published_workflows` opens the My workflows list and then clicks the Published tab. The user's own card on the My list carries the same `g-card-extra-actions-<id>` id, so `dropdown(id=...).wait_for_visible()` could match it in the moment before the list switches. The API check (`wait_for_published`) already proves the toggle works, so a false pass needs both a lost race and a broken Published list; still, the UI assertion is the only thing this line adds.

Suggested fix: wait for the Published tab to be the active one before the card check (for example a `published_tab_active: '#published a.active'` selector, or assert the URL ends with `/workflows/list_published`). `test_published_workflows.py::test_index` has the same pattern; leave it, or fix both in `navigate_to_published_workflows`.

Note for the debrief: the test leaves a published `TestWorkflow1 (imported from URL)` behind. I found no test that counts cards on the Published tab, so this is harmless today.

### 5. `test_download`: workflow picked by position, and the click no longer adds much (low)

`lib/galaxy_test/selenium/test_workflow_management.py:90-96`.

- `api_get("workflows")[0]` is right for a freshly registered user, and the default order (own first, newest update first, `managers/workflows.py:425-428`) makes it right in most other cases. With `GALAXY_TEST_SELENIUM_USER_EMAIL` set the user is reused and the pick depends on ordering. Suggested fix: select by name and assert there is one: `[w["id"] for w in self.api_get("workflows") if w["name"] == name]`.
- The href assertion plus `api_get(route)["name"] == name` is the real test. The remaining click only shows the anchor is clickable and starts a browser download during teardown. It also clicks the first download button on the page, not the named card's. Suggested fix: drop the click, or keep it with a one-line reason.
- `workflow_card_download_href` is annotated `-> str` but `get_attribute` returns `str | None` (`web_element_protocol.py:52`). Suggested fix: assert the value is not `None` in the helper, which also gives a clearer failure than `AttributeError` on `.endswith`.

### 6. Exact-title pick can hide a duplicate on another page (low)

`lib/galaxy/selenium/navigates_galaxy.py:2353-2354`.

When the search never filters (short words), `titles.count(name) == 1` is judged on the current page only. A second workflow with the same title on a later page is no longer detected; before this commit the lookup simply timed out for such names. It needs more workflows than one page holds, so it is unlikely in tests.

Suggested fix: none required; say "on the current page" in the docstring.

### 7. `workflow_delete_by_name` uses the card after the retry wrapper (low, widened by commit 2)

`lib/galaxy/selenium/navigates_galaxy.py:2414-2420`.

The card can now be returned while the search reload is still in flight for any multi-workflow user, where before that happened only when the unfiltered list already satisfied the check. `card.find_element(...)` and `delete_item.is_displayed` then run outside `retry_call_during_transitions`. Cards are keyed by id and stay mounted under the overlay, so this should hold; it is the place to look if delete or bookmark tests flake.

Suggested fix: none now. If it flakes, wait for the overlay to clear in `_wait_for_workflow_card_named` before returning the card.

### 8. `workflow_editor_set_runtime_value` repeats `workflow_editor_ensure_tool_form_open` (low)

`lib/galaxy/selenium/navigates_galaxy.py:1714-1721` against `:1723-1728`.

The first three lines of the body are that existing helper, except it clicks the node title and the existing one clicks the node.

Suggested fix: call `self.workflow_editor_ensure_tool_form_open(node)` unless the title click is needed, in which case say why in the commit message. The name also reads as a setter while the body toggles; a second call would time out on `wait_for_absent`, which is loud enough, so the docstring's "Toggle" is sufficient.

### 9. Editor tests read the saved workflow after a fixed sleep (low, existing pattern)

`lib/galaxy_test/selenium/test_workflow_editor.py:652-657`, `:663-670`.

`assert_workflow_has_changes_and_save` clicks Save and sleeps `UX_RENDER`; the API download follows at once. The test just above (`test_step_input_default_survives_save_until_form_changes_it`) does the same, so this is consistent with dev. In `test_hide_output` a slow first save could also reset the changed state after the second toggle and trip the `g-disabled` assert.

Suggested fix: optional. Poll the API result (`self._wait_on(lambda: "HideDatasetActionout_file1" in cat_post_job_actions(), ...)`), or have the framework helper wait for the save button to regain `g-disabled`.

Minor: the neighbouring test gets `workflow_id` from `upload_yaml_workflow(name=...)`; the new tests look it up with `index_ids(search=name)[0]` because `open_in_workflow_editor` returns only the name. Fine as is.

### 10. `invocations.report` duplicates `pages.markdown_wrapper` (nit)

`client/src/utils/navigation/navigation.yml:1659-1660` against `:868`.

Both are `.markdown-wrapper`. The existing report tests use the raw string `.markdown-component`.

Suggested fix: keep the invocation-scoped names (they read better in the test); no change needed. If a scoped selector is wanted, the Report tab has no wrapper class of its own today, and adding one would be a client change beyond what the test needs.

## Considered and not recommended

- Searching `name:'<name>'` for an exact server-side match (quoted keyed terms bypass the four-character rule and `text_column_filter` uses equality). It would replace both helper commits for exact names, but callers also pass partial names (`TestWorkflow1`, `fordelete`), names with a quote would break, and it cannot be verified without E2E.
- Replacing `:` with a space instead of taking the longest part. It keeps every word for the server's per-word match, but the containment fallback in `_workflow_card_named` compares the whole term and would need to become per-word.
