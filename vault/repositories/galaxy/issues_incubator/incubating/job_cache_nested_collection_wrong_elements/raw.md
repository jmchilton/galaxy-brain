# Completed jobs looked up by outer index

Found while polishing `conditional_subworkflow_map_over_26_2`, on `release_26.2`:

`precreate_dataset_collection` in `lib/galaxy/managers/collections.py` looks up completed jobs by outer index (`completed_collection[index]`). Check whether more datasets than outer lists silently picks the wrong completed job.
