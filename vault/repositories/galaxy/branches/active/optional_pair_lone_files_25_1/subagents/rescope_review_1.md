# Review of the first expansion

Run via Claude Opus 5.6 at high effort, in a fresh subagent. It found nothing that blocks the branch. Two messages gave advice that could make people drop good files, and both are reworded.

## Acted on

- **Repeated pair indicators:** the message said to filter out the extra rows. But before a list identifier is chosen, correct tables get this message too. It now first suggests another list identifier.
- **Repeated identifiers:** the message only mentioned pairs. It now names a second list identifier first.

## Not acted on

- **A new pair indicator starts on column A,** so the form names unknown indicators, such as links, until the right column is picked. That is correct and goes away.
- **Short rows are named `undefined`.** `rule_builder_empty_identifiers_25_1` fills them up.
- **Apply Rules on a single collection with both a forward and an unpaired file** still loses one, as on 25.1. That belongs to the server check.

## For the merge with `rule_builder_empty_identifiers_25_1`

Empty cells would be reported twice, with different advice. The second branch to land should show `identifierProblems` only if `emptyCellMessages` is empty. More in the implementation debrief.

## Fine

- **Old form against new:** 600 random tables gave the same requests, apart from what was decided. They covered links, history and library datasets, FTP, remote files and Apply Rules. In five cases the old form crashed and the new one works.
- **Server:** the old and new function agree on 20,000 random tables with up to four list levels, except for a single `paired_or_unpaired` collection, as intended.

It ran these comparisons and the component tests, and only read the wizards and the browser tests.
