Fix the tool panel going stale after a Tool Shed install or uninstall - the admin who installed a tool had to reload the page before they could find it.

| After Install, no page reload | After Uninstall, no page reload |
| --- | --- |
| ![The tool panel finds the newly installed tool and its form opens](screenshots/admin_toolshed_tool_in_panel.png) | ![The tool panel answers "No results found" for the uninstalled tool](screenshots/admin_toolshed_tool_gone_from_panel.png) |

Both are from `test_admin_toolshed`, which now searches the tool panel after the install and again after the uninstall. The install itself always worked; only the panel was stale. The client keeps its tools, panel sections and search results for the whole page session, so once it has loaded them the panel goes on answering from what it had before the install. After an uninstall it keeps offering a tool that no longer exists.

***This is client-side only: it refreshes the browser tab that made the install or uninstall request. Every other open session, including other users' and the admin's other tabs, still needs a page reload, as do installs through the API or ephemeris.***

***No server or API change, and nothing is pushed to other sessions.***

***In CI the unit tests guard this. `test_admin_toolshed` is `@flakey`, so a failure there shows as a skip; it was run by hand under Playwright and Selenium.***

## What reloads when

Two things make the tool store forget its cached tools, tags, searches and panel sections:

- **The install or uninstall request being answered.** Galaxy does the work inside that request, so its answer is the moment the toolbox changed in the process that handled it. This holds wherever the admin is in the app by then, also after closing the repository's details.
- **The open repository details seeing a revision reach Installed or Uninstalled.** This is the fallback for a request that fails or hangs while Galaxy carries on working. It only works while the details are open.

Once the store has forgotten them:

- **An open tool panel reloads at once.** It shows "Loading Toolbox" for a moment and a search typed into it is cleared. A closed one loads fresh when next opened.
- **The install dialog's Target Section list** is fetched again while the details are open, so a section the last install created is offered for the next one.
- **The command palette** loads the tools again when next opened, so its recent tools keep their names.

Not covered in the requesting tab:

- A request that was cut off after the repository's details were closed still needs a page reload.
- An open interactive tools panel keeps its list until it is reopened.

<details><summary>The rest of the install and uninstall flow, from the same test run</summary>

| Step | Screenshot |
| --- | --- |
| Search results for the test repository | ![Search results](screenshots/admin_toolshed_search.png) |
| The repository's two revisions, nothing installed | ![Repository details](screenshots/admin_toolshed_repo_details.png) |
| The install dialog, with a new target section typed in | ![Install dialog](screenshots/admin_toolshed_repo_install_settings.png) |
| The older revision installed, offering Uninstall | ![Installed revision](screenshots/admin_toolshed_repo_installed_revision.png) |
| Installed Only, with the "Newer version available!" badge | ![Installed Only](screenshots/admin_toolshed_repo_installed.png) |
| The installed repository's revisions under Installed Only | ![Installed repository's revisions](screenshots/admin_toolshed_installed_only.png) |
| Both revisions offer Install again after the uninstall | ![Uninstalled](screenshots/admin_toolshed_repo_uninstalled.png) |

The action buttons are cut off at the right edge of the revisions table on `release_26.2` too; this PR does not touch that markup.

</details>

<details><summary>Implementation</summary>

- **`toolStore.invalidate()`** empties the store's caches. A request that was already out when it ran is sent again, so an answer from before the toolbox changed is never cached.
- **`ToolPanel.vue`** loads its tools again when the store drops them under it. Without this an open panel would sit on "Loading Toolbox".
- **`CommandPalette.vue`** fills the store again on its next open. It used to do that once per page session.
- **`RepositoryDetails/Index.vue`** calls `invalidate()` from the two triggers above. Its three request handlers (Install, Uninstall, Reset) repeated the same try/catch and now share one function.

Two leading commits fix things that are wrong on `release_26.2` without this feature: a closed repository details row went back to polling every two seconds after a tab switch, and the install dialog threw if it was opened before the panel sections had loaded.

`test_admin_toolshed` also moves off raw finders and fixed sleeps onto `navigation.yml` components and waits.

</details>

<details><summary>Tests</summary>

- **Browser:** `test_admin_toolshed` passed on this branch under Playwright and under Selenium, with `GALAXY_TEST_SKIP_FLAKEY_TESTS_ON_ERROR` unset so a failure could not turn into a skip. Those runs were on `543629be80a`, the commit before the command palette fix, which touches only the palette.
- **It fails without the fix.** With nothing refreshing the tool store, which is how `release_26.2` behaves, the test fails opening the installed tool from the panel. With only installs refreshing it, the test fails waiting for "No results found" after the uninstall.
- **Unit:** the Tool Shed components, the tool store, the tool panel and the command palette. They cover closing the repository's details before the installation finishes, which the browser test cannot reach: the test repository installs in a few seconds.

