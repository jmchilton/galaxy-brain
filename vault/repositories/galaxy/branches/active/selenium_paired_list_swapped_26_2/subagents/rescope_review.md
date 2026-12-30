# Normal review after the re-scope

Run via claude-fable-5-2. Static review of the three commits at `adaab1820d7`.

No blocking problem. I acted on the two main findings and the naming one: the clip check now matches what Selenium hides, and only the tests that need names close the Upload panel.

Not acted on:

- Clipping cases the check still misses (shadow DOM, iframes, `clip-path`, the viewport, ancestors without a box): none applies to the caller, and the docstring now limits the claim to an ancestor's `overflow: hidden` or `clip`.
- A return annotation and a typed `row` for `_assert_pair_in_row`: both predate the branch.

## Details

1. `assert_not_clipped` was stricter than Selenium. It clipped against every ancestor with non-`visible` overflow, so an element merely scrolled out of an `auto` or `scroll` container failed, while Selenium still counts that as displayed. Its docstring said the two agreed. **Fixed:** it now clips only against `hidden` and `clip`, per axis.
2. The hand-pairing clicks were no longer exercised in the narrow default layout: after the re-scope all three hand-pairing tests closed the panel. `test_build_paired_list_show_original` reads no names and takes no screenshot. **Fixed:** it builds with the panel open again.
3. `_upload_and_select_unmatched_fastas` hid its side effect: unlike its sibling it closed the panel. **Fixed:** it only uploads, selects and returns the names; `_close_upload_panel_to_fit_pair_names` is a separate step that carries the explanation.
4. JavaScript edge cases. A positioned element can escape an `overflow: hidden` ancestor and would be reported clipped: the docstring now says the element is assumed to be in normal flow. `overflow-x: clip` with `overflow-y: visible` is handled by the per-axis change.
5. Name: `assert_not_clipped` passes with one visible pixel. **Renamed** `assert_not_fully_clipped`.

Checked and fine:

- Passing an element to `execute_script` works on both backends, as in `assert_label_within_its_column`.
- `.text` after `wait_for_visible` is what `wait_for_text` did.
- `retry_assertion_during_transitions` retries the new assertion 11 times at 0.1 s, then raises its message unmasked. Selenium's timeout is not retried, as before.
- `NavigatesGalaxy` is a reasonable home; nothing on `dev` duplicates the check.
- `git merge-tree origin/dev HEAD` is clean.
- Commit order (fix, guard, refactor) is sensible; commit 1 equals the alt branch.
