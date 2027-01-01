Run via Opus 5.6 (`claude-opus-5-6`); effort not known.

Three small refactorings of `lib/galaxy/tools/data_fetch.py` were split out of the fixes and now come before them.

The branch went from `09ffe8347c0` to `f8d16f2fbf8` with an identical tree. The ten commits picked from `dev` are untouched. The refactorings come after them, because one of the picks (`bc1b7cb0ae6`) edits the same lines and would have had to change otherwise.

## Refactoring commits

1. `4564558d2ef` **Collect a fetched item's checksums in a helper.** Adds `_item_hashes`, holding the code that was inline in `_resolve_item_with_primary`. It still knows only the old key spellings.
2. `8841435a50d` **Give `_has_src_to_path` a single return.** Removes the early return for file sources that prefer links. Archive checksums are still only checked for downloaded URLs.
3. `cf2517d70fa` **Set a checksum error on the fetched element directly**, not by writing it into the request's item and copying it back.

Then the failing API tests (`51c02c1238f`) and the three fixes, in the same order as before. "Check every checksum" is now just the change in behavior: the check moves out of the URL branch, uses the helper, and reads both spellings. The last sentence of its message changed to match.

## Left in the fixes

- **`_has_src_to_name`**: naming pasted items and not raising on a missing URL or path both change results, and what remains is too small for its own commit.
- **`_element_errors`**: collecting errors from the resolved elements counts checksum failures, which is the fix.

## Checks

- After each new or changed commit: 18 tests in `test_data_fetch.py` pass, and ruff, black and mypy are clean.
- A throwaway script ran 63 requests (checksums of each kind, archives, linked files, deferred and failed elements, extra files) through `data_fetch.py` before the refactorings and after each one. The results are the same, apart from the order of JSON keys and random temporary directory names.
- Commit 1 reads `hash_dict["hash_function"]` where the base used `.get`. It only matters for a hash without that key, which the API refuses.
- No API tests were run, so the new ones weren't seen failing at their new place in the history. In the script, a wrong checksum was still accepted there, and each fix changed it as described.

The checksum fix also makes `"hashes": null` on an item work. Before, it failed that element. This isn't in its commit message.
