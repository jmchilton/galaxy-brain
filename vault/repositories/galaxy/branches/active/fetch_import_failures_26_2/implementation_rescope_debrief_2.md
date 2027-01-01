# Second rescope debrief

The second [scope evaluation](earlier_drafts/2/scope_evaluation.md) recommended one more addition: tell people when a pair in a sample sheet has no second link. **Import** did nothing then, without a message. It called this a close call, as the branch would also be fine without it. This is the second and last allowed expansion. The version before it is [the first expansion](alts/expansion_1.md).

## What was added

One commit, `7011868b287`. Before anything is sent, the sheet checks that each row has the links it needs. If not, a message names the column, the first row and how many more there are, such as: "URI 2 (Reverse)" is missing for sample3 and 1 more. The links can then be typed in.

- **Rows without an identifier** are named by the link they have. Links pasted without a header row never have an identifier at first.
- **First links** are checked too, for all sample sheets. Before, Galaxy refused the import without naming the row.
- **Spaces** around links are removed, so a link with only spaces counts as missing. Workbooks were first left out of this; the test challenge afterwards found it.

## Review

The [review](subagents/normal_review_rescope_2.md) found four small things. Three are fixed. The fourth is left: the alert of an earlier failed import stays when another workbook is dropped onto the sheet.

## Tests

The unit tests of the sheet and its wizard pass (61), one of them new. No browser test covers the message.
