# Failed invocation leaves its subworkflow active

Found while polishing `conditional_subworkflow_map_over_26_2`, on `release_26.2`:

A step inside a subworkflow fails to schedule. The parent invocation is marked failed, but the child invocation stays active. The scheduler then picks the child up on its own, without its mapping or `when` values, and runs steps the failed run should not have run. `poll_active_workflow_ids` selects by state, scheduler and handler, with no condition on a parent.
