# Screenshots: toolshed_install_tool_panel_26_2

Screenshots successfully obtained: nine, from `test_admin_toolshed` under Playwright on `543629be80a`, 2026-12-27. They are in `screenshots/` (not committed). The same run under Selenium produced the same nine.

Two are new in this step and show the fix itself. I added the two `self.screenshot` lines to the test, and a wait for the tool form before the first.

| Screenshot | Shows |
| --- | --- |
| `admin_toolshed_search` | Search results for the test repository |
| `admin_toolshed_repo_details` | The repository's two revisions, nothing installed |
| `admin_toolshed_repo_install_settings` | The install dialog with "Selenium Test" typed as the target section |
| `admin_toolshed_repo_installed_revision` | The older revision installed, offering Uninstall |
| `admin_toolshed_tool_in_panel` | New. The tool panel finds the installed tool and its form opens, with no page reload |
| `admin_toolshed_repo_installed` | Installed Only, with the "Newer version available!" badge |
| `admin_toolshed_installed_only` | The installed repository's revisions under Installed Only |
| `admin_toolshed_repo_uninstalled` | Both revisions offer Install again |
| `admin_toolshed_tool_gone_from_panel` | New. The tool panel answers "No results found" for the tool after the uninstall, with no page reload |

Three things the screenshots show that are not this branch's:

- **`admin_toolshed_repo_installed`** catches the Search All / Installed Only radios in mid-transition, so both look half selected. The wait before it is for the badge, which is there.
- **The action buttons are cut off at the right edge** of the revisions table in every details screenshot. The branch does not touch that markup or its styles.
- **The status column reads "Installed" and "Uninstalled".** [polish_e2e_tests_debrief.md](polish_e2e_tests_debrief.md) says the cell is empty for those states, going by the DOM a unit test renders. In a browser it is not, so `galaxy_ui_driver`'s `admin_toolshed_uninstall` helper, which that debrief calls unable to succeed, may work after all. Not checked.
