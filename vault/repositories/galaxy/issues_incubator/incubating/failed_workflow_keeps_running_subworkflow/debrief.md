# Debrief

Recommendation: post.

## Reproduced

Run on `release_26.2` at 6724495c325 with the exact workflow in the proposal. Other releases and `dev` were only read.

| Variant | After the invocation failed |
| --- | --- |
| steps in a subworkflow | the `pick` job was created 2 s later and ran |
| same steps directly in the workflow | `pick` was not scheduled |
| the `IndexError` of [`mapped_subworkflow_longer_inner_list_fails`](../mapped_subworkflow_longer_inner_list_fails/index.md), with a `when` that is false | all three copy jobs ran, though they should have been skipped |

The proposal uses a `when` that isn't a boolean, so it doesn't depend on the `IndexError`, which is being fixed.

## Related findings

- The scheduler continues a delayed subworkflow on its own in successful runs too, if none of its outputs are needed. The `when` values are lost there as well, and steps that should be skipped run. That is a separate problem, with its own record: [`subworkflow_without_outputs_ignores_when`](../subworkflow_without_outputs_ignores_when/index.md).
- From the code only: cancelling an invocation also cancels its subworkflows, but failing one doesn't. The proposal leaves this out because it hints at a fix.

## Review

One round. It added an outline of the workflow before the timeline, explained that `broken_step` can't be scheduled rather than having a failed job, and corrected the oldest affected release from 24.0 to 23.2. No duplicate found; #25501 (open) covers cancelling, not failing.
