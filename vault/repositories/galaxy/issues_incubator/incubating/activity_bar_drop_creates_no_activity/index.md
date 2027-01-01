---
related_records: galaxy/branches/selenium_activity_bar_tests
---
# Dropping a dataset or workflow on the Activity Bar creates no activity

The bar's drop handler looks up the hovered activity by an id that moved off `.activity-item` in 25.1, so a dragged history dataset or workflow is never inserted.
