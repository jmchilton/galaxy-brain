Run via gpt-6.2-sol at high effort.

# Codex review

This is the second review, after the scope grew. Codex made six findings about `7227d45cfb2`. One is fixed. Three were there in the [first review](../1/codex_review.md) or the first scope evaluation already and are left for the same reasons. Two more are left.

Codex's command sandbox doesn't start on this machine, so it got the diff and the complete changed files as input. It ran nothing.

| # | Finding | Verdict | What happened |
| --- | --- | --- | --- |
| 1 | A rule that throws, such as the emptiness filter on a column that is gone, leaves the form as it was, maybe with the button enabled. | True, older than the branch | **Left,** see the scope evaluation. |
| 2 | Cells with only spaces become empty before the rules. A filter with a regular expression for spaces finds none, and its rows are imported. | True | **Left.** Such a filter is unlikely, and the emptiness filter now finds these cells. |
| 3 | After the alert is dismissed, new messages stay hidden until the form was valid once. | True, older than the branch | **Left.** It concerns all messages of the form. The button stays disabled. |
| 4 | If a *rule* makes an identifier of only spaces, the emptiness filter keeps the row. | True | **Left.** The filter must work like the one on the server. |
| 5 | Rules that were saved with an `error` or `warn` before keep them when they are saved again. | True | **Left.** Nothing reads them any more. |
| 6 | The warning about incomplete pairs also appears for a row that is marked as unpaired. | True | **Fixed:** the message now says that filtering "can leave incomplete pairs". |
