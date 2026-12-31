# Review of the first scope expansion

A read-only review of the expanded branch found one real problem and several good points on test strength; I acted on all six findings and most nits.

Acted on:

- **`data-state="running"` was not inert.** `client/src/style/scss/base.scss` styles every `[data-state="<state>"]` with the history state colors, so a Running tool in the panel and on the list page picked up a background. The attribute is now `data-entry-point-state`. The original-scope alt branch still has the old name.
- **The SSE class did not prove the push.** The live update tests now call two hooks around each server change. The SSE class waits for the SSE connection first and asserts afterwards that an event arrived; both classes wait for the panel's launch list before the change, so the panel's own mount fetch is already out.
- **List page status.** The id and attribute sit on the two existing spans; no wrapper element is added.
- **History stop test.** Its last assertion could not fail; it now waits for the Delete button to return.
- **History display test.** It compares the entry point id in the opened address, not the whole URL.
- **Shared SSE setup.** `SSEUpdatesMixin` in `_base_interactive_tools.py` holds the config and the three wait helpers that `test_entry_point_sse.py` had.
- **Nits:** panel helpers renamed to `interactive_tools_panel_*` and `interactive_tools_activity_wait_for_count`; the frame's two alerts have separate `data-description`s, so the stopped-tool test needs no text match; the `window.open` recorder moved to the base class; the history tests share their setup; the empty-list selector is scoped to the table.

Not acted on:

- **`${_}` in `panel.search`, `panel.tool` and `panel.no_matching_tools`.** `${_}` is only filled in for children reached through a called `_`; these are read straight off the component.
- **`list.starting` selector.** Nothing uses it.
- **The last commit adds a class, so two collected tests.** It reruns two existing tests under another configuration and stays one commit.
- **Merge conflict with `selenium_tool_form_tests`.** Still that branch against today's `dev`; see the implementation debrief.

<details>
<summary>Details</summary>

Findings as reported, most serious first:

1. High: `data-state="running"` matches the unscoped rule at `base.scss:168-197` (`border-color`, `background-color`, hover and focus variants). `"starting"` is not a state key, so only Running entries were affected.
2. Medium: with polling off, the panel's mount fetch (issued after `toolStore.fetchTools()`) or the refetch on SSE connect could deliver the change, and nothing asserted SSE was in use.
3. Low: the list page's status cell gained a wrapping `<span>`.
4. Low: `item.wait_for_visible()` at the end of the history stop test could not fail.
5. Low: the display test compared the opened URL with a `target` fetched through another host.
6. Low: SSE configuration duplicated between two classes, with no reason given for Celery being off.

Nits: window recorder helpers committed one test early; mixin docstring mentioned SSE before the SSE class existed; helper names mixed prefixes; repeated selector prefixes; one `data-description` for two frame alerts; a link element held across an API call; repeated history setup; the mixin's untyped `self`.

Checked and found fine: commit order and self-containment (ruff on every commit's test files); the mixin's tests are collected exactly twice; the other attributes are inert and collide with no CSS, vitest or E2E selector; no stock tour is affected; recording `window.open` is sound, since `ContentItem.vue` calls the global at click time; polling waits use 30 seconds against the 10 second poll; no security findings.

</details>
