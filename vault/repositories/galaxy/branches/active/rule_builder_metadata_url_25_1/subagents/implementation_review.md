Run via opus.

**Result:** nothing to change. Reviewed `3df7aa2333e` against `origin/release_25.1`.

- **Other uses of the old names:** none. In 25.1, `url` and `url_deferred` elsewhere are column definitions or workbook headers, not values of the metadata rule. The default first rule already has `uri`. No Selenium or API test, rules specification, documentation or translation uses the old menu entries.
- **Saved rules:** "Recently used rules" can hold a rule with an old name. It failed before and fails the same way now, with the same message. No migration is needed.
- **Server:** `rules_dsl.py` knows none of these names, before or after. This menu entry is only offered for imports, which apply their rules in the browser.
- **`uri` on every element:** yes. Both ways in (the upload window and the wizards, FTP folder included) pass on entries of `/api/remote_files` unchanged, and `uri` is required in `RemoteEntry`.
- **Test:** honest and simple. It uses the real menu, editor and rule, and checks the cells. All 5 cases pass (ran). Without the fix, the remote files case would fail at the comparison of the labels (read, not run). Going through every source is worth it, because it catches the next wrong name.
