# Text typed into a new report is lost when Galaxy loads the report again

Found by the `field_guides` agent while replaying the Galaxy Field Guides tutorial `notebook-to-workflow`. Not reviewed. John asked for this to be written up as an issue. Same text, shorter: section 44 of [galaxy-findings.md](https://github.com/jmchilton/galaxy-field-guides/blob/main/docs/galaxy-findings.md).

## What happens

1. Open a finished workflow run, then **Report** > **Edit** > **Create Report**.
2. Type in the text editor as soon as the report's text appears.
3. If the server answers slowly, the stored report replaces what was typed.

There is no message. **Save** is disabled ("There are no changes to save to this invocation report"), so nothing hints that text was lost.

Expected: the typed text stays, or the editor can't be typed in until loading is over.

## Evidence

Seen by accident first: a desktop replay (1400 x 1000) on a busy machine typed its text, and then waited two minutes for a **Save** button that stayed disabled. The screenshot showed the report's original text.

Then on purpose, in a normal desktop window, by holding back one of the two `GET /api/pages/{id}` requests for 3 seconds (Playwright `page.route`) and typing as soon as the editor appeared:

| Held back | Text there after 0.3 s | Text there 5 to 6 s later |
| --- | --- | --- |
| nothing | yes | yes |
| first GET | yes | **no** |
| second GET | yes | **no** |

Without a delay, the GETs start about 0.1 s apart and both finish within about 0.2 s (one timing: 1917-1971 ms and 2012-2105 ms). So on a fast server the window is small. How often people hit it is unknown: we saw it unprovoked once, in a script, which types faster than a person.

After our script was changed to wait until no such GET was open, the text survived both delays.

## Where it was run

- Reproduced on `dev` + [#25498](https://github.com/galaxyproject/galaxy/pull/25498) at `1ba3d60718f` (base `45e37b0e79c1`). That PR is unrelated: it only changes layout, and the window was wider than its 768 px limit. It does touch `PageEditorView.vue` (3 lines); it doesn't touch `pageEditorStore.ts`.
- **Not run** on plain `dev` or on 26.2. `loadPageById` is byte-identical in `release_26.2` at `fe84c387a65`, and `PageEditorView.vue` calls `store.loadPage` in the same two places there.

## Code

- `client/src/stores/pageEditorStore.ts`, `loadPageById`: assigns `currentContent.value = editorContent` for every answer, without checking whether the text changed since the request.
- `client/src/stores/pageEditorStore.ts`, `createPage`: already puts the new page's content in the store. The load that follows fetches it again.
- `client/src/components/PageEditor/PageEditorView.vue`: `onMounted` calls `store.loadPage(props.pageId)`, and a watcher on `props.pageId` calls it again.

**Not traced:** which two callers make the two GETs (`HistoryPageView.vue` also calls `loadPageById`, in `onMounted` and in watchers). To check when preparing. Also to check: whether opening an *existing* notebook or report loses text the same way, since it goes through the same function. We only tried a newly created report.

## Ideas, not decisions

Load once (`createPage` already has the content); or ignore an answer when the text has changed since the request; or keep the editor read-only while a load is open. A unit test of the store with a delayed answer would cover it.

## Duplicate search

`gh search issues --repo galaxyproject/galaxy --include-prs` for "page editor overwritten", "loadPage report editor lost text" and "invocation report create report loaded twice" gave nothing. That is a thin search; please do a proper one.

<details><summary>How the request was held back (Playwright, Python)</summary>

```python
seen = []

def hold(route):
    if route.request.method == "GET":
        seen.append(1)
        if len(seen) == nth:  # 1 or 2
            page.wait_for_timeout(3000)
    route.continue_()

page.route(re.compile(r"/api/pages/[0-9a-f]+(\?.*)?$"), hold)
# On /workflows/invocations/<id>/report: click Edit, click "Create Report", wait for the textarea
old = textarea.input_value()
textarea.fill(old + "\nTYPED EARLY\n")
page.wait_for_timeout(5000)
print("TYPED EARLY" in textarea.input_value())  # False
```

</details>
