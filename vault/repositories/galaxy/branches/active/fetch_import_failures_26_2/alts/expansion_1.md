# First expansion

Branch: `fetch_import_failures_26_2_alt_expansion_1` (`04e7d2f5a41`, on `release_26.2`).

The main branch without its last addition: a message when rows of a paired sample sheet have no second link. In this version **Import** still does nothing then, as before the branch. Everything else is the same.

State of the checks at this commit: the unit tests next to each commit pass, as do six browser tests (Playwright), `vue-tsc` and the linters. Selenium wasn't run.

This branch is kept as it was and lacks the corrections made since. The same scope with them is the main branch up to `4b0bbc30dd6`.
