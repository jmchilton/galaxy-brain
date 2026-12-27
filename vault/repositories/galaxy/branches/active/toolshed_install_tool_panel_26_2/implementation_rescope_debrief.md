# Re-scope debrief: toolshed_install_tool_panel_26_2

John approved the expansion the scope evaluation recommended (by voice on 2026-12-27, relayed by gx_standing), with the condition that it stay small and client-side. It is one commit, `543629be80a`, in `RepositoryDetails/Index.vue` and its unit test: 48 lines added and 42 removed in the component.

The branch as it was before is kept as `toolshed_install_tool_panel_26_2_alt_original_scope` ([alts/original_scope.md](alts/original_scope.md)).

## What changed

- **The answer to an install or uninstall request refreshes the tools.** Galaxy does the work inside that request, so its answer is the moment the toolbox changed. The request is not tied to the details row, so this works after the row is collapsed, another search is run, Installed Only is chosen or the admin has gone elsewhere in the app. It also covers dependency repositories, which the request waits for.
- **The status trigger is unchanged.** It still refreshes when the open details row sees a revision reach Installed or Uninstalled. That covers a request that fails or hangs while Galaxy works on.
- **One refresh in the usual case.** Right after a successful answer the details read the status once, and that read is not counted as a change. Without it the next poll would refresh a second time.
- **The three request handlers became one.** Install, Uninstall and Reset each repeated the same try/catch; they now share `requestToolboxChange`.
- **No tracker store, no server change.** `Monitor.vue`'s uninstall call is untouched: by reading, its button never reaches that handler.

## What it does not do

- **A request cut off after the details were closed is still missed.** Nothing is watching the status by then. A page reload fixes it, as before the branch.
- **An open tool panel can reload twice** when a poll sees the final status before the request is answered. With dependency repositories the second reload is the one that picks them up.
- **Any successful answer refreshes**, including Reset of a failed installation and an install that reports nothing new.

## Re-hardening

John asked for what changed to be re-hardened, not the whole branch, so the earlier debriefs stay in place and still apply to the first eight commits.

- **Review:** a review subagent and Codex each read the first version of the commit. Both found the same flaw in how it avoided the second refresh, and the mechanism was replaced with a simpler one. See [subagents/rescope_review.md](subagents/rescope_review.md).
- **Unit tests:** `Index.test.ts` went from 8 to 14 tests. The fake Galaxy now holds the install and uninstall requests until the test finishes the work, as the server does. Five mutations of the new code each fail at least one test.
- **Browser test:** see the implementation debrief. It needed no change for the re-scope; two screenshots were added.
- **Not redone:** the test challenge, performance challenge, quality review and scope evaluation. The scope question is settled by John's decision.
