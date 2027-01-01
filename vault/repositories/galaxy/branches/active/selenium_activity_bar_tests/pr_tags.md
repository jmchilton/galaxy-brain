- `kind/enhancement`
- `area/testing/selenium`

Galaxy's labeler would also add `area/testing` and `area/UI-UX`. `area/testing` is the parent of the one kept. `area/UI-UX` comes from `client/**`, and the client changes here are attributes that only tests read and test selectors in `navigation.yml`, so it is left out. No `kind/` label means "new tests"; `kind/enhancement` is the closest, as on the sibling test PRs 🔀 #25627 and 🔀 #25628.
