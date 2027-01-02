# Initial review

Run via opus. Nothing had to be fixed. One small change came out of the merge conflicts it lists: the server now collects the inputs after its loop, so that part no longer conflicts with `dev`.

Not acted on:

- **The server decides for a fresh form, not for the one that is open (finding 1).** Left for the scope evaluation and for John.
- **Tags are matched differently by server and form (3).** Older than this branch, needs its own fix.
- **A dataset that only fits after conversion counts like a direct match (4).** As decided for this branch. A question for John.

<details><summary>Full review</summary>

Reviewed `origin/release_26.2...HEAD` (`6738a45b282`, `6619af40363`) by reading the code. No tests or servers were run.

**Verdict:** correct and in the right place. No blocking findings. Finding 1 needs a decision (accept or fix). The others need no code change here.

### Findings

#### 1. Medium: the server decides for a fresh form, not for the form that is open

`lib/galaxy/managers/workflows.py:874` (`_unset_repeated_initial_data`), with `client/src/components/Workflow/Run/WorkflowRun.vue:236` (reload on each history update) and `client/src/components/Form/composables/useFormState.ts:166` (`syncNodeAttributes`).

On a reload, the form keeps its own values and takes the new options and the new `default_to_first_option`. The server doesn't know those values, so its count can be wrong for an open form.

**a) An input stays empty although nothing else holds its dataset.** Realistic, because people upload while the form is open:

1. Open a workflow with `table` (tabular) and `genome` (fasta) in an empty history.
2. Upload `1: t.tabular`. `table` starts on 1.
3. Upload `2: g.fasta`. Galaxy can convert it to tabular, so for the server both inputs now start on 2, and both get the flag.
4. `table` keeps 1. `genome` stays empty. Before this branch it was filled with 2, which was right.

The cost is one more choice. The run is blocked, never wrong.

**b) An empty input is filled with a dataset that another input already holds.** Rarer. It needs two inputs where one accepts more formats than the other:

1. `any` (any format) and `table` (tabular), history `1: t.tabular`. Both start empty.
2. The user picks 1 for `any`.
3. `2: reads.bam` arrives. For the server, `any` starts on 2 and `table` on 1, so the flag is gone.
4. `table` is filled with 1 and ticked. Both inputs now hold 1.

The same can happen with a landing request that sets `any` to 1 when 2 is already there. The proposal says "If a landing page sets only one of the inputs, the other stays empty". That holds only if the server also counts the two as repeated.

**Recommendation:** accept both and say so in the PR text. (b) is what the form did before, so it isn't a regression. A full fix has to compare the values the form holds. The expanded form has one `FormDisplay` per step, so that would be a new mechanism across both forms, and too much for 26.2.

#### 2. Low: merging forward to `dev` conflicts in three files

A trial merge with `origin/dev` (`f7bed96c7b2`) conflicts in `managers/workflows.py`, `FormData.vue` and `FormElement.vue`. Both sides must be kept:

- **`workflows.py`:** keep `data_input_dicts.append(input_dict)` and the `default_location` block from #24986. Their order doesn't matter, because the count runs after the loop. An input with a default file then has no value, so it isn't counted and keeps its default file.
- **`FormData.vue`:** the condition becomes `!acceptsEmpty.value && props.defaultToFirstOption`. `FormSelect` needs both `acceptsEmpty` and `default-to-first-option`.
- **`FormElement.vue`:** keep both new props.

**Recommendation:** note it in the branch record for whoever merges. No change here.

#### 3. Low: tags are matched differently by server and client (existing)

The server's tag filter ignores case, and `gsm` also matches `gsm:v1` (`lib/galaxy/model/tag_filter.py:42`). `FormData.vue` then keeps only options with exactly that tag. So the first option the server sees may not be the first one shown, and `_initial_data_item` can count the wrong one. This needs a tag filter on an input and such a tag on the newest dataset.

**Recommendation:** leave it. The mismatch is older than this branch and belongs in its own fix.

#### 4. Question for John: a convertible dataset counts as much as a direct match

If the fasta file is the newest item, a tabular input and a fasta input both start empty, although fasta clearly belongs in the second one. If the tabular file is the newest, both are filled. So the result depends on the upload order. This follows the proposal and has a test, so it isn't a bug. Reviewers may still ask.

**Recommendation:** keep it, and mention it in the PR text. Preferring direct matches would be a new rule for guessing, and the tabular input would still hold a converted fasta file.

### Checked, no problem

**Does `_initial_data_item` match the form?** Apart from finding 3, yes:

- **Order:** both queries sort by hid, newest first, and the options are sorted by hid again. The first option is what `FormData` falls back to.
- **Collections by type:** `get_initial_value` ignores the collection type and the column definitions, but the options don't. Using the first option instead of `value` is right.
- **Map-over:** a collection can be listed twice, direct and mapped over, with the same hid. It counts as one item.
- **Conversions:** an implicit conversion gets the hid of its source (`HistoryDatasetAssociation.copy_attributes`). A conversion the user starts is a separate item with its own hid, and counts as one.
- **Paging:** loading more only adds options at the end. If the first page has no match, the form shows nothing and the input isn't counted.
- **Dataset and collection inputs** are never mixed up, since the source is part of the key.
- **No value** means optional (or a default file on `dev`), so those are skipped.

**Reloads:** flag and options change in the same step, so there is no moment in which the form fills a flagged input. Values that are still offered stay, whether chosen by the user or by the form. If a dataset is deleted, its input becomes empty or falls back to its first option, depending on the new flag.

**Rerun and landing values that aren't offered:** they were silently replaced by the newest item. A flagged input now stays empty and blocks the run, which is better. Inputs without the flag behave as before. This includes values beyond the first 50 options, for reruns and for the user's own choice after a reload. That is an older bug and worth its own issue.

**Other users:** in the client, only `WorkflowRun.vue` reads `style=run`. `FormData` is used only through `FormElement`, and no tool parameter of type data sends the flag, so tool forms and tool steps are unchanged. Inputs of subworkflow steps are never data inputs. `issue_24176_rerun_full_form_prefill` seeds only tool and subworkflow steps on the server, so the count doesn't touch its values.

**Existing browser tests:** the ones with two required data inputs of the same kind choose both. I found none that relies on the repeated choice. The removed `validation_error` selector has no other user.

**Place and reuse:** the decision needs all inputs, and `_workflow_to_dict_run` is the only place on the server that has them. The parameter class, used in #25255, sees only itself. The branch reuses that PR's key and prop name, so there is one concept for both kinds of input. The two helpers are small and typed.

**Tests:** they cover the API, both forms, landing and rerun, and the one unit test checks a reload. Nothing was weakened. No additions needed.

No security concerns.

</details>
