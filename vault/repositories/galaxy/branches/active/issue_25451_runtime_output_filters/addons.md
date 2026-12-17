# #25451: the base and two optional add-ons

John asked for one base implementation plus two optional add-ons, each on its own branch. This page compares them, for him to decide what goes forward. Nothing was posted to the issue.

| Branch | Stacks on | Head | Record |
|---|---|---|---|
| Base: `issue_25451_runtime_output_filters` | #25260 (`2920c747ec5`) | see [index](index.md) | [index](index.md) |
| A, declared ext: `issue_25451_declared_ext_filters` | base | `75696b0eb2a` | [record](../issue_25451_declared_ext_filters/index.md) |
| B, asserted outputs: `issue_25451_asserted_outputs` | base | `d2920ab2061` | [record](../issue_25451_asserted_outputs/index.md) |

A and B were built on the base before its re-scope, then rebased onto it at `a54ca1db46b`. The base's later commits are tests and hardening, so a further rebase should be mechanical.

## The reference case: dada2 `removeBimeraDenovo`

In IWC `dada2_paired`, step 16 is `dada2_removeBimeraDenovo` 1.38.0+galaxy1. It has three outputs, filtered on `unqs.ext == "dada2_sequencetable"`, `unqs.ext == "dada2_uniques"` and `unqs.ext == "dada2_mergepairs"`. `unqs` connects only to `makeSequenceTable`'s `stable`, which is declared `format="dada2_sequencetable"`. It has no `format_source`, no filter, no `when` and no post job actions.

