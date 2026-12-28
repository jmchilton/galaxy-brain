# Mapped subworkflow fails when a step inside maps over a longer list

From the brief for the problems fixed on `conditional_subworkflow_map_over_26_2`, as observed on `release_26.2`:

A subworkflow is mapped over a list of 2, and a step inside maps over a different list of 3. The invocation fails with an `IndexError`, even though nothing is conditional.
