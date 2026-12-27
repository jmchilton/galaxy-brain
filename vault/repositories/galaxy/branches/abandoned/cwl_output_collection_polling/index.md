---
upstream_base_branch: dev
---
# cwl_output_collection_polling

- [View on GitHub](https://github.com/jmchilton/galaxy/tree/cwl_output_collection_polling)
- [CWL standing branch](../../../../../agents/gx_standing/standing_branches/cwl_fixes_5/index.md)

## Status

John abandoned `c30813a296b` on 2026-12-27. The test harness optimization did not warrant a standalone PR.

No PR.

Clean worktree removed. The fork retains the commit.

## Verification

[Implementation debrief](implementation_debrief.md) covers the polling counts and why file metadata still comes from dataset details.

The extraction introduced `test/unit/test_base/test_cwl_run.py`. It never landed on `cwl_fixes_5`. Keep the one-off reproduction in the debrief and leave that test behind.
