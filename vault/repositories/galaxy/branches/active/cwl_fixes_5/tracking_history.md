# Tracking history

Imported from the branch agent on 2026-10-09; this preserves the recorded decisions and evidence. CI has not been refreshed by this migration.

- Branch `cwl_fixes_5` — Description: Collects CWL validation, typing, output-path and job-document fixes; blockers: rebase, replay subworkflow mapping, run conformance tests, choose the PR split. [Open PR](https://github.com/galaxyproject/galaxy/compare/dev...jmchilton:galaxy:cwl_fixes_5?expand=1).

## October 2026 checks on `96af0310d25`

- October 11 — CWL conformance and Integration CWL Docker passed. API and Python lint failed and the logs returned HTTP 410, so the failures remain unexplained.
- October 12–13 and 16 — Merge previews against `dev` showed 79 paths, then 82. They included workflow UI and runtime, parser and schema changes, and modified CI workflows deleted on the branch. The conflicts required design decisions and the branch stayed intact.
