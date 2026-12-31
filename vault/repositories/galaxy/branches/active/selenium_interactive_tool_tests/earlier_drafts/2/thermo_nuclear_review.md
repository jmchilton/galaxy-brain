Run via Claude Fable 5.2 at high effort.

# Thermo-nuclear code quality review

The review of `8cdf5ab929b` found four structural problems, all in the Python test code, and I fixed all four: the two untyped mixins are now real classes, the entry point stubs return a typed object, and the paired live update hooks are one context manager. Nothing changed in the client, `navigation.yml` or `NavigatesGalaxy`. The branch is still 16 commits with one test per commit; the new head is `8a8cadd38ff`, not pushed. The nine test files differ from the old head by 165 added and 180 removed lines.

## Acted on

- **`SSEUpdatesMixin` is now `BaseSSESeleniumIntegration`**, a subclass of `SeleniumIntegrationTestCase` in `_base_sse.py`. The mixin had no typed `self`, so it needed three `type: ignore` comments and failed `make mypy`. The comments are gone. The class also sets `ensure_registered`, which every user of it set.
- **`InteractiveToolsPanelLiveUpdates` is now a test class.** `TestInteractiveToolsPanelLiveUpdatesSeleniumIntegration` holds the two live update tests under polling, and the SSE class subclasses it together with the SSE base. The panel file starts three Galaxy servers where it started two.
- **The stubs return a `StubbedEntryPoint`** (job id, encoded id, name). They used to return a pair of raw ids that every caller threw away, and tests then asked the API for the encoded id by name. `_entry_point_id`, `_running_entry_points` and the `name` and `tool_port` parameters are gone; `_stop_entry_point`, `_configure_entry_points` and `_assert_entry_point_address` take the stub, and `_assert_stopped` replaces three copies of an API check.
- **`_expect_live_update` and `_assert_live_update` are one context manager, `_live_update()`.** The SSE class wraps it, so the event baseline is a local and no longer an attribute set in one hook and read in the other. `_mark_page` and `_assert_page_not_reloaded` had no other caller and moved into it.
- **The stubs commit's message** said the SSE settings moved to a mixin in that commit; it now describes the stub.

## Not acted on

- **The other SSE tests repeat "wait for the connection, take a baseline, act, wait for an event" five times.** A context manager on the SSE base would fold them, as the panel's SSE class now does locally. I left those bodies alone because they are `dev`'s tests and take screenshots between the steps. Worth a follow-up if you want it.
- **`navigation.yml` repeats the panel prefix in three selectors.** Removing it needs `${_}` to resolve for siblings in `lib/galaxy/navigation/components.py`, a change to shared infrastructure. Earlier rounds reached the same conclusion.
- **`InteractiveTools.vue` has two status spans with the same id expression.** One span with a computed attribute would be tidier, but that restructures a product template.
- **`interactive_tools_activity_wait_for_count` branches on zero.** The client shows no indicator at zero, so the two cases are different waits.
- **`_record_window_open` and `_wait_for_window_open` sit in the base with one caller.** An earlier review moved them there on purpose.
- **`navigates_galaxy.py` is over 3,600 lines.** It was before the branch, which adds 38.
- **Stubbed tools are now all named `selenium entry <uuid>`**, so screenshots no longer show "panel entry" or "list entry" names. Say if you want the prefixes back.

## What changed per commit

| Commit | Change |
|---|---|
| `a9341b63a8f` Share SSE settings and waits | `BaseSSESeleniumIntegration` replaces the mixin; the notification, reconnect and quota meter classes derive from it alone |
| `5585fe651d7` Share entry point stubs | `StubbedEntryPoint`, the helper changes above, `test_entry_point_sse.py` moved onto both bases; message reworded |
| `18fd24fd1f8` Selectors and helpers | unchanged |
| `d372d015d14` to `e9afdcf2408`, one test each | every test uses the stub object; the three live update tests use `with self._live_update():` |
| `fa88c948bdc` second tool | introduces the panel base class with `_live_update()` and the live updates test class |
| `8a8cadd38ff` SSE | the SSE class subclasses the SSE base and the live updates class |

