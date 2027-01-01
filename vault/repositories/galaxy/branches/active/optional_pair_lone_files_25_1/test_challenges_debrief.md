Run via Claude Opus 5.6 at high effort.

# Test challenges, second round

There are still 14 component tests, but one is new and one is gone. The API test and the two browser tests stay. [The first round](earlier_drafts/1/test_challenges_debrief.md) explains the older tests.

## Changed

- **Dropped: "looks for the partner in the same collection".** The form now makes its check and its request from the same groups of rows, and "nests the rows of several collections" tests those.
- **New: Apply Rules isn't checked.** The server makes its pairs, so the form must still save rules that leave a reverse file without a partner. No other test noticed when that exception was removed.
- **Moved to the baseline tests: "only asks for an identifier while none is chosen".** It also passes with the old form. It stays because the new check could easily report repeated identifiers at that point.
- **The API test shows the collection when it fails.** Before, it only said `AssertionError`.

## Checked

- **Old form:** the five cases that should pass do, and the other nine fail at their own assertions.
- **Old server code:** only the new API test fails, at its own assertion.
- **Broken on purpose:** the component tests noticed each of four changes to the form. These were to ignore the collection name, to check Apply Rules too, to check before an identifier is chosen, and to leave a lone forward file as it is.

## Without a test

- **Columns that don't exist** are now reported before the click. `rule_builder_empty_identifiers_25_1` has a test for the same message, so there is none here.
- **The list of problems can't be closed.** That commit removes one attribute.
