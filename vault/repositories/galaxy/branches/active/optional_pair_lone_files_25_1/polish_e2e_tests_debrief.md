Run via Claude Opus 5.6 at high effort.

# Polish of the browser tests, second round

One line changed: the link test now waits for its collection with the existing helper for deferred items.

- **Nothing else needed.** Neither test has selectors of its own, and the two new ones in `navigation.yml` are untouched. The one sleep has a comment: the button's color fades in.
- **No new browser test for the expansion.** Its messages appear in the same list as the one that the link test checks. Apply Rules without a list has an API test.
- **Screenshots** of the form and the result are clear.

## Results

All 19 browser tests that use the rule builder form pass with a newly built client: nine in `test_uploads.py`, two in `test_collection_builders.py` and eight in `test_tool_form.py`. Two of them are new in this branch. The older ones show no regression from the refactoring.
