# Review of the first implementation

Run via Claude Opus 5.6 at high effort, in a fresh subagent. The pairing was right, but the first version left the button enabled after some failed rules. That and five smaller points are fixed.

## Acted on

- **A rule that fails no longer leaves the button enabled.** Galaxy worked out whether the rules are valid before it applied them, so it kept the old answer. On 25.1 that already happened with new rules, and the branch added rules that were restored from the saved ones. Fixed in a commit of its own, with a test.
- **The list of problems can no longer be closed.** Once closed, it stayed hidden, also when other problems came up, such as the new messages about samples.
- **Blank sample names** are shown as `(empty)`. Before, they were called "the collection".
- **While no list identifier is chosen**, the message now says so.
- **The advice fits the form.** Its table can't be edited, so the messages first suggest filtering out the row. The help text of the option now says that each reverse file needs a forward one.
- **The allowed indicators** are listed in the same file as the rest.

## Not acted on

- **Apply Rules on a single `paired_or_unpaired` collection** with one forward file keeps the name `forward`. That is on the server, which this branch leaves alone.
- **The data landing page** fails for lists of pairs with "Error processing table". An old, separate bug that needs its own issue. Only the review ran it.

## Fine

The grouping into samples agrees with the nesting of the request, for collection names, nested lists, numbers, missing cells and both indicators. All routes into the form reach the check. Matching takes about 20 ms for 10,000 rows and 150 ms for 100,000.
