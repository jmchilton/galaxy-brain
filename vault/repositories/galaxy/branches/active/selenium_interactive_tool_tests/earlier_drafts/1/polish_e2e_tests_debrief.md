Run via claude-fable-5-2 at low effort.

# Polish E2E tests debrief

The two panel tests already met the polish checklist, so the only changes were two more screenshots and using the framework's random-name helper in place of a repeated `uuid4` expression.

## Changes made

Both changes are in `test/integration_selenium/test_interactive_tools_panel.py`, folded into the commit of the test they belong to. The branch still has four commits; the new head is `1443e93ce7c`, not pushed.

- **Screenshots.** These are the only tests over the Interactive Tools panel, and only the Running state was captured. Added `interactive_tools_panel_stopped` after the stop in the first test and `interactive_tools_panel_two_tools` at the end of the second.
- **Entry point names.** Both tests built names with `f"panel entry {uuid4().hex[:8]}"`. They now call `self._get_random_name(prefix="panel entry ")`, and the `uuid` import is gone.

| Commit | Content |
|---|---|
| `f68fc48f8c4` | Shared stubs (unchanged) |
| `4d6fa7ca7b0` | Selectors and panel helpers (unchanged) |
| `0923c47acf6` | `test_interactive_tools_panel_running_and_stop` (was `94e56405592`) |
| `1443e93ce7c` | `test_interactive_tools_panel_shows_second_tool` (was `787af102052`) |

## Checks

- Both panel tests under Playwright with the run script: 2 passed.
- ruff, black and isort on the test file: clean. ruff is also clean on the file as of the first test commit.
- No Selenium pass, as instructed.

## Checklist, item by item

- **Raw selectors.** None in the tests or helpers. Everything goes through `components.interactive_tools` in `navigation.yml`.
- **Shared abstractions.** The panel operations are already `NavigatesGalaxy` helpers (`interactive_tools_panel_open`, `interactive_tools_panel_active_tool`, `interactive_tool_wait_running`, `interactive_tool_stop`), and the stubs are on the shared base class. The repeated name expression was the only leftover.
- **Sleeps.** None. Every step waits on a target; the Running wait uses `GIE_SPAWN`.
- **Screenshots.** Extended as above.
- **DOM decoration.** The branch already adds `data-entry-point-name` and `data-state` to each active tool row and `data-description` to the new tab link and stop button. The existing tests need nothing more.
- **Client refactoring.** Nothing would improve these two tests.

## Left alone

- **The panel selector is repeated in `active_tool._`.** A sub-component's `${_}` refers to its own root, not its parent's, so the panel prefix can't be referenced. Other panels in `navigation.yml` repeat theirs the same way.
- **`interactive_tools_panel_open` checks `panel._.is_absent` without waiting.** It runs after the activity button is visible, and the panel only opens on a click, so there is no transition to race.
- **The `href` assertion reads the attribute from the element.** There is no SmartTarget method for arbitrary attributes, and `get_attribute` works on both backends.

## For the scope expansion

The planned tests will want decoration that nothing uses yet, so I did not add it here:

- A `starting` selector (`${_}[data-state="starting"]`) for the Starting to Running test; the attribute value already exists.
- A `data-description` on the tool name link (`.tool-link`) for the open-from-name test.
- `data-description`s on the launch list rows, the search input and the "No matching interactive tools found" message for the launch list and search tests.
