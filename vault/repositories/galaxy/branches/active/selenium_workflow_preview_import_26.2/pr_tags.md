- `kind/enhancement`
- `area/testing/selenium`
- `area/workflows`

`kind/enhancement` because the branch adds tests and changes no product code; none of the tests shows a bug on `release_26.2`. If the "missing tests count as a bug" framing should carry to the label, swap it for `kind/bug`.

Labeler would apply `area/testing`, `area/testing/integration`, `area/testing/selenium` and `area/UI-UX` (for `navigation.yml`). It would not apply `area/workflows`, which is what the tests are about. `area/UI-UX` isn't central: no client component changes.
