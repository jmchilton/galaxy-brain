- `kind/bug`: a valid table couldn't be imported.
- `area/dataset-collections`: it is about the values of sample sheets, which are collections.
- `area/upload`: it is about importing files from a table.

Galaxy's bot would also add `area/database`, because the parser is in `lib/galaxy/model`, `area/packaging` for one line in `MANIFEST.in`, and two labels for the tests. None of them is what the change is about.
