# Alt: original scope

[`selenium_upload_history_tests_alt_original_scope`](https://github.com/jmchilton/galaxy/tree/selenium_upload_history_tests_alt_original_scope) is the branch as first hardened, at `4ee352215a6` on `dev` (`bdcf3575aba`): three refactors of the upload test helpers and selectors, then the four tests extracted from `galaxy_ui_driver`, one per commit.

The parent branch, and the [`first_expansion`](first_expansion.md) alt, add the tests and test infrastructure the first [scope evaluation](../earlier_drafts/1/scope_evaluation.md) recommended: the remaining upload row options, row metadata on remote-file rows, the header "toggle all" checkboxes, and unarchiving. The alt stops before those.

It was first pushed as `095e639b9e5`, which removed a selector the stock `core.deferred` tour still used, so a freshly started Galaxy failed to load its tours. `4ee352215a6` is the same seven commits with that tour fixed in the second one.
