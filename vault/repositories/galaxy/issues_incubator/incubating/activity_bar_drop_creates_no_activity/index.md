---
related_records: galaxy/branches/selenium_activity_bar_tests
---
# Dropping a dataset on the Activity Bar no longer adds an activity

Since 25.0 a history dataset dropped on the Activity Bar adds no shortcut, because the drop handler reads an id that moved to another element. Recommendation: post [`proposal.md`](proposal.md) as it stands ([debrief](debrief.md)).