`test_admin_toolshed` is still `@flakey`, so in CI a failure of it is reported as a skip. The runs above are what vouch for the browser test; the unit tests run in CI as usual.

</details>

## Risks

Risks are minimal - this change doesn't lock Galaxy into particular difficult to change choices (a two-way door).

<details><summary>Risk Details</summary>

- After a successful install, uninstall or reset the client fetches the panel sections again if the repository's details are open, and all tools when a tool panel is open or next needs them. That is at most one extra round of the requests a page load makes.
- **With several web processes the refresh can be answered too early.** The process that handled the install has the new toolbox when it answers; the others reload a moment later. A refresh answered by one of those would cache the old tools again, and a page reload is needed as before. This is from reading the server code and was not reproduced.
- An open tool panel can reload twice for one install, when the details see the final status before the request is answered.
- The browser test depends on the main Tool Shed and is `@flakey`, so in CI only the unit tests guard the fix.

</details>

<details><summary>Risk Review Advice</summary>

Look at `fetchCurrent` and `allToolsDropped` in `toolStore.ts`: they decide when a request's answer is too old to keep, and every tool panel in the client reads from that store. `dev`'s store has since grown `allToolsLoaded` and missing-tool tracking, so the forward merge needs `invalidate()` to reset those too.

</details>

## Context

Alternative kept on 🌿[toolshed_install_tool_panel_26_2_alt_original_scope](https://github.com/jmchilton/galaxy/tree/toolshed_install_tool_panel_26_2_alt_original_scope) - it refreshes only when the open repository details see the status change, so nothing happens if they are closed before the installation finishes. Developed with [John's Galaxy Brain Branch Factory](https://galaxy-brain.jmchilton.net/factory/galaxy-branches/).

## Human Review

(PUBLISHING_AGENT: Please include the contents of BRANCH_DIRECTORY/human_review.md before publishing this. If that file doesn't exist please double check that this PR should be published - if user confirms yes publish without this section.)

## Agentic Checks

### ✅ [Scope Evaluation](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/GX_PROCESS_SCOPE_EVALUATION.md)

<details><summary>Expand, modestly: also refresh when the install or uninstall request is answered.</summary>

The first version refreshed only while the repository's details were open. Galaxy installs inside the request, so the request the page already awaits ends at the right moment wherever the admin has gone. That expansion was approved and is `543629be80a`. A store tracking running installs and a server-pushed refresh were considered and left out.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/toolshed_install_tool_panel_26_2/scope_evaluation/). Run via claude-fable-5-2 at high effort.

</details>

### ✅ [Cursor's Thermo Nuclear Review](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/prompts/thermo-nuclear-code-quality-review.md)

<details><summary>The design holds: one <code>invalidate()</code> that extends the store's "fetch when not cached" model.</summary>

Two defects were found and fixed: a type error the client type check would have rejected, and a tool panel that could list a single tool after an install. The trigger also moved out of the status loop. It covers the first eight commits; the last was reviewed separately.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/toolshed_install_tool_panel_26_2/thermo_nuclear_review/). Run via claude-fable-5-2 at high effort.

</details>

### ✅ [John's Galaxy Test Challenges](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/GX_PROCESS_CHALLENGE_TESTS.md)

<details><summary>Unit tests were added for the trigger, and they found a bug in the install dialog.</summary>

Until then the browser test was the only test of the component change. The new tests showed the install dialog listing the old panel sections after an install, which is fixed. The store test was rewritten after removing one line of `invalidate()` at a time showed it missed the panel sections and the tags.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/toolshed_install_tool_panel_26_2/test_challenges_debrief/). Run via claude-fable-5-2 at high effort.

</details>

### ✅ [N.O.T. M.A.R.I.U.S. Performance Challenges](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/GX_PROCESS_CHALLENGE_PERFORMANCE.md)

<details><summary>No SQL, ORM or API changes; the only cost is client requests, once per install or uninstall.</summary>

Two problems were found and fixed: an open tool panel left on "Loading Toolbox", and closed repository details going back to polling every two seconds. A request-count test pins one refresh per change. Payload sizes on a real server were not measured.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/toolshed_install_tool_panel_26_2/performance_challenges_debrief/). Run via claude-fable-5-2 at high effort.

</details>

### ✅ Second Frontier Model Review

<details><summary>Five findings: three fixed, one refuted against the server code, one answered by the scope expansion.</summary>

Fixed: a request sent before `invalidate()` could cache its stale answer, and the test's Install and Uninstall selectors counted buttons where they meant revisions. The finding left open, that nothing refreshed once the details were closed, is what `543629be80a` addresses. It ran no tests.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/toolshed_install_tool_panel_26_2/codex_review/). Run via gpt-6.3-astra at none effort.

