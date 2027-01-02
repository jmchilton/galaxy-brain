---
related_records: galaxy/branches/cut_reports_skipped_lines
---
# Cut loses lines that start with #, and sometimes the last character, without saying so

The Cut tool drops lines that start with `#`, often the column names. That is intended since 2011, but no help text or message says so. It also loses the last character of a file without a final line break, which is a bug. **Recommendation:** post ([proposal](proposal.md), [labels](issue_tags.md), [debrief](debrief.md)).

The debrief also covers finding 37, **Cut** with **Comma** splitting quoted texts: too small for its own issue, a sentence in the help on the same branch.

**Implemented** on [`cut_reports_skipped_lines`](../../../branches/active/cut_reports_skipped_lines/index.md) (not merged). The branch does what the issue proposes. It also adds the sentence about quoted commas, which the issue leaves out.
