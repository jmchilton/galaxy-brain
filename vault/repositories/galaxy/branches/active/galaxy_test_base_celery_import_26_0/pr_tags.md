- `kind/bug`
- `area/testing`
- `area/packaging`

Labeler would apply only `area/testing`. `area/packaging` is added by hand: no file under `packages/` changes, but the bug is that the published `galaxy-test-base` package doesn't import.
