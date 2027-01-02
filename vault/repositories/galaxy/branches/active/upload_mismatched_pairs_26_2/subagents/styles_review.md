# Review of the styles commit

Run via Opus 5.6 at medium effort, on `52b756fb74f`.

Read from the code and the branch's screenshots only. Nothing was run. Pixel numbers are estimates unless marked as measured.

**Followed up in a browser** with Playwright, in all five methods, with and without a collection, 1000, 800, 650 and 600 pixels high. The same page was also measured with the old styles.

- **1000 pixels high:** no difference in any method or setting.
- **Finding 1 is right, and stays.** With local files and no collection, the list scrolls from about 665 pixels down, and **Add More Files** and **Clear All** need scrolling at 600. But with the old styles, the table had only 90 pixels there, which is its header and a bit of one row.
- **Finding 2 is right, and fixed** in `fcfffcbef88`: the table now comes back into sight with the new row.
- **Finding 3 is right.** The comment now says "the first rows". The look of the table isn't changed.
- **Finding 4** isn't done.
- **Type menu:** in a low window it opens upwards, and the edge of the table cuts it off. This is older, and still so.
- **The dialog of the history** ("You can load your own data"): no difference at any height.

**Verdict:** the commit does what it says on the upload page, and nothing here must block it. Findings 1 and 2 deserve a look in a browser first.

## Findings

1. **Small: a laptop-sized window can get a second scrollbar with the collection switch off.** The 12rem always applies, not only when the settings are open. In `LocalFileUpload`, the header, the table, the closed settings and the buttons need about 360px, and the page leaves about the window's height minus 320px (480px at 800, measured). So below roughly 680px, the list scrolls and **Add More Files** / **Clear All** start to slip out of sight. Before, the table shrank and the buttons stayed. The other four methods have no drop zone padding, so their limit is about 50px lower. The **Start** button is outside the list and stays in sight. If this looks bad, apply the 12rem only while the settings are open. Otherwise accept it: a table with room for one row isn't much better.

2. **Small: in `PasteContentUpload`, a new row can appear out of sight.** `scrollToBottom()` scrolls only the table. In a low window with the settings open, **Add Another Dataset** is at the end of the list that now scrolls, so the table may be above the visible part when it's clicked. This is no regression, since the button was cut off before. `tableContainerRef.value.scrollIntoView({ block: "nearest" })` would fix it. An open row also has a text area six lines high, so 12rem doesn't show the header and two open rows there.

3. **Small: "the header and two rows" isn't true for `RemoteFilesUpload`.** Its table passes `table-class="table-sm file-table"` and not `compact`. `GTable`'s own 0.75rem cell padding is more specific than Bootstrap's `table-sm`, so rows are about 65px and the header about 90px. 12rem then shows the header and one row and a bit. Adding `compact`, as the other four do, would fix it and make the tables alike, but it changes how that table looks. Otherwise, the comment could say "a few rows".

4. **Nit: the same change is made in five places.** The five list blocks (`.file-list`, `.paste-list`, `.url-list`, `.dataset-list`) have the same declarations. An `upload-list` mixin beside `upload-list-header` and `upload-list-actions` would keep the scrolling list and the table's minimum height together, as each needs the other. It can wait.

## To check in a browser

- Collection switch off, `LocalFileUpload`, window 1366 x 650: is there a second scrollbar, and are the two buttons reachable? (1)
- `PasteContentUpload`, window about 700 high, list of pairs with some content: scroll down, click **Add Another Dataset**. Is the new row visible? (2)
- `RemoteFilesUpload`, low window, settings open: how many rows show? (3)
- Low window: open the **Type** menu in the second row. If there's under 300px below it, vue-multiselect opens it upwards, and the table's edge may cut off its top. The commit didn't cause this, but the 12rem table is where people will meet it.

## Checked, no finding

- **`UploadMethodView`:** the heights are definite down to the list, so the list scrolls and the wrapper around it doesn't. `low_window_after.png` shows this, with the table at 192px and two whole rows (measured).
- **`UploadMethodViewInline` and `UploadMethodModal`:** no caller allows collections there, so the settings never show. Only the 12rem applies. Both have a minimum height of 500px, which leaves enough room, so no second scrollbar is expected. In the workflow form and the collection builder, the height follows the content.
- **Settings:** they don't shrink, because nothing gives them a smaller minimum. The list has to scroll, as the commit does.
- **Sideways:** `overflow: hidden auto` is right. Plain `auto` could add a sideways scrollbar, because the settings' `.row` has negative margins wider than the padding around it. Sideways clipping is as before, and wide tables still scroll in their own container.
- **Sticky header:** it sticks to the table's container, as before.
- **Drag overlay:** it belongs to the drop zone, outside the scrolling list, so it still covers the visible area.
- **Collection Type:** a native select, so it can't be cut off.
- **Focus outlines:** the list clipped at the same edges before.
- **Other `scrollToBottom()` calls:** in links, remote files and library, they run when the list has just appeared, so it's at the top and the table is in sight. `LocalFileUpload` has no such code.
- **Other users of the mixin:** none besides the five methods. The three header components import the file but don't use this mixin. The file browsers in remote files and library have their own rule and no settings below them, so they don't need the change.
- **`ExploreZipUpload`:** no fixed height, so the page's wrapper scrolls it. No need.
- **`CompositeFileUpload`:** no collection settings, and its slots already scroll. Its top panel doesn't shrink, so a very low and narrow window could squeeze the slots, but that's a separate, older matter.
