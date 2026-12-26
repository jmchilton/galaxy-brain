- `kind/enhancement`
- `area/workflows`
- `area/API`

`kind/enhancement` rather than `kind/bug`: most of the change rejects requests that Galaxy used to accept, and #20900 asks for the validation as an addition.

The bot would also add `area/testing`, `area/testing/api`, `area/testing/integration` and `area/database` (from `lib/galaxy/model/`). Leave them off: the tests are supporting, and the two model files only gain a public name and a helper. `area/dataset-collections` is a judgement call for the collection type check.
