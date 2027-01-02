---
related_records:
  - galaxy/branches/run_form_repeated_datasets_26_2
  - galaxy/branches/issue_24219_pin_offpage_collections_26.1
  - galaxy/branches/run_form_keeps_chosen_dataset_26_1
---
# Workflow run form replaces the chosen dataset with the newest one when the history changes

From 26.1 to `dev`, a chosen dataset that isn't among the 50 newest options is swapped for the newest one as soon as the history changes, without a message, and the workflow runs on it. Landing pages that name an older dataset open with the newest one. **Recommendation:** post ([proposal](proposal.md), [labels](issue_tags.md), [debrief](debrief.md)).
