---
upstream_base_branch: release_26.2
related_records: galaxy/issues_incubator/run_form_same_dataset_several_inputs
---
# The run form leaves workflow inputs empty that would start on the same dataset

- [Open PR](https://github.com/galaxyproject/galaxy/compare/release_26.2...jmchilton:galaxy:run_form_repeated_datasets_26_2?expand=1)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/run_form_repeated_datasets_26_2)
- [Prepared issue](../../../issues_incubator/incubating/run_form_same_dataset_several_inputs/index.md) (not filed)

## Status

- **Branch:** implemented and hardened, READY, head `589f02d874a`, 4 commits, pushed. Not polished yet.
- **PR:** none; the issue isn't filed.
- **CI:** queued on the fork.

Start with the [implementation debrief](implementation_debrief.md), which has the questions for John.

## Alternative

- [Original scope](alts/original_scope.md): no note, and a dataset that needs a conversion counts like a direct match.

## Base

`release_26.2` at `6452a70cad8`, where #25255 did the same for text parameters. The bug is in 25.1 too.
