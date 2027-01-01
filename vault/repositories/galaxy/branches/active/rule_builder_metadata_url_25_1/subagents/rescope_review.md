Run via opus.

**Result:** nothing to change in the code. One of the eight, "Info", has no effect for collections in 25.1, but that is an older server gap shared with pasted tables and FTP files.

Reviewed `2828ff13050` on top of `3df7aa2333e`. The Jest file was run and passes (6 tests). `rule_targets.yml` was loaded with the new model and is accepted. The rest was read, not run in a Galaxy.

- **Do the eight work?** Yes, except "Info" for collections. The builder makes the request for remote files with the same code as for a pasted table with URLs, so the server can't tell them apart.

  | Definition | Datasets | Collections |
  | --- | --- | --- |
  | URL, Genome, Type, General Purpose Tag(s), Group Tag(s) | works | works |
  | Name Tag | works | not offered, as for the other sources |
  | Collection Name | not offered, as for the other sources | works, one collection per name |
  | Info | works | sent, but the server drops it |

- **"Info" for collections:** `populate_collection_elements` in `lib/galaxy/model/store/discover.py` doesn't pass the text on when it creates the datasets. `dev` has the fix (`d3d42f35442`, "Keep the info of datasets fetched into a collection"). Keep "Info" in the list: it works for datasets, and the other sources offer it too. Don't claim in the PR text that it works for collections in 25.1.
- **Ways in:** the upload window and the wizard open the same form with the same kind of rows. The wizard's FTP folder is read as `gxftp://`, so its files are remote files too, and "URL" is right for them. "Import FTP files" in the upload window is the separate FTP source, which this commit doesn't change.
- **Other readers of `modes`:** none. Only the form filters by it. Workbooks load the file through the model, so the new value in `RuleBuilderModes` is needed. It isn't in the API schema, so nothing has to be regenerated. The client's copy of the file is a symlink.
- **Left out, rightly:**
  - **FTP Path:** the server looks for a file name in the FTP directory, and the rows here hold full addresses.
  - **Deferred URL:** in 25.1 the later download doesn't get the user's details (`deferred.py`), so sources that depend on the user would probably fail.
  - **Checksums:** the form has no checksum column for remote files, and SHA512 is ignored in 25.1.
- **Test:** honest and simple. It resets the form, adds the column and the "URL" definition from the real menus, and checks that the import button is enabled. Without the change the "URL" entry isn't there, so it would fail (read, not run). The other seven need no test of their own.
