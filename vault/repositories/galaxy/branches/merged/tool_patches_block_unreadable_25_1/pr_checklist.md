Run via claude-sonnet at medium effort.

- [x] What does the user see when it fails? A blocked tool is not listed and running it says "Tool not found."; admins get the file, collection and what to do in the log and error log; an unreadable collection stops startup with the path and the fix.

<details><summary>Evidence and rough edges</summary>

- Collection: `load_tool_patch_database` raises `CollectionError("tool patches: can't read collection <path>: <reason>. Fix it or remove it from tool_patch_paths.")`, and `app.py` does not catch it.
- Tool: `UnreadableToolPatchError` names the tool key, patch file and collection, and says to update the collection or upgrade Galaxy, then restart. The toolbox and data managers log it without a stack trace, and single-tool reload returns it to the admin.
- Rough edge: in the error log its phase reads "Tool XML parsing" (`get_expanded_tool_source` in `tools/__init__.py`).
- Rough edge (from reading, not run): at startup `load_data_managers` retries a data manager that returned None with a second tool path, so a refused Tool Shed data manager is likely logged twice.

</details>

- [x] Is the diff free of unrelated or stale generated changes? Yes!
- [x] Are unit tests not just testing the literal implementation? Yes; they assert what can be looked up, run and written to config.

<details><summary>Evidence</summary>

- The four touched unit test files at `91035173410`: 1293 passed, 11 skipped, 2 xpassed.
- Same tests with `lib/` from `origin/release_25.1`, plus a stub `UnreadableToolPatchError` so they import: 84 failed, 1209 passed.
- Two of those fail on `release_25.1` for an indirect reason. `test_toolbox_reload_drops_a_refused_data_manager_and_converter` stops at the missing `adopt_data_manager_tools`, and `test_data_manager_with_an_unreadable_patch_file_keeps_its_config_entry` at a `TypeError` from the test toolbox, which cannot build a data manager tool. Both also fail when the behaviour they cover is removed from the new code.
- Removing one new piece at a time fails a matching test for: dropping loaded copies on refusal, the data manager filter on toolbox reload, converter removal, tool cache expiry, old id and version cleanup, promoting the remaining version, not running code files, the data manager `except`, the Tool Shed install fallback, and both changed-or-removed file rules.
- The three lines this check first found untested (the `queue_worker.py` call and two removals in `_remove_tools_loaded_from`) got a test in `f5be6effea3`, which fails without each of them.
- `quick_load` naming `UnreadableToolPatchError` in its `except` is untested; it only changes the log format.
- Integration tests were not run in this check.

</details>

- [x] Are baseline tests in their own leading commits (if applicable)? Not applicable: the behaviour change rewrites tests that already pinned the old behaviour.
- [x] Are the comments free of excess archeology? Yes.
- [x] If comments contain some description of previous implementation, bugs, etc.. - what purpose do they serve? N/A
