Run via Claude Opus 5.6 at high effort.

# Polish of the browser tests

The link test now uses an existing filter helper instead of a new one with its own CSS selectors.

- **Helper:** `rule_builder_filter_out_regex` is gone. The reverse file without a partner is now in the first row, and `rule_builder_filter_count(1)` removes it.
- **Screenshots:** the second one shows the form after filtering, with the message gone, instead of the filter's settings.
- **Place:** `test_rules_samples_without_a_pair` moved up in `test_uploads.py`. `rule_builder_empty_identifiers_25_1` adds a test at the old place, which would have been a conflict. The two new selectors in `navigation.yml` are the same in both branches and merge.
- **One sleep, with a comment:** the button's color fades in after filtering. Without the sleep, the screenshot shows it as if it were still disabled.
- **Nothing else needed:** the tests have no selectors of their own, and the page needs no new markup.

The history dataset test is unchanged.
