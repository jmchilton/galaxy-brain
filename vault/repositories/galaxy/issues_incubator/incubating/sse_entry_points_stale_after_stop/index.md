---
related_records: galaxy/branches/selenium_interactive_tool_tests
---
# With SSE updates on, a stopped interactive tool stays listed as running

With `enable_sse_updates`, a tool that ends or is stopped elsewhere stays "Running" in open pages, because only `configure_entry_points` sends `entry_point_update`. Recommendation: post, assigned to John ([proposal](proposal.md), [labels](issue_tags.md), [debrief](debrief.md)).
