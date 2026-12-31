- `kind/enhancement`
- `area/testing/selenium`
- `area/interactive-tools`

Galaxy's labeler would also add `area/testing`, `area/testing/integration` and `area/UI-UX`. `area/testing` is the parent of the one kept. `area/testing/integration` matches `test/integration_selenium/**`, but these are browser tests. `area/UI-UX` comes from attributes that only tests read. `area/interactive-tools` is not in the labeler; it is added by hand because every test is about that feature, as on 🔀 #24681. No `kind/` label means "new tests"; `kind/enhancement` is the closest, as on the sibling test PRs 🔀 #25627 and 🔀 #25628.
