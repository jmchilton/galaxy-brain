Run via opus at default effort.

**Result:** nothing to change.

Reviewed `2828ff13050` against `origin/release_25.1` by reading; no tests were run. Round before: [first scope](earlier_drafts/1/thermo_nuclear_review.md).

- **Right layer.** The form already filters the column definitions by the `modes` in `rule_targets.yml`. The branch fills in the missing source there and adds no condition to the Vue file. The client reads the same file through a symlink, so there is no second list to keep in step.
- **The new type value is needed.** The server loads the file through `RuleBuilderModes`, which refuses a source it doesn't know.
- **No growth.** `RuleCollectionBuilder.vue` is far too long (2145 lines), but the branch makes it one line shorter.
- **Could the eight new lines be fewer?** Only with a worse design:
  - Treating remote files as pasted tables in the filter would also offer "FTP Path", "Deferred URL" and the checksums, so it would need exceptions.
  - A shared YAML list for "raw, ftp, remote_files" would fit four of the eight definitions. The plain lists are easier to read.
- **One table for the menu and the default rules?** Still a fair cleanup for `dev`, not for an old release. The reasons are in the first review. It wouldn't have prevented the missing definitions, which are in another file.
- **Test.** The reset test uses the real menus and the real definitions, and checks what the user needs: that the import is enabled. It shares its helpers with the menu tests. Nothing to split or remove.
