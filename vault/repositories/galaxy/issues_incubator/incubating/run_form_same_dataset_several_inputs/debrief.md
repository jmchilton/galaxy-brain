# Debrief: one dataset in several inputs of the run form

## Result

The finding in [raw.md](raw.md) is right. Checked on 2027-01-02:

| What | How | Where |
| --- | --- | --- |
| Two tabular inputs start on the same, newest dataset. A fasta input beside them starts on the fasta file. Two list inputs start on the same list | [reproduce_api.py](reproduce_api.py), a real server ([result](result_dev.json)) | `dev` (`f7bed96c7b2`) and 25.1 |
| The run with these inputs is accepted, both jobs are `ok`, no message. The output has the same table twice | Same script | Same |
| `enable_unique_workflow_defaults: true` changes nothing | Same script with the option on | Same |
| The simple form keeps both choices and ticks them as "Step is populated". The expanded form keeps them without a tick | [reproduce_form.test.js](reproduce_form.test.js), the real form components with the answer of that server | `dev` |
| The form also picks the first dataset itself if the server sends none | Same test with the values removed | `dev` |
| A full run in the browser with a wrong heatmap at the end | The guide's runs, see [raw.md](raw.md) | 26.2 rc1 |
| 26.0, 26.1 and 26.2 have the same code | Read | |

On 25.1 the server takes the history from the browser session, which a test with an API key doesn't have. For that run, one line in a copy of 25.1 passed the history on.

The IWC numbers come from [count_iwc_inputs.py](count_iwc_inputs.py), at IWC commit `dd51e500` (2026-12-18). 11 workflows have two required dataset inputs with a declared format in common, and 10 others have two required collection inputs of the same type. A collection input without a declared format accepts any format, so these count. Another 30 have two dataset inputs of which at least one declares no format. Those aren't counted, since their formats come from the connected tools.

## Bug or design?

**Filling an input with the newest dataset is a design choice,** and an old one. It's in the 2011 description of the option, and browser tests rely on it or work around it.

**Filling several inputs with the same dataset was seen as a problem in 2011 already.** An option to avoid it came in `cdb1b47d8f1`, off by default. It lost its effect in July 2016, when the run form was rewritten (`7b2d71e86ee`, `4d6754f4a4e`). The commit says "for now". No reason is given, and no discussion was found.

**The closest decision is recent.** [#25255](https://github.com/galaxyproject/galaxy/pull/25255), merged for 26.2 on 2026-12-08, leaves required text parameters with a list of choices empty, because a ticked first choice led to wrong results without a warning. It doesn't mention datasets. It kept tool forms as they are.

So the issue doesn't ask to drop the preselection. It asks for an exception where the form can tell that its choice is doubtful.

## Duplicates

None in Galaxy's issues and PRs, open and closed, or in the galaxy-brain records. Nearby:

- [#11136](https://github.com/galaxyproject/galaxy/issues/11136), open: **Expanded workflow form** resets the inputs to the automatic choice. Two people ran workflows on wrong data or lost time. Another cause, the same trap.
- [#24176](https://github.com/galaxyproject/galaxy/issues/24176), open, with a branch: the same on a rerun in the expanded form.
- [#12930](https://github.com/galaxyproject/galaxy/pull/12930), merged 2021: authors can limit an input to datasets with a tag. This avoids the problem, but no IWC workflow uses it.
- [#24986](https://github.com/galaxyproject/galaxy/pull/24986), merged for 27.0: an input with a default file starts on that file, not on the newest dataset.
- [#7468](https://github.com/galaxyproject/galaxy/issues/7468), open: choose between dataset and collection automatically.

## Oldest release

25.1, the oldest supported one. By the history of the code, since 2016, and before that with the option off.

## Choices for John

1. **What should happen when inputs would share a dataset?** Leave them empty (proposed), keep the choice and add a note, or give the second input the next dataset, as the old option did.
2. **Leave all of them empty, or only the second?** All (proposed). With only the second one empty, the first still holds a guess with a tick.
3. **26.2 or `dev`?** 26.2 (proposed), together with #25255. Older releases would work too: an empty dataset or collection input already blocks the run there when the form loads (checked with `FormDisplay` on 25.1, 26.1 and `dev`). `validateOnLoad` from #25255 is only needed for other inputs, such as text. But they lack `default_to_first_option`.
4. **The old option:** remove it on `dev` (proposed), in the same PR or its own. It's also in the answer of `/api/configuration`, and a test expects it there.

## For the implementer

- `FormData.vue` has to respect `default_to_first_option: false`. Otherwise it fills the input again, also each time its options change.
- Rerun and landing values are put in by the simple form after the server's answer, so they win. The expanded form ignores them (#24176). They need a test.
- Formats alone don't decide: with implicit conversion, a fasta file is also offered to a tabular input. Compare the chosen items.
- Some browser tests may rely on the preselection with two inputs. Run `test_workflow_run.py`.
- Open PRs that touch the same files: #25546, #24786, #25498. `fetch_import_failures_26_2` changes `FormData.vue` too.
- Tool forms start two inputs on the same dataset too (checked with "Compare two Datasets"). The proposal leaves them alone.

## Review

A fresh subagent checked the proposal against the code of all five branches, the cited PRs and the IWC workflows, and edited it. It found no duplicate and agrees with the approach. It corrected one wrong claim: releases before 26.2 also block a run with an empty dataset input. It replaced one IWC example, whose author allows the same file in both inputs.

The proposed fix itself hasn't been tried.