</details>

### ✅ [Refactoring of base branch](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/GX_PROCESS_REFACTOR_BASELINE.md)

<details><summary>Baseline tests, two fixes and two test refactors stand on the base ahead of the feature.</summary>

Fifteen commits were rebuilt as eight with an identical final tree: one baseline-tests commit, the polling and install-dialog fixes, the two browser test refactors, then the fix as store, tool panel and Tool Shed trigger. The scope expansion and the command palette fix are two more commits on top.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/toolshed_install_tool_panel_26_2/baseline_refactor/). Run via claude-fable-5-2 at high effort.

</details>

### ✅ [John's Agentic Checklist](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/gx_pr_checklists/GENERAL.md)

<details><summary>All six items pass.</summary>

- [x] What does the user see when it fails? A red alert with the server's message, in the repository details or the tool panel; nothing if the details were closed or only the command palette fails.

  <details>

  Read from the code, not reproduced in a browser. Paths are under `client/src/`.

  - **Install, uninstall or reset request fails, details open:** the alert replaces the revision table and the install dialog until the details are closed and reopened (`components/Toolshed/RepositoryDetails/Index.vue:157,254-257`; `error` is never cleared). A proxy timeout without a Galaxy message reads "Galaxy took too long to respond (504)". Polling carries on behind the alert, so the tools still refresh if the work finishes. The alert itself is unchanged by this branch.
  - **The same request fails after the details were closed:** nothing is shown and the tools are not refreshed. A page reload is needed if the work finished anyway.
  - **The request succeeds but the revision ends in Error:** no message; the row offers Reset (`InstallationActions.vue`).
  - **An open tool panel fails to reload:** the panel shows the error in place of the toolbox (`components/Panels/ToolPanel.vue:81,135-139`). It does not retry by itself; reopening the panel does.
  - **The panel sections fail to reload for the install dialog:** no message. `refreshTools()` does not await or catch `fetchToolSections()` (`Index.vue:137`), so the dialog suggests no sections. A section name can still be typed.
  - **The command palette fails to reload its tools:** no message. It lists no recent tools and tries again the next time it is opened (`components/CommandPalette/CommandPalette.vue:496-499`). A tool search that fails shows no tools, also without a message.

  </details>
- [x] Is the diff free of unrelated or stale generated changes? Yes!
- [x] Are unit tests not just testing the literal implementation? Yes. They change the toolbox and check which tools, sections and requests result; the command palette test is the narrowest.

  <details>

  - `RepositoryDetails/Index.test.ts` mounts the page with the real tool store and clicks Install and Uninstall. Only HTTP is faked. It covers closing the details early, a failed request, an unanswered request and a dependency finishing late.
  - `toolStore.test.ts` checks what the store returns after `invalidate()`, including an answer that was already on its way and a single tool fetched first. It never reads the internal counter or flag.
  - `ToolPanel.test.ts` calls `invalidate()` directly, then checks that the toolbox is shown again.
  - `CommandPalette.test.ts` empties the store's tools and checks that the next open asks for them again. Store actions are stubbed there, as in the rest of that file, so it sets `rawToolsById` by hand and counts `fetchTools` calls. It does not check that recent tools are listed again.
  - Request counts are asserted where the number of requests is the behaviour: no second refresh, and no polling after close.

  </details>
- [x] Are baseline tests in their own leading commits (if applicable)? Yes: `53a37360799` for the details page, and `ddb6083d836` and `88431d56487` for the browser test.

  <details>

  All three come before the tool store and refresh commits. The browser test pair follows two small fixes (`44734c3a823`, `2c13604f99a`), each of which carries its own test.

  </details>
- [x] Are the comments free of excess archeology? Yes.
- [x] If comments contain some description of previous implementation, bugs, etc.. - what purpose do they serve? N/A

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/toolshed_install_tool_panel_26_2/pr_checklist/). Run via Claude Opus 5.6 at high effort.

</details>

## How to test the changes?

- [x] I've included appropriate [automated tests](https://docs.galaxyproject.org/en/latest/dev/writing_tests.html).
- [x] Instructions for manual testing are as follows:

<details><summary>Manual testing</summary>

1. As an admin, open the Tools panel, then Admin > Install and Uninstall.
2. Search for `a_selenium_test_repo` (owner `devteam`), open it and install a revision into a new section.
3. Without reloading, search the tool panel for "does nothing": the tool is listed and opens.
4. Uninstall the revision. Without reloading, the same search answers "No results found".

</details>

## License

- [x] I agree to license these and all my past contributions to the core galaxy codebase under the [MIT license](https://opensource.org/licenses/MIT).
