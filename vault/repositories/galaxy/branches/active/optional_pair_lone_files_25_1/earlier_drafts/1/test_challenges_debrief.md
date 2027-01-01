Run via Claude Opus 5.6 at high effort.

# Test challenges

The component tests went from 14 to 10, and the two Selenium tests stay. What the Selenium tests already prove is no longer repeated in Jest.

## Dropped

- **A forward file without a partner becomes unpaired, in a plain list (2 cases).** The Selenium tests check this with links and with history datasets.
- **The same in a nested list of history datasets (1 case).** Files are matched before links and datasets are treated differently. Nested links are still tested here, and so are pairs in a nested list of datasets.
- **A failing rule that already has an `error` field (1 case).** It also passed without the fix. The case that failed stays: a rule without that field, such as a restored one.

## Rewritten

- `mountBuilder` built links or datasets, with a made-up expression for the datasets. It now only mounts the form. `mountWithLinks` makes the table for most tests, and the one test with datasets writes out its own rules.

## Kept

| Test | Why |
| --- | --- |
| All ways to write the indicators | Too many spellings for a browser test |
| Pairs from history datasets in nested lists | The datasets have their own form of request, and only this test creates something from `u` |
| A failing rule | The button stayed enabled |
| Unknown indicators (2 cases) | The messages come from moved code |
| Partner in the same inner list, in the same collection, without a list | Each uses other columns to tell samples apart |
| Samples that don't fit together | Also checks that a wizard is told at once |
| Only some of many samples are named | Keeps the message short for big tables |

The two module mocks stay. One catches the request, the other gives the history id, and 25.1's client README asks for Jest mocks.

## Against the old client

The four baseline tests pass with the old `RuleCollectionBuilder.vue`. The other six fail there at their own assertions. Each commit has only the tests that pass with it.

The commit that keeps the list of problems visible has no test. It removes one attribute, and a test would only look for the missing close button.
