---
upstream_base_branch: release_26.0
related_records: galaxy/issues_incubator/rerun_job_not_linked_to_invocation_step
---
# Link a workflow run to the rerun of a failed job

- [Open PR](https://github.com/galaxyproject/galaxy/compare/release_26.0...jmchilton:galaxy:rerun_job_invocation_link_26_0?expand=1)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/rerun_job_invocation_link_26_0)
- [Prepared issue](../../../issues_incubator/incubating/rerun_job_not_linked_to_invocation_step/index.md) (not filed)

## Status

- **Branch:** implemented and hardened at `828bb2a3fe5`, READY. The [debrief](implementation_debrief.md) has four questions for John.
- **PR:** none; the issue isn't filed.
- **CI:** still running on the fork an hour after the push. 5 of 24 workflows had finished, all green, with the client and workflow framework tests among them. The API, unit and browser tests had not.

## Decisions

- **Base `release_26.0`:** the code for plain steps is the same up to 26.1. 26.2 and `dev` changed it and need a port by hand.
- **The run moves to the rerun** when it's submitted, as mapped-over steps already do. It no longer shows that a job failed first. John hasn't confirmed this.
- **Scope expanded once:** the history (🎯 #19918), the option for a failed last step in the rerun form, and whole output collections. The version before that is [`alts/original_scope.md`](alts/original_scope.md).
