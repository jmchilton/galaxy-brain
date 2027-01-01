# First expansion

Branch: `rule_builder_empty_identifiers_25_1_alt_expansion_1` (`2242f324546`, on `release_25.1`).

The main branch without its second expansion. Rows without an identifier, a collection name or a link are refused. A rule that throws, or that uses a column that is gone, isn't reported, though. In that case the button stays enabled, and a click leaves the form on its waiting screen although nothing was sent. So this version shouldn't be merged as it is.

State of the checks at this commit: the unit tests, `vue-tsc`, ESLint, prettier and the Selenium test pass.
