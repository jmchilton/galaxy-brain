# Original scope

Branch: `rule_builder_empty_identifiers_25_1_alt_original_scope` (`5d96bdef36e`, on `release_25.1`).

The rule builder refuses rows without a list or paired identifier, and nothing more. In the main branch one more commit refuses rows without a collection name or a link, with the same message.

State of the checks at this commit: the unit tests next to each commit pass, and ESLint and prettier are clean. The browser test passed on an earlier version of the same feature, not on this commit. `vue-tsc` wasn't run.
