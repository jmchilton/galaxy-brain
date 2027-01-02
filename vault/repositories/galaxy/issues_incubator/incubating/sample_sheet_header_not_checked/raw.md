# Sample sheet tables whose header is missing or different

From finding 14 in the Galaxy field guides' [`docs/galaxy-findings.md`](https://github.com/jmchilton/galaxy-field-guides/blob/main/docs/galaxy-findings.md), "Also seen in this builder", seen in the browser on 26.2.rc1. Run evidence: [`2026-12-27-explore-2`](https://github.com/jmchilton/galaxy-field-guides/blob/main/runs/sample-sheet-rnaseq/2026-12-27-explore-2/findings.md) and point 2 of the [Galaxy review of 2026-12-27](https://github.com/jmchilton/galaxy-field-guides/blob/main/runs/sample-sheet-rnaseq/reviews/2026-12-27-galaxy-1.md).

- In an uploaded table the first line is always the header. Without one, the first sample is missing. The names in it aren't compared: `Group` in place of `Condition` was accepted.
- A pasted table behaves differently. If its first cell isn't a link, Galaxy compares the header and names a wrong column. If its first cell is a link, all samples stay, but only the link and the name are read. The columns after them come out empty, with no message.

The finding holds five more observations about the same form. The [debrief](debrief.md) says what became of them.