The history test helper `_running_tool_output_item(name)` became `_create_running_tool_with_output()`, which returns the stub.

I rebuilt the 16 commits from the final tree with a script, keeping each commit's message and test set, because fixups to 13 commits of appended tests conflict with each other. The two later corrections went in by fixup and autosquash.

## Checks

| Check | Result |
|---|---|
| `test_interactive_tools_panel.py`, Playwright, final tree | 9 passed |
| List, history, entry point SSE, notification SSE, quota meter SSE and SSE reconnect files, Playwright, one run | 11 passed |
| mypy the CI way (`cd lib && mypy` on the nine files) | no errors in the nine files; 26 errors at the old head, 5 now, all in `driver_factory.py` and `notification.py` |
| Collection of the panel and SSE files | same tests as before; panel file is 2 live update, 5 panel and 2 SSE |
| ruff, black and isort at each of the 16 commits | clean |
| `type: ignore` in the nine files | none |

No Selenium pass, as instructed. Prettier was not run: no client file changed.

The first panel run had 3 failures. I had encoded the stub's id with the general encoder, and entry points use their own (`IdAsLowercaseAlphanumEncodingHelper`). After the fix all 9 passed.

The mypy command run from the worktree root reports "Function is missing a type annotation" for every test in these files, and for `dev`'s own files too. That is a stricter configuration than CI's, so I judged by the `cd lib` invocation.

<details>
<summary>Details</summary>

Findings as reviewed at `8cdf5ab929b`, most serious first.

1. **Structural: two mixins with an untyped `self`.** `SSEUpdatesMixin` called `execute_script` and a cooperative `super().handle_galaxy_config_kwds` on a class that defines neither, and silenced mypy with comments. `InteractiveToolsPanelLiveUpdates` used `components`, `_mark_page`, `_create_active_entry_point` and a dozen `NavigatesGalaxy` helpers the same way, and its docstring had to explain where to mix it in. Both are "magic" in the review's sense: the class only works in a position in the MRO that nothing states. Remedy: real classes. Fixed.

2. **Boundary: the stubs' return type hid the real contract.** `_create_it_job_with_entry_point` returned `tuple[int, int]`. No caller used the second member and most discarded both. Tests needed the encoded id, so they named the entry point up front and called `_running_entry_points()[name]["id"]` through `_entry_point_id(name)`, one API request per call. `_assert_entry_point_address(address, name)` made another. The display test had to look the id up before stopping the tool, an ordering constraint with no visible reason. Remedy: a typed stub that carries the id. Fixed; five helpers became four, each simpler, and tests no longer make up names.

3. **Non-atomic pair: `_expect_live_update` and `_assert_live_update`.** Two calls a test had to make in the right places, with the SSE subclass passing a baseline between them through `self._sse_baseline_ts`. Under them, `_mark_page` and `_assert_page_not_reloaded` were a second pair of the same shape. Remedy: one context manager. Fixed.

4. **Unneeded optionality: `tool_port`.** One caller passed the default. Removed with finding 2, along with `name`, which nothing needs once the stub carries its name.

5. **Repeated SSE gate in existing tests.** See "Not acted on".

6. **Selector prefix repetition, the two status spans, the zero branch, the window recorder's home.** See "Not acted on".

Checked and found fine:

- No file crosses 1,000 lines because of the branch. The new test files are 46 to 170 lines.
- The `NavigatesGalaxy` helpers reuse `_ensure_panel_open` and `css_attribute_value`; none wraps a single call without adding the wait type or the component path.
- The Vue changes add attributes only. No new conditionals, and no logic moved.
- `test_entry_point_sse.py`'s diamond (`BaseSSESeleniumIntegration`, `BaseInteractiveToolsSeleniumIntegration`) resolves with cooperative `super()` calls, and mypy accepts it.
- `test_interactive_tools_panel_drops_tool_stopped_elsewhere` stays out of the live updates class, since the SSE class would inherit it and fail on the recorded product bug. It reaches `_live_update()` through the panel base class, which holds no tests.
- No security findings.

</details>
