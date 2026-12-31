# Second re-scope review

The review of the branch at `9f7d5c7a094`, covering what changed since the first re-scope review, found nothing blocking: three low-severity points and two nits. Two are fixed, and three are left as they are.

Acted on:
- **Tooltip clearing in `upload_screenshot_when_startable`.** `clear_tooltips()` hovered the middle of `#center`, which is the upload view itself and lands on a staged row once there are about five. The helper now hovers the method name in the view's fixed header, through a new `upload_activity.method_heading` target. `hover_away()`, the reviewer's suggestion, can land on another row's option checkbox here.
- **`progress_error`** is the `upload-file-error` test id alone, without the `.upload-progress-view` prefix.

Not acted on:
- **The helper's one-second `UX_RENDER` sleep now runs in nine tests.** It was moved from an existing test helper, not added. Replacing it with a state wait on the Start button's transition is possible and is left as a decision.
- **A select that never enables fails like a missing row.** The timeout prints the selector, and the old code failed later with a less useful message.
- **`is_row_option_checked` is public on `BaseUploadContext`**, including for contexts with no option rows, where it times out like `set_deferred`.

## Details

Checked and fine, by reading:
- The deferred remote-file test is sound and at the right layer; it is the first test through the remote context's uploaded-hid path.
- `UrlUploadContext` mirrors `urlUploadOptionVisibility`, whose only users are the paste-links and remote-files tables. No context that offers Deferred is missed.
- `_toggle_checkbox` behaves as the two blocks it replaced.
- `_archive_non_current_history` through the API is equivalent for both tests: creating a history over the API doesn't make it current for a registered user.
- `:not(.multiselect--disabled)` matches how `SingleItemSelector.vue` renders its disabled state.
- No navigation target was removed or renamed since the first re-scope review.
- Each of the twenty commits uses only what it or an earlier commit introduces.

Not checkable by reading: runtime behavior and the Selenium backend.
