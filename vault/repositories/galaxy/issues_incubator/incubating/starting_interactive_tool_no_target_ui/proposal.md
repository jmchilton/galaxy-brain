# Opening an interactive tool that is still starting gives a blank tab or an error

While an interactive tool is starting, View on its dataset opens a blank browser tab, and the tool's page in Galaxy shows a red error.

| The tool is | View (eye icon) on its dataset | The tool's page in Galaxy |
| --- | --- | --- |
| Starting | ❌ blank tab | ❌ red error: "No URL available for this interactive tool." |
| Running | ✅ the tool, in a new tab | ✅ the tool |
| Stopped while its page is open | – | ❌ red error: "No URL available for this interactive tool." |
| Stopped before its page is opened | – | ✅ red error: "Interactive tool not found. It may have been stopped or expired." |

✅ right result, ❌ wrong result, – not affected (once a tool stops, View opens the dataset as usual).

Users are likely to click during this wait, and #12440 reports that many expect the eye icon to open a running tool. Both results look like the launch failed when nothing is wrong. The blank tab never turns into the tool. The page does, without a reload, but its error gives no reason to wait.

**To reproduce**, with `interactivetools_enable: true`:

1. Run an interactive tool. While the Interactive Tools panel lists it as "Starting...", click View on its output dataset. A blank tab opens.
2. Click the tool's name in the panel. The page shows the red error until the tool is ready.
3. With the tool running and its page open, stop it from the panel. The tool is replaced by the same red error, not by the message that it may have been stopped.

**Expected:** while a tool is starting, neither place opens a blank tab or reports an error, and the user can tell that the tool is starting. When it stops, its open page says so.

<details><summary>Why it happens</summary>

Galaxy lists a tool's entry point before the tool has an address, so its `target` is empty while it starts.

- `onDisplay` in `ContentItem.vue` calls `window.open(target, "_blank")` for any dataset with an entry point, without checking that there is a `target`.
- `InteractiveToolFrame.vue` shows "No URL available" whenever there is no `target`. It only checks whether the tool exists when the page is first opened, so a tool that stops later gets that message too.

</details>

<details><summary>What was checked, and on which version</summary>

- **In a browser** (steps 1 and 2), on `dev` at `16190f537e1`, with a test tool that runs without a container: View on a starting tool's dataset asked for a new tab with no address, and the starting tool's page showed the error.
- **In component tests**, on `dev` at `83f14d24a3d`: every ❌ in the table, and each message on the tool's page. Step 3 was only checked this way, by removing the tool from the list while its page was open.
- `release_25.0` through `release_26.2` have the same logic in both files. They weren't run.

</details>

## Context

Bug discovered while working on 🌿 [selenium_interactive_tool_tests](https://github.com/jmchilton/galaxy/tree/selenium_interactive_tool_tests), which adds browser tests for interactive tools. Bug related to 🎯 #21320, which asks for a startup and failure page in place of the proxy's "Proxy target missing" error at the tool's own address; this issue is about Galaxy's interface before it has that address.

## Proposed Approach

Treat "starting" as its own state in both places. Disable View until the tool is ready, with a tooltip saying why. The card shown after launching a tool already does this for its open buttons when the tool has several, and says it is waiting when there is one. On the tool's page, show a loading message while the tool is starting and the existing "not found" message whenever the tool is gone.

## Alternative Approaches

View could open the tool's page in Galaxy, which would wait and then show the tool, or it could open the dataset's details, as it does while the job is queued. Disabling it is simpler and tells the user that the tool is not ready yet.

<details><summary>Alternatives In Detail</summary>

### Alternative: View opens the tool's page in Galaxy while it starts

The user would get the tool as soon as it is ready. But a tool that refuses to load in a frame wouldn't show there, and View would open in Galaxy or in a new tab depending on when it was clicked.

### Alternative: View opens the dataset's details while the tool starts

This is what View does before the job starts, and the details page has the job's information. But the same button would switch from details to the tool with no sign of when.

</details>
