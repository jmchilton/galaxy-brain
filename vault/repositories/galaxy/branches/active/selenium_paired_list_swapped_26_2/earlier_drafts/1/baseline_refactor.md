Run via claude-sonnet-5-6. No refactoring of the base branch was performed.

The one commit, `924d773d688`, adds the `upload_activity.panel` selector, `upload_activity_close()` and the call that fixes the swap test. The selector and helper are new, exist only for that call, and replace no inline code: the other uses of the Upload activity's button in `lib/galaxy_test/selenium` open the panel. Splitting them out would leave a commit of uncalled test infrastructure, so history is unchanged.
