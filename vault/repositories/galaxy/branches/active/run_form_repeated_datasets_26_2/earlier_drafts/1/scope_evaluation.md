**Recommendation: a modest expansion. Add a short note to the emptied inputs, and if exactly one of the inputs takes the dataset as it is, without a conversion, keep it filled.** About 30 lines of code. Everything else stays as it is or gets its own issue.

Run via opus.

Reviewed at `6554774d8e6`, by reading only.

**The browser tests at this head need the second part.** Since the last commit, `genome.fasta` is the newest dataset and the tests expect it in `genome`. But the test server can convert fasta to tabular, so as implemented all three inputs start on it and all three are emptied. `_assert_only_genome_selected` and the landing test should then fail. With the expansion they should pass. Without it, a table has to be uploaded last again.

**One more bug is real and worse than this one:** a chosen dataset can be silently replaced by the newest one while the form is open. It needs its own issue and branch, soon (see [scope 4](#4-keep-a-chosen-dataset-that-isnt-in-the-first-50)).

## Possible Decompositions

272 added lines: about 47 are code, the rest are tests, fixtures and selectors.

- **One PR**, as now: baseline tests, then the fix.
- **Two PRs:** first `FormData` respects `default_to_first_option` (`FormData.vue`, `FormElement.vue`), which changes nothing by itself. Then the server rule with the API and browser tests.
- **With the expansion, a third piece:** the note in `FormElement.vue`. It needs the server rule. The rule for conversions belongs with the server rule.

## Recommended: a note, and direct matches stay filled (scopes 1 and 5)

Emptied inputs say why they are empty. If exactly one of the repeated inputs takes the item directly, it keeps it. The others are emptied. If none or several take it directly, all are emptied, as now.

| Pros | Cons |
| --- | --- |
| <ul><li>The form explains itself, in both forms</li><li>A new fasta file no longer empties the fasta input because a table input could convert it</li><li>Also fixes finding 1a of the [initial review](../../subagents/initial_review.md): `genome` stays empty after an upload although `table` holds something else</li><li>Small: one server function, one element in the form</li></ul> | <ul><li>A second rule to explain</li><li>One more key in the options that the API sends, also for tool forms</li><li>An input that accepts any format counts as direct, so it can keep a dataset that wasn't meant for it, as it does today without a second input</li></ul> |

### What to build

**1. Mark converted options** (`lib/galaxy/tools/parameters/pagination.py` and `basic.py`)

- `make_hda_entry` and `make_hdca_entry` get `implicit_conversion: bool = False`. They add `"implicit_conversion": True` only if it is set, as `map_over_type` does now.
- Pass `match.implicit_conversion` in `DataToolParameter._page_hda_matches`, and the same value in both `_page_hdca_matches`. Pinned entries don't need it.

**2. The rule** (`lib/galaxy/managers/workflows.py`)

- Group the inputs by source and hid of their first option, as now.
- An option is direct if it has neither `implicit_conversion` nor `map_over_type`.
- In a group of two or more, leave the input alone if it is the only direct one. Empty the rest as now: `value = None`, `default_to_first_option = False`.

| Newest item | Inputs | Result |
| --- | --- | --- |
| fasta | `table` (tabular), `genome` (fasta) | `genome` filled, `table` empty |
| fasta | two tables, `genome` | `genome` filled, both tables empty |
| tabular | two tables, `genome` | both tables empty, `genome` on the newest fasta file |
| fasta | two tables | both empty |
| `list:paired` | `pair` (paired), `reads` (`list:paired`) | `reads` filled, `pair` empty |

**3. The note** (`client/src/components/Form/FormElement.vue`)

- Show it if the field is `data` or `data_collection`, `attrs.default_to_first_option === false`, and `isEmpty`. It goes away once something is chosen.
- Put it below the field, as `form-text text-muted`, with its own class (for example `ui-form-empty-note`), not `ui-form-info`, which is the help text. Use `localize`.
- Text for datasets: **"Left empty because the newest dataset that fits here also fits another input. Please choose one."** For collections: **"Left empty because the newest collection that fits here also fits another input. Please choose one."**
- The text says "fits", not "is used in". That stays true if the user, a rerun or a landing request has put something else in the other input.

**4. Tests**

- **API:** in `test_run_form_data_inputs_repeating_a_converted_dataset_start_empty`, `genome` is now filled and `table` is empty, before and after the conversion. Add a second table input there, which covers three inputs. Rename the test.
- **API:** the `list:paired` row of the table above.
- **Vitest**, `FormElement.test.js`: the note shows for an empty data input with the attribute, is gone with a value, and never shows for a `select` with the attribute.
- **Browser:** add a target for the note to `navigation.yml`. Check it in the simple and expanded form tests, and that it goes away after the choice. Take new screenshots.

**5. Text:** the proposal says all inputs are left empty and that a converted dataset counts the same. Update both, and the PR text.

### Must not touch

- Tool forms, and tool steps in the expanded form. The new key in the options is ignored there.
- `get_initial_value`, `default_to_first_option` for text inputs, and how `FormData` treats a value that isn't offered.
- The `error` and `warning` of an input (see below).
- `enable_unique_workflow_defaults`, which goes to `dev` separately.

<details><summary>Why like this</summary>

- **Who owns the note:** the server decides, the client has the words. Only this rule sets the attribute on a data input. If a second reason comes later, the server should send the reason.
- **Why not `warning`:** the simple form treats it as an alert. The input would say "Fix error(s) for this step", and the plain "required" state would turn into an error box. Help text is the workflow author's annotation, so the note shouldn't be mixed into it either.
- **How common is it?** In IWC, a rough count found one workflow (`pe-artic-variation`) where one declared format converts to another's. It ignores subtypes and inputs without a format. The case with several tables and one genome comes on top, when the genome is uploaded last.
- **Is a direct match a guess too?** Yes, the same one the form makes for every input that doesn't share its dataset.
- **A small loss:** if a landing request puts the newest fasta file in `table`, `genome` is filled with it too. As implemented, it stays empty.

</details>

## As implemented

Inputs that would start on the same item are left empty. Nothing explains it, and a converted dataset counts like a direct match.

| Pros | Cons |
| --- | --- |
| <ul><li>Fixes the issue, safe</li><li>One rule, easy to state</li></ul> | <ul><li>The form looks less helpful than before, without a reason</li><li>The result depends on the upload order: fasta last empties `genome` too</li><li>Its browser tests contradict it at this head</li></ul> |

## 2. A note when two inputs hold the same dataset

An input says that another one holds the same dataset, whoever chose it. **Not here; worth its own issue, for `dev`.**

| Pros | Cons |
| --- | --- |
| <ul><li>Covers finding 1 of the [thermo-nuclear review](thermo_nuclear_review.md), and datasets chosen twice by hand or by mistake</li><li>Useful next to the empty inputs</li></ul> | <ul><li>A new feature in both forms</li><li>Sometimes the same dataset is right, and then the note is noise</li><li>The run isn't blocked, so it only helps those who read it</li></ul> |

<details><summary>What it would take</summary>

- **Simple form:** compare the values in `formData` and pass the repeated input names down, as `stepsNotMatchingRequest` does for the rerun badge.
- **Expanded form:** there is one `FormDisplay` per step, and the values are kept outside Vue's state on purpose. It needs a second, reactive record of the data values. It also has no title badges.
- **Converted datasets:** the values have an id but no hid, so a dataset and its existing conversion look different. The options would have to be searched.

</details>

## 3. `get_initial_value` ignores the collection type

The API can send a collection that the input doesn't offer. **Own issue.**

| Pros | Cons |
| --- | --- |
| <ul><li>A real bug</li><li>The docstring of the helper could be shorter</li></ul> | <ul><li>Nobody sees it in the run form: `FormData` takes the first option instead</li><li>The value is also used when a tool request leaves out a collection, so it changes which collection a tool runs on</li><li>Open question: may the default be a collection that is mapped over?</li></ul> |

## 4. Keep a chosen dataset that isn't in the first 50

**Real, by reading the code**, and the performance check measured the last step in Vitest. Not tried in a browser. **Own issue and branch, also for 26.2.**

1. The history has more than 50 datasets that fit. The user scrolls or searches, and picks an older one.
2. The history changes, for example because a job finishes. `WorkflowRun.vue` loads the form data again, with the first 50 options only.
3. `FormData` doesn't find the chosen dataset and takes the first option. The input now holds the newest dataset, with a tick.

A landing request with an older dataset has the same problem when the form opens, and nothing shows it. A rerun does too, but the simple form marks the difference. Inputs emptied by this branch become empty instead, which is safe.

| Pros | Cons |
| --- | --- |
| <ul><li>Replaces the user's own choice without a word</li><li>Same lines of `FormData.vue`</li></ul> | <ul><li>Another cause: paging, not repeated inputs</li><li>Changes tool forms too</li><li>Needs its own decisions and tests, and would delay this fix</li></ul> |

<details><summary>Why not a quick fix here</summary>

- **Only leaving the input empty** is one condition, but the user would lose the choice on every history change. It would also empty collection inputs whose value isn't offered, so scope 3 has to come first.
- **Keeping the choice** is the right fix. `FormData` can remember a picked option in `keepOptions`, as it already does for a dragged dataset that isn't listed. To decide: what happens if the chosen dataset is deleted.
- **Rerun and landing values** have only an id. The name must come from the server, for example as a `pinned` option.
- `fetch_import_failures_26_2` changes the same part of `FormData.vue`.

</details>

## 6. Tool forms with several data inputs

**No, decided already.** They have no tick, and other fields such as column lists need a dataset to show their choices. Tool steps in the expanded form stay too.

| Pros | Cons |
| --- | --- |
| <ul><li>The same rule everywhere</li></ul> | <ul><li>Many tools would open half empty</li><li>Much larger change in behavior</li></ul> |

## 7. Smaller

Drop collections, or compare by id instead of hid. **No.**

| Pros | Cons |
| --- | --- |
| <ul><li>A few lines less</li></ul> | <ul><li>10 of the 21 IWC workflows in the issue repeat a collection, not a dataset</li><li>By id, a fasta file counts as repeated until it has been converted once, and then no longer</li></ul> |

## Mentioned only

- Removing `enable_unique_workflow_defaults` goes to `dev`.
- The expanded form ignores rerun values: #24176, own branch.
- The server's tag filter is looser than the form's (initial review, finding 3): older, own fix.
