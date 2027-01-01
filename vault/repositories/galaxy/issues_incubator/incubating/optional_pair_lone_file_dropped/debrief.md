# Debrief: lone files with the optional pair indicator

## Result

The claim in [raw.md](raw.md) is right, and the problem is wider than it says. Checked on 2027-01-01, without a server or browser:

| What | How | Where |
| --- | --- | --- |
| The form sends a lone file as `forward` or `reverse`, with no complaint | [reproduce_rule_builder.test.js](reproduce_rule_builder.test.js), the component's own methods without rendering | 25.1 and 26.2. `buildRequestElements` is the same text in 25.1 to `dev` |
| For history datasets, a `list:paired_or_unpaired` fails in the form after the click, also with complete pairs, and the form stays in its waiting state. With two list identifiers the request is sent, with the lone file as `forward` or `reverse` | Same test. That this state shows the waiting text is from the template | Same |
| A lone file and a `forward` next to an `unpaired` are left out when an import is stored | [reproduce_storage.py](reproduce_storage.py): request check, fetch tool and storing of its results | 25.1, 26.0, 26.1, 26.2, `dev` (`f7bed96c7b2`), same output |
| `POST /api/dataset_collections` does the same | Same script, from the manager behind that request | Same |
| Apply Rules makes a lone forward file `unpaired`, but drops a lone reverse file | Same script, `apply_rules` and the creation of its output | Same |
| A workbook column `Optional Paired Identifier` maps to this option | Galaxy's workbook parser on a small `.xlsx` | 25.1, 26.2, `dev` |

Not checked: how an empty sample looks in the history, and what tools do with it.

## Intended behaviour

For a lone forward file the code is clear: the help text, the step in the form and a test for Apply Rules all want `unpaired`. The form's step never worked, since it came in with [#20288](https://github.com/galaxyproject/galaxy/pull/20288) (commit `a776836dbab`). The sample sheet form also makes a row without a second link `unpaired`.

For a lone reverse file nothing is said. The proposal refuses it with a message.

## Duplicates

None in Galaxy's issues and PRs, open and closed, or in the galaxy-brain records. Searched for `paired_or_unpaired`, the option's name, the function's name, unpaired and forward files, and the rule builder. [#21271](https://github.com/galaxyproject/galaxy/issues/21271) is about using such lists in tools.

## Oldest release

25.1, the oldest supported one, where the option is new.

## Choices for the implementer

- **Lone reverse file:** refuse it with a message (proposed), or make it `unpaired`.
- **Server check:** in the same PR, or later on `dev`. It changes what the API accepts. For a fetch request it must come before the job.
- **Which samples to name** in the message, and how many.

- **Where the server check goes.** Not only in `generate_elements`: collections can be filled in batches, and a batch can end inside a pair.

## Open branches nearby

No open branch touches the step in the form that fails.

- `rule_builder_empty_identifiers_25_1` changes other parts of `RuleCollectionBuilder.vue` and adds checks with messages, so a check here should build on it. Its message "Filtering out these rows can leave incomplete pairs" would no longer fit a lone forward file with the optional indicator.
- `import_checksum_columns_25_1` and `fetch_import_failures_26_2` change other lines of the same file.
- `sample_sheet_unique_identifiers_25_1` and `collection_bad_checksum_25_1` don't change it.

## Left out: Galaxy's own workbook for these lists

This is a separate bug. The template for paired or unpaired lists has `URI 1 (Forward)` and `URI 2 (Optional/Reverse)`. The parser splits the two links into rows before it infers the collection type, so the result is always `list:paired`, and a sample without a second link gets a row with an empty link. Checked with the parser on 25.1, 26.2 and `dev`.

Galaxy refuses that import, as the [review](../../../branches/active/rule_builder_empty_identifiers_25_1/subagents/rescope_review_1.md) of the nearby branch found, so no file is lost silently. I didn't rerun that. It needs a change in `lib/galaxy/tools/fetch/workbooks.py`, which `import_checksum_columns_25_1` changes too. It could go in the same PR or get its own issue.

## Review

A fresh subagent checked the proposal against the code and reran both reproductions. It found no duplicate. It corrected one claim that was too broad: with two or more list identifiers, the form does send lists of history datasets.

It also saw something that may be a separate bug, and that isn't confirmed: when it filled a `list:paired_or_unpaired` in batches with the collection builder alone, a pair split over two batches was lost, or Galaxy raised "Incorrect number of datasets". It wasn't tried with a real tool, and nobody searched for duplicates. The batch size is `flush_per_n_datasets`, 1000 by default.
