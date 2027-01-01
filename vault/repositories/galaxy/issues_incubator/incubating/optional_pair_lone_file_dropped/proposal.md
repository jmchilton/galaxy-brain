# Rule builder drops files without a partner when "Optional Paired-end Indicator" is used

With "Optional Paired-end Indicator", Rule-based Data Import makes an empty sample from a lone forward or reverse file, without a message.

The option's help text says: "Unmatched '1' for 'forward' elements will be 'unpaired' in the resulting list".

| URL | Sample | Indicator |
| --- | --- | --- |
| `https://example.org/a_1.fastq` | a | 1 |
| `https://example.org/a_2.fastq` | a | 2 |
| `https://example.org/b.fastq` | b | 1 |
| `https://example.org/c.fastq` | c | 2 |

| Sample | What the help text says | What the list has |
| --- | --- | --- |
| a | forward, reverse | forward, reverse |
| b | unpaired | ❌ nothing |
| c | (not mentioned) | ❌ nothing |

The import succeeds. The files of `b` and `c` are downloaded and are in the history, but not in the list. With the normal "Paired-end Indicator", both files are kept.

A workbook with the columns `URI`, `List Identifier` and `Optional Paired Identifier` is mapped the same way.

**With datasets that are already in the history it is worse:** a `list:paired_or_unpaired` can't be built, even if all pairs are complete. The form fails after the click and stays on "Galaxy is waiting for collection creation". Nothing is sent to the server. With two or more list identifier columns the form does send the list, and a lone file is lost as above.

The same pairs give different results in other places:

| | Only forward | Only reverse |
| --- | --- | --- |
| Rule builder, from links | ❌ empty | ❌ empty |
| Rule builder, from history datasets, one list identifier | ❌ never finishes | ❌ never finishes |
| Rule builder, from history datasets, more list identifiers | ❌ empty | ❌ empty |
| `POST /api/tools/fetch` and `POST /api/dataset_collections` | ❌ empty | ❌ empty |
| Apply Rules tool | unpaired | ❌ empty |

This is the same in 25.1, 26.0, 26.1, 26.2 and `dev`.

<details><summary>Cause</summary>

**In the form.** `updateUnpairedIdentifiers` in `RuleCollectionBuilder.vue` should rename a lone `forward` to `unpaired`. It was written together with the same step in `DatasetCollectionManager._build_elements_from_rule_data`, where elements are a dictionary. In the form they are a list, so `subElements["forward"]` is never there:

```js
if (value.src === "new_collection" && value.collection_type === "paired_or_unpaired") {
    const subElements = value.elements;
    if (subElements["forward"] && !subElements["reverse"]) {
```

- For links, the nested elements also have no `src`, so this block is never entered.
- For history datasets, the nested elements are in `element_identifiers`, so `subElements` is `undefined`. The `TypeError` comes after the form has switched to its waiting state. With more list levels there is no error, because the step looks for `elements` to go deeper and stops at the top level.

**On the server.** `PairedOrUnpairedDatasetCollectionType.generate_elements` checks the number of datasets, but not their names. It looks for `unpaired` if there is one dataset, and for `forward` and `reverse` if there are two. Anything else is left out without an error.

</details>

## Context

- The option came with 🔀 #20288.
- Apply Rules has a test for the lone forward file (`EXAMPLE_CREATE_PAIRED_OR_UNPAIRED_COLLECTION` in `rules_test_data.py`). The form's version has none.

## Proposed Approach

Make a lone forward file `unpaired` in the form, as its help text says and as Apply Rules does. Refuse a lone reverse file with a message that names the sample. On the server, refuse a `paired_or_unpaired` element whose names don't fit, instead of leaving files out.

<details><summary>Details</summary>

- One step in the form should serve links and datasets, at any list depth, also if the collection is a single `paired_or_unpaired` without a list around it.
- A lone reverse file is more likely a wrong row or a missing file than single-end data. The existing "Unknown indicator" error is a similar case.
- `unpaired` next to `forward` or `reverse` in one sample loses a file too. The same check can refuse it.
- The server check also covers the API and the lone reverse file in Apply Rules. For a fetch request it has to come before the job starts, so that the person sees the message.
- The check needs the whole sample. Galaxy can fill a collection in batches (`flush_per_n_datasets`), and a batch can end between the two files of a pair. So `generate_elements` alone is not a safe place for it.
- The form's fix fits a release. The server check changes what the API accepts, so it may fit `dev` better.

</details>

## Alternative Approaches

We prefer to change only what the help text promises and to refuse the rest, because a wrong guess is hard to notice later.

<details><summary>Alternatives In Detail</summary>

### Alternative: Treat any lone file as unpaired

Simpler, and nothing is refused. But a sample whose forward row is missing would then pass as single-end data.

### Alternative: Rename a lone forward file on the server only

It would cover the form and the API in one place for links. History datasets would still fail in the form, and the API would store other names than it was sent.

### Alternative: Refuse a lone forward file too

It contradicts the help text and Apply Rules.

</details>
