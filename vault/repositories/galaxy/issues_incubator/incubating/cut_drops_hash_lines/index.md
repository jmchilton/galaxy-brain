---
related_records: galaxy/branches/cut_reports_skipped_lines
---
# Cut leaves out lines that start with # without saying so

The Cut tool drops lines that start with `#`, often the column names. That is intended since 2011, but no help text or message says so. **Recommendation:** post ([proposal](proposal.md), [labels](issue_tags.md), [debrief](debrief.md)).

The debrief also covers finding 37, **Cut** with **Comma** splitting quoted texts: too small for its own issue, a sentence in the help on the same branch.

**Implemented** on [`cut_reports_skipped_lines`](../../../branches/active/cut_reports_skipped_lines/index.md) (not merged). The branch goes further than the proposal: it adds the setting that the proposal leaves for later, and keeps the last character of a file without a final line break. The proposal needs an update for both before it is filed.
