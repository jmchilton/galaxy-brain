# Skipping a nested subworkflow also skips unrelated steps after it

From the brief for the problems fixed on `conditional_subworkflow_map_over_26_2`, as observed on `release_26.2`:

Inside a mapped subworkflow, a nested subworkflow without mapped inputs is skipped by its `when`. Unrelated steps scheduled after it are skipped as well.
