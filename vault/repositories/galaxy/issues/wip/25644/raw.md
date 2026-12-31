# Conditional subworkflow mapped over a nested list runs for the wrong datasets

From the brief for the problems fixed on `conditional_subworkflow_map_over_26_2`, as observed on `release_26.2`:

A conditional subworkflow is mapped over a `list:list`. Its `when` is evaluated per dataset, but steps inside look the result up by outer list. With `[true, false, false, true]` over two lists of two datasets, both datasets of the first list run and both of the second are skipped. No error.
