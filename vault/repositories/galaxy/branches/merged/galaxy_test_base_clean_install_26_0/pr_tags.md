- `kind/bug`
- `area/packaging`
- `area/testing`

Labeler would apply only `area/packaging`, from `packages/**/*`. `area/testing` is added by hand because both packages are test support. `area/dependencies` is left off: it is for the dependencies of Galaxy itself, and no pinned requirement changes.