| | Editor offers | Run (unmapped) |
|---|---|---|
| dev today | all three, with nothing marking them: the editor has no dataset, so reading `.ext` raises, and a filter that raises keeps its output | the job decides; only `stable_sequencetable` is created |
| Base | all three, unmarked (only the tool form's outputs preview says elements may be null) | the job decides; only `stable_sequencetable` is created |
| Base + A | `stable_sequencetable` only | same |
| Base + B | all three; the author can mark `stable_sequencetable` required | same, but a job that dropped it would fail |
| Base + A + B | `stable_sequencetable` only; marking it required is redundant but harmless | same |

On the base alone, `stable_uniques` and `stable_mergepairs` are false flags: offered although no run produces them. Nothing in IWC connects to them, so nothing breaks; the cost is a noisier editor. A subagent scanned the tool repos IWC uses. Step 16 is the only IWC step whose output filter reads an input's `.ext`, and no IWC filter reads `.metadata`, `.name` or `.datatype`. The scan covered tool main branches, not the pinned versions.

## Base

**What it adds.**

- Output filters are decided KEEP, DROP or RUNTIME. Reading an input whose value is known only when the job runs makes the filter RUNTIME. That covers connected inputs, mapped-over or batched inputs, dataset step defaults, and parameters set at runtime.
- The editor hides only DROP outputs.
- A mapped step creates collections for KEEP and RUNTIME outputs. Jobs that drop a RUNTIME output fill their element with a null (#25260).
- The re-scope added three pieces:
  - the outputs preview's `elements_may_be_null`;
  - the editor sends a step's connections and refreshes outputs when they change;
  - a parameter's step default counts as a known value.

**False flags it leaves.** A RUNTIME output is offered, and in the preview marked as possibly null, even when every run would produce it, or none would. That happens in three cases:

- **The filter reads a connected dataset's `ext` and the upstream format is fixed.** This is dada2, and it is what A fixes.
- **The filter reads a connected parameter whose value is in practice constant.** Neither add-on fixes this.
- **A mapped step has an output that every element keeps.** The collection is created as usual, but the tool form's preview still says elements may be null. Only B lets the author state otherwise.

The false flags cost a noisier editor and, in the follow-up typing work, `list<dataset?>` where `list<dataset>` would be right. They never break a run: an offered output either exists or is a null element.

**Cost.** About 1,800 changed lines on top of #25260, including client work and tests. The whole-re-scope review suggested three stacked PRs: core plus step defaults, the preview, then editor connections.

## Add-on A: decide filters on a connected dataset's `ext` from the declared format

**What it adds.** When a connected dataset input comes from a tool output whose format is always the same, a filter reading `ext` or `extension` decides now. All of these must hold:

- the upstream output has no `format_source`, `change_format`, format `<action>`, output filter or ChangeDatatypeAction;
- its format isn't `input`, `data`, `auto` or `_sniff_`;
- the upstream step is a non-expression tool step with no `when`;
- the input has a single connection and no step default;
- the consumer accepts the format without conversion.

Any other read of that input still makes the filter RUNTIME. In dada2 the editor offers only `stable_sequencetable`. For a mapped step, collections are created only for kept outputs.

**Cost.**

- About 120 lines of library code. It adds a stand-in dataset class, `fixed_output_format` next to `determine_output_format` (which it must mirror), a lookup of upstream tools, and one parameter threaded through the execution tracker.
- To stay consistent while editing, A needs more client work on top of the base's re-scope. Each output in the editor would report its fixed datatype, and the client would send it with each connection. Otherwise a form edit or connection refresh falls back to the base's behaviour, which offers a superset. Since the base now refreshes a step whenever its connections change, the editor switches between A's decision and the superset often; without that client work this is visible.

**What happens when the declared format is wrong.** The editor and the mapping plan decide from the declared format; each job's filter sees the real dataset. They differ only when something changes the ext before the downstream job is created:

- the user changed an intermediate output's datatype, during a paused or long-scheduling invocation;
- the job cache copies a changed ext;
- a tool's `galaxy.json` sets `ext`;
- a ChangeDatatypeAction was added in the run form, which the editor can't see. At invocation, A counts it and creates more collections, the safe direction.

Then:

- **A job drops an output whose collection exists:** the element is a null. That is harmless.
- **A job keeps an output that has no collection:** the job creates a hidden dataset that is in no collection, an orphan. Downstream steps never see it. An API test pins this as a known limitation.

**Value.** One IWC step, unmapped, so the change shows only in the editor. The reviewer judged it marginal against the code and the failure modes. Several tools outside IWC also filter on `.ext`: seven mothur tools, `cshl_fastq_to_fasta`, liana, squidpy_graph, dnaapler, ampligone, imagemagick convert and kraken_binarize.

**Does A belong in the issue's "Deciding which filters depend on runtime" section?** My recommendation: no, keep it as a follow-up. The issue's rule ("anything known only at runtime is unknown") is simple and always safe; A trades that for one IWC step and a new failure mode. If John wants it, it fits as an optional refinement under that section: "a connected dataset whose upstream format is fixed counts as having that `ext`".

## Add-on B: authors assert that an output must be present

**What it adds.**

- **Storage.** An `AssertOutputPresentAction` post job action on a step output. It round-trips in `.ga` files, and in gxformat2 through step-level `post_job_actions:`.
- **Enforcement.** It is checked when a job is created, before real post job actions. If a filter or `when` drops an asserted output, that job, or that element's job in a mapped step, is created failed with a message naming the filter. Its outputs are errored datasets, not nulls, and downstream jobs fail on the errored input. A mapped step always creates the collections of asserted outputs.
- **Editor.**
  - A "Require output" toggle on tool steps.
  - Asserted outputs are always offered.
  - A step error if an asserted output's filter is already decided DROP, or if the output doesn't exist.
  - A step error for a model operation step with `when` and an assertion. Those steps fail the whole invocation before any job is created.
- **Reruns.** A rerun of a failed workflow job keeps its step's assertions, and the remap skips outputs the new job lacks.
- **Out of scope.** Outputs missing after the job runs: discovered collections that find nothing, and `from_work_dir` files never written.

**Cost.**

- About 250 lines of library and client code, plus 450 or more lines of tests. No database or API schema change.
- The widest change threads `asserted_outputs` through seven tool action `execute` signatures, next to `skip`.
- The `out:` shorthand (`out: {x: {assert_present: true}}`) needs three changes in gxformat2. Until then planemo and other gxformat2 tools strip it. The step-level `post_job_actions:` form is lossless.

**Value.** B turns a possibly null output into a guaranteed one, chosen by the author. A run then fails loudly at the element that broke the promise, rather than passing nulls downstream. It is the runtime half of the `list<dataset?>` typing in the [incubator record](../../../issues_incubator/incubating/editor_lists_of_optional_datasets/index.md): an asserted RUNTIME output is the one that would type as `list<dataset>`. It doesn't remove the base's false flags by itself; the author has to mark each output.

## A + B together

A and B are independent; each touches `get_all_outputs` and the editor's decision in a small way.

- A turns some RUNTIME outputs into KEEP or DROP while editing. Fewer outputs then need an assertion.
- B's editor check uses the same decision, so with A it catches more contradictory assertions while editing rather than at runtime. In dada2, asserting `stable_uniques` would be an editor error with A, and a failed job without it.
- Neither depends on the other. Rebasing one onto the other should be mechanical.

## Rebasing

Both add-ons were rebased onto the re-scoped base at `a54ca1db46b`.

- **A:** `output_filter_state`, now a module-level function, carries both the base's parameter step defaults and A's declared formats. Forms and refreshes build modules from `from_dict` with no step, so they fall back to treating dataset inputs as unknown.
- **B:**
  - It shares the base's `unbuilt_collection_type` and default naming for outputs that weren't built.
  - Its refresh requests send `post_job_actions`, so asserted outputs stay offered after a refresh.
  - An asserted output isn't marked `elements_may_be_null`, because a job that drops it fails instead.
  - Open gap: undo or redo of a "Require output" toggle doesn't rebuild the step.

## Recommendation

- Take the base, split as the whole-re-scope review suggests.
- Take B if per-output guarantees are wanted before `list<dataset?>` typing exists. It is the add-on with clear value outside IWC, and its main open question is the gxformat2 key name.
- Hold A. It helps one unmapped IWC step, needs further client work to stay consistent while editing, and adds a way to end up with orphan datasets.
