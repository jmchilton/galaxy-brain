Run via Claude Opus 5.6 at high effort.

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
