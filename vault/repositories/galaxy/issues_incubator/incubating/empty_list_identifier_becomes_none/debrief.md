# Debrief: an empty list identifier becomes None

## Result

The finding is right, and the problem is in Galaxy. The guide used Galaxy's own Rule-based Data Import, and no tool was involved. Checked on 2027-01-01, without a server:

| What | How | Where |
| --- | --- | --- |
| Merged cells are read as empty cells | [reproduce_empty_identifier.py](reproduce_empty_identifier.py), a real `.xlsx` through the parser | 25.1, 26.2, `dev` (`f7bed96c7b2`), same results |
| The fetch request accepts an empty name, and the stored collection has an element `None` | Same script, with the code that stores a fetch job's results | Same |
| The rule builder has no complaint and sends one group named `""` | [reproduce_rule_builder.test.js](reproduce_rule_builder.test.js), the component's own methods without rendering | 26.2. The two functions concerned are the same text in 25.1 to `dev` |
| The whole import in the browser | The guide's run, see [raw.md](raw.md) | 26.2.rc1 |

The reviewer ran two more ways in, with a temporary client test on 26.2. Empty cells of a pasted table are sent as `""` too. So is a regular expression rule without a match, but only with "Allow regular expression unmatched." checked. A pasted row with too few cells gets the identifier `undefined`.

## Duplicates

Nothing covers it. Searched issues and PRs, open and closed, for merged cells, empty and blank identifiers, and the rule builder, and the galaxy-brain records. Nearby:

- [#25538](https://github.com/galaxyproject/galaxy/pull/25538) (merged, 26.2) refuses rows with an identifier and no link.
- [#25489](https://github.com/galaxyproject/galaxy/pull/25489) (merged, `dev`) refuses an empty identifier in the data landing table, for flat lists.
- [#24841](https://github.com/galaxyproject/galaxy/pull/24841) (open) is about files a tool discovers without an identifier. That is another path, which crashed.
- The branch `fetch_import_failures_26_2` leaves empty identifiers out on purpose. It changes `RuleCollectionBuilder.vue` too, so a branch for this issue will touch the same file.

## What should happen instead

Nothing in Galaxy's documentation or tests asks for `None`. What exists points to stopping with a message: the form's checks for the collection name and the identifier column, and the two PRs above.

The parser must keep accepting such rows. Two tests in `test_fetch_workbooks.py` expect a row with a link and no identifier, and a pair without an inner identifier is named after its two links.

## Oldest release

25.1, the oldest supported one, where workbook import is new. `str(element_index)` in `DatasetCollectionElement` is from 2014.

## Choices for the implementer

- **Stop, or fill in merged cells?** The proposal stops. Filling in could come later.
- **Client only, or the server as well?** The client check is enough for the form and fits a release. Refusing empty names in the API changes what it accepts.
- **Which rows to name.** Rules can sort, filter and split rows, and a paired workbook has two rows in the table for each row of the sheet, so row numbers of the sheet don't fit. The table on `dev` shows no row numbers. Naming the link as well helps.
- **Apply Rules.** The same component edits the rules of that tool. Its table is only a preview there, so the check should probably not block saving.

## Left out

- **The fallback in `DatasetCollectionElement`.** It can never give an index where collections are built this way. Raising there would change tools and workflows that make such collections today, Apply Rules among them.
- **An empty `Collection Name` cell.** From the source, such rows go into a collection with an empty name. The same branch could check that column.

## Review

A fresh subagent checked the proposal against the code and the cited PRs, and reran both reproductions. It found no duplicate and no wrong premise. It corrected when a rule gives an empty identifier, when the duplicate message appears and what #25489 covers, and added missing cells to the proposed check.
