# Alt: original scope

`selenium_paired_list_swapped_26_2_alt_original_scope` is the branch before the re-scope: one commit, `924d773d688`, on `release_26.2`, pushed to the `jmchilton` remote.

It adds the `upload_activity.panel` selector and `upload_activity_close()`, and calls it in `test_build_paired_list_swapped` only. That is enough to make the test pass under Selenium.

The working branch differs in two ways:

- `_assert_pair_in_row` also checks, with the new `assert_not_fully_clipped` helper, that each name is not clipped out of view, and does so before the visible wait. The alt leaves that to Selenium's displayed check, so under Playwright, the backend that runs on pull requests, the test passes with clipped names.
- Seven tests share `_upload_and_select_pasted(*names)`, and the auto match and manual match tests close the Upload panel too. In the alt those two still build with the panel open, and their screenshots show no names.

Choose the alt for the smallest diff that fixes the weekly Selenium run.
