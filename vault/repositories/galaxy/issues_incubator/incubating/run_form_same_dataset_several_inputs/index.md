---
related_records: galaxy/branches/run_form_repeated_datasets_26_2
---
# Workflow run form puts the newest dataset into several inputs at once

From 25.1 to `dev`, two required inputs of the same kind start on the same dataset, each ticked as done, and the run can finish with a wrong result and no message. An option that should prevent this has done nothing since 2016. **Recommendation:** post ([proposal](proposal.md), [labels](issue_tags.md), [debrief](debrief.md)).
