- `kind/enhancement`
- `area/testing/selenium`
- `area/testing/integration`

Galaxy's labeler would also add `area/testing` and `area/client`. `area/testing` is the parent of the two kept; `area/client` comes from test ids and one `data-description`, so it is left out. `area/testing/integration` stays because three of the twelve tests are integration Selenium tests. No `kind/` label means "new tests"; `kind/enhancement` is the closest, as on the sibling test branches.
