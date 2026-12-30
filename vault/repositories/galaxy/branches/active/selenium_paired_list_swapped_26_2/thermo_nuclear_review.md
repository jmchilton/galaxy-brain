Run via claude-fable-5-2.
No blocker. I acted on findings 1, 2, 4 and 5: the test file has one parameterized upload helper, `_upload_and_select_pasted(*names)`, in place of two near-copies and two inline uploads (`test_build_list_of_lists` keeps its own, because `dev` changes the line next to it and the merge forward would conflict); the clip script is a module constant (in the new `lib/galaxy/selenium/clipping.py`, which the test challenge added with a unit test); the pass-through panel helper is inlined with a comment at each call; the failure message names the forward or reverse name.

Not acted on:

- Finding 3, teaching the Playwright driver's visible waits that a fully clipped element is not displayed. It is the right long-term home, but it changes visibility for the whole suite and needs a full Playwright run on `dev`. Recorded as a follow-up in the implementation debrief.

## Details

Static review of `origin/release_26.2...f287711456b` (three commits, four files). No browser, server or test run. No structural regression and no blocker. No file crosses 1000 lines because of the branch: `navigates_galaxy.py` (4054) and `upload_activity_helpers.py` (1089) were already past it.

Findings in priority order.

### 1. The upload helper is a copy of its sibling (worth doing here)

`lib/galaxy_test/selenium/test_collection_builders.py:285-293`. The third commit removes three copies of the paste-upload-select block by adding `_upload_and_select_unmatched_fastas`, which is line for line `_upload_and_select_sample_fastas` (277-283) with other names. The file still has three more inline copies (99-103, 182-187, 198-204). The helper also returns the names it just hard-coded, so an action doubles as a constant lookup.

Proposed: one helper that takes the names, and the names as a module constant.

```python
UNMATCHED_FASTA_NAMES = ("thisdoesnotmatch.fasta", "becausethenamesarentalike.fasta")  # auto-pairing won't match these

    def _upload_and_select_pasted(self, *names: str) -> None:
        """Paste one small file per name (hids 1, 2, ...) and select them all."""
        uploader = self.upload_context("paste-content")
        for name in names:
            uploader.stage_paste_content(f"content of {name}", {"name": name})
        uploader.start()
        self._wait_for_and_select(list(range(1, len(names) + 1)))
```

- Delete `_upload_and_select_unmatched_fastas`; the three hand-pairing tests call `self._upload_and_select_pasted(*UNMATCHED_FASTA_NAMES)`, and the swap test starts with `forward_name, reverse_name = UNMATCHED_FASTA_NAMES`.
- `_upload_and_select_sample_fastas` becomes `self._upload_and_select_pasted("sample1.fasta", "sample2.fasta")`, or its two callers (74, 86) call the new helper directly and it goes.
- The inline copies at 99-103, 182-187 and 198-204 become one line each. File contents are not asserted anywhere in the file, and `test_build_list_of_lists` already pastes the same content twice, so uniform content is safe.

### 2. The clip script is built from fifteen concatenated string literals inside a method (worth doing here)

`lib/galaxy/selenium/navigates_galaxy.py:3622-3639`. Every other multi-line script in `lib/galaxy/selenium/` is a module-level triple-quoted constant (`ARIA_DISABLED_SCRIPT` in `has_driver.py:65`, `HOVERED_ELEMENT_RECT_JS` in `has_playwright_driver.py:166`, `INSTALL_RECORDER_SCRIPT` in `clipboard.py:11`). Multi-line scripts with `return` already run through `execute_script` on both backends (the clipboard recorder).

Proposed: a module constant near the others at the top of `navigates_galaxy.py` (after line 93), and a three-line method.

```python
# Whether arguments[0] keeps any area once each ancestor with overflow hidden or clip has cropped it.
NOT_FULLY_CLIPPED_SCRIPT = """
const clips = (overflow) => overflow === "hidden" || overflow === "clip";
let { left, top, right, bottom } = arguments[0].getBoundingClientRect();
for (let ancestor = arguments[0].parentElement; ancestor; ancestor = ancestor.parentElement) {
    const style = getComputedStyle(ancestor);
    const box = ancestor.getBoundingClientRect();
    if (clips(style.overflowX)) {
        left = Math.max(left, box.left);
        right = Math.min(right, box.right);
    }
    if (clips(style.overflowY)) {
        top = Math.max(top, box.top);
        bottom = Math.min(bottom, box.bottom);
    }
}
return right > left && bottom > top;
"""
```

```python
    def assert_not_fully_clipped(self, element: WebElementProtocol, what: str) -> None:
        """(docstring unchanged)"""
        assert self.execute_script(NOT_FULLY_CLIPPED_SCRIPT, element), f"{what} is clipped out of view"
```

### 3. The clip check is in the wrong layer for the long run (not on this branch)

`assert_not_fully_clipped` exists because Playwright's visible and Selenium's displayed disagree. That is a driver difference, and the driver layer already closes one in the other direction: `ARIA_DISABLED_SCRIPT` teaches Selenium's clickable wait what Playwright's enabled check knows. The mirror image is to teach `HasPlaywrightDriver`'s visible waits and `PlaywrightElement.is_displayed` (`playwright_element.py:150`) that a fully clipped element is not displayed. Then no test has to remember to call an extra assertion, and this method and its call in `_assert_pair_in_row` are deleted.

That changes visibility for the whole suite, so it belongs on `dev` with a full Playwright run, not on a release-branch test fix. Until then `NavigatesGalaxy` is an acceptable home: the two drivers share no concrete base class, so a driver-level method would mean the protocol, the proxy and a mixin for one script. Worth a follow-up record.

### 4. `_close_upload_panel_to_fit_pair_names` is a pass-through (optional)

`test_collection_builders.py:295-301`. It only calls `upload_activity_close()`; its value is the docstring, shared by two call sites. One of the two, `test_build_paired_list_manual_matched`, reads no names: it closes the panel only for its screenshot, and the helper's name and docstring don't say that.

Either is fine; I lean to deleting the wrapper and stating each reason where it applies:

```python
        # the builder's grid fits its columns once, when it opens: with a side panel open a pair's names are clipped
        self.upload_activity_close()
```

in the swap test, and `self.upload_activity_close()  # so the screenshot shows the pair's names` in the manual-match test. Keeping the wrapper is defensible; this is not a blocker.

### 5. The failure message doesn't say which name (nit, take with 2)

`test_collection_builders.py:259-263`. Both names report as "a paired dataset's name".

```python
        names = []
        for which, name in (("forward", row.forward_name), ("reverse", row.reverse_name)):
            element = name.wait_for_visible()
            self.assert_not_fully_clipped(element, f"the pair's {which} dataset name")
            names.append(element.text)
```

### Checked and fine

- `upload_activity_close` (`upload_activity_helpers.py:1058-1063`): right mixin, states and checks its precondition, waits for the end state. It is the only close helper; nothing existing duplicates it.
- `upload_activity.panel` (`navigation.yml:1850`): matches the attribute `UploadPanel.vue:26` sets and follows the other `.activity-panel[data-description=…]` selectors.
- `assert_not_fully_clipped` and `assert_label_within_its_column` check different things (no visible area left versus running past a cell's right edge); merging them would add a mode flag. The second, and the inline overflow script in `test_upload_activity.py:222-227`, predate the branch. If finding 3 is taken up on `dev`, one home for geometry assertions could be settled then.
- `_assert_pair_in_row` keeps the retry decorator and reads `.text` from the element it just checked, so the check and the text come from the same node.
