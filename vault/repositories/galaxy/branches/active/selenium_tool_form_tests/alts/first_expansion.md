# Alt: first expansion

Branch `selenium_tool_form_tests_alt_first_expansion` on the `jmchilton` remote, at `83ac2688773`.

This is the branch as it stood when the first scope evaluation ran (`earlier_drafts/1/scope_evaluation.md`): 19 commits on upstream `dev` at `e5a2d71a4f2`. A baseline test commit and thirteen helper, refactor and test-framework commits are followed by five one-test commits: favoriting a tool from its form, removing a favorite, the anonymous form having no star, running a tool over multiple datasets, and a list fill of a `multiple="true"` data parameter.

The working branch adds what that evaluation recommended:

- `tool_form_version`, used by `test_rerun_with_non_latest_version` in place of its scan of the versions menu, and a target for a tool's star in the panel;
- six more tests: the newer version badge, a rerun restoring several datasets, a list fill by option label, a collection reduced into a multiple data parameter, Run disabled until a required dataset exists, and favoriting from the panel's star.

The evaluation's optional seventh item, copying the tool's link and id from the options menu, was left out.
