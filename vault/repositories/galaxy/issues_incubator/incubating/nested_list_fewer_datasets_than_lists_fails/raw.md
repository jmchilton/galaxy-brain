# Completed jobs looked up by outer index

Found while polishing `conditional_subworkflow_map_over_26_2`, on `release_26.2`:

`precreate_dataset_collection` in `lib/galaxy/managers/collections.py` looks up completed jobs by outer index (`completed_collection[index]`). Mapping a step over a `list:list` with more outer lists than datasets, for example `[[a], [], [b]]`, raises `KeyError`, with no subworkflow involved.
