Run via Claude Fable 5.2; effort inherited from the coordinating session.

# Baseline refactor

The branch's two leading commits became three: two that only refactor `dev`'s tests, then one that adds the new helpers. The tree at the head is unchanged by this; only the history differs. The new head is `1f665297e92`, not pushed.

## What was wrong with the two leading commits

- **"Share SSE settings and waits" left one of the four SSE tests out.** `test_entry_point_sse.py` set the same options and defined the same waits as the other three, but moved onto the SSE base only in the next commit.
- **The stubs commit mixed three things.** It finished the SSE move, moved `test_entry_point_sse.py`'s job and entry point setup into a base class, and added about a hundred lines of helpers that no `dev` test uses.

## The three commits now

1. **`522abf50864` Share SSE settings and waits among integration Selenium tests.** All four SSE test files derive from `BaseSSESeleniumIntegration`. `test_entry_point_sse.py` keeps its own stub and its `interactivetools_enable` setting here. Options and timeouts are what each test had on `dev` (15 seconds to connect, 30 for the reconnect test).
2. **`d1dd99c9998` Move test_entry_point_sse.py's interactive tool stubs to a base class.** `_base_interactive_tools.py` holds only what that test uses: the setting, `_create_it_job_with_entry_point`, `_configure_entry_points` and `EntryPointHandle` (job, id, name). The stub does what it did on `dev`. Its signature changed: it returns the handle in place of a pair of raw ids, and the unused `tool_port` parameter is gone. After this commit `test_entry_point_sse.py` is in its final form.
3. **`743e24576f6` Add entry point stubs and checks for tests of the Interactive Tools pages.** Everything new: the output dataset, the second entry point, the handle of a launched tool and its `requires_domain` field, the configured stub, the stop and the three checks, `_live_update()` and the window recorder. It touches only `_base_interactive_tools.py`.

The selectors commit and the 21 test commits follow as before. Neither refactor commit is named "Baseline tests"; they add no tests.

## Checks

| Check | Result |
|---|---|
| `test_entry_point_sse.py`, Playwright, at commit 1 | 2 passed |
| `test_entry_point_sse.py`, Playwright, at commit 2 | 2 passed |
| `test_entry_point_sse.py`, Playwright, at the head | 2 passed |
| ruff, black and isort at each of the three commits | clean |
| mypy the CI way at commit 2 and at the head | no errors in the branch's files |

The notification, reconnect and quota meter files are the same in commit 1 as they were in the old first commit, so they were not rerun.

## Left alone

- **The second commit changes the stub's return type.** A stricter move would keep the pair of ids and change it in the third commit, which would touch `test_entry_point_sse.py` three times for no gain. The test's steps and assertions are the same either way.
- **The repeated "connect, baseline, act, wait for an event" in `dev`'s SSE tests** is not folded into a helper, as decided in the earlier thermo round.
