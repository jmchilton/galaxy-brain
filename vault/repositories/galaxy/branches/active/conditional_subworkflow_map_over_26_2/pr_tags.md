- `kind/bug`
- `area/workflows/subworkflows`
- `area/dataset-collections`

`subworkflows` is the narrowest workflow label that fits: a step in a subworkflow is the only place these values are passed down. The labeler would also add `area/database`, `area/testing` and `area/testing/api`, and `area/tool-framework`, `area/workflows` where its paths match. Those come from where the files are, not from what changes.
