# Alt: original scope

Branch `toolshed_install_tool_panel_26_2_alt_original_scope`, on the `jmchilton` fork at `664a104d4e6`. The working branch is at `543629be80a`.

It is the branch as hardened on 2026-12-27, before the re-scope: 8 commits on `release_26.2`. The tool panel is refreshed only when the repository's details row sees a revision reach Installed or Uninstalled, so nothing happens if the row is closed before the installation finishes.

The working branch adds one commit on top that also refreshes when the install or uninstall request is answered. John approved that on 2026-12-27.

Use this alt only if that commit has to be dropped. `test_admin_toolshed` passed on it under Playwright on 2026-12-27 (run by gx_standing).
