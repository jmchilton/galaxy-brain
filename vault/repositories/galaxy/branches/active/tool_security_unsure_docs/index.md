---
upstream_base_branch: dev
parent_branch: tool_security_static_findings
---
# An account of what the tool security review is unsure about, backed by spec cases

- [Open PR](https://github.com/jmchilton/galaxy/compare/tool_security_static_findings...tool_security_unsure_docs?expand=1)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/tool_security_unsure_docs)

## Status

MERGED into `tool_security_static_findings` (fast-forward to `e7ec3e56ae3`, 2026-11-28): eight commits on `9e7076ae5c8`; still to port back to `tool_security_review_spec`. See `implementation_debrief.md` and `consistency_report.md`.

## Decisions

- The account is a generated section of `doc/source/admin/tool_security_review.md` ("When the review is unsure"), built by the findings-docs mechanism (`spec/finding_docs.py`) from a new `spec/unsure_docs.yml`, so every example is a spec case the tests review.
- Branches 3 and 4 are described, not changed. Where they contradict the account, the proposed change is in `consistency_report.md` for the coordinator and John.
- John's definition of unsure (2026-11-28) is binding: a finding, clean, or unsure, for every rule. Known gaps are pinned as spec cases with `known_gap` until the analyser (on the spec branch) gives what they should.
