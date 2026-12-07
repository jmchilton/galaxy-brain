# Context: will John be happy with #25260?

For John; not posted. Head `399a4617d86`, 2026-12-07. Claims marked *ran* come from throwaway API/workflow tests on SQLite with default config; the rest is from reading.

## Verdict

Mostly yes. #25260 is the model John argued for on [#24155](https://github.com/galaxyproject/galaxy/pull/24155), applied to mapped outputs, and is a better direction than #24613. It is not the whole model: which collections exist still depends on accidents, and a null still reaches downstream tools as a file containing `null`.

## John's yardstick

From John's 2026-10-15 comments on #24155 (the second is mostly pasted Codex output):

1. "Do we really want a semantic difference" between a filtered output and a skipped one?
2. Skipped or deliberately absent outputs supply null; mapped positions stay (`[A, null, C]`) until an explicit operation removes them.
3. Get [#23676](https://github.com/galaxyproject/galaxy/pull/23676) in first, "lest we lock in semantics we don't want to support".
4. Workflows need a semantics document to point at (#22200).

| Yardstick | #25260 |
|---|---|
| Filtered = skipped | Yes for mapped elements. Unmapped filtered outputs are still absent (#24155), so an optional numeric input gets its default unmapped and an explicit null mapped. |
| Positions stay | Yes when the collection exists. Filter null removes the placeholders (*ran*). |
| `[]` is not null | Partly. A dropped discovered list becomes `[]`, which can't be told from a tool that found nothing. |
| Don't lock in semantics before #23676 | It does lock one in (per-element filter = null), but the one John wanted. |
| Semantics document | Not touched. |

## Against #24613

#24613 lets the model store carry empty elements. The holes then remain in the database, and on the merge-base a mapped consumer of one fails the whole invocation with `'NoneType' object has no attribute 'find_conversion_destination'`, a path #24613 doesn't touch (*ran* on the merge-base, not on #24613).

One thing may favor #24613: reducing consumers skip holes. On the merge-base the reduce job's command wrote `a` before the job failed in export. On #25260 the same step writes `a\nnull` with state ok, and with the dropped element first, `nulla` as `expression.json` in `failed_metadata` (*ran*). A loud failure becomes a quiet wrong answer unless the author adds Filter null. `when`-skipped steps already do this. nekrut's DADA2 workflow completed with #24613; mvdbeek has asked whether it does with #25260, and there is no answer yet.

## Against subworkflow_mapping (#23676)

Taken to be the "subcollection mapping branch".

- Complementary. The [2026-10-15 assessment](../23676/semantics-comparison-2026-10-15.md) said #23676 has no per-coordinate representation for a filtered output. #25260 supplies one, and it is the same `expression.json` leaf #23676 uses for a false coordinate.
- No new conflicts. Merging the two conflicts only in files #25260 doesn't touch (`modules.py`, `run.py`, `mypy.ini`, their tests, `parameter_steps.json`).
- More exposure after #23676: independent child steps run at more coordinates, so more per-element filters get evaluated.

## What's left

1. **Collection existence is still accidental** (*ran*). Run from the tool API, the first element decides: `[txt, tabular]` gives a `txt_only` collection, `[tabular, txt]` gives none and leaves the txt results as loose hidden datasets. In a workflow the planning check gets collection elements, `.ext` raises, and an error counts as "keep", so the collection always exists. That is what happens in #21251: every element is dropped, and the issue expected no collection. With #25260 it gets one full of nulls. The PR body covers only the first half.
   Not fixed on the review branch. "Drop the collection only when every job drops it", checked against the real datasets, was tried: the all-dropped workflow then fails with `output_not_found` when a required input is connected, so #21251's case works only because of the accidental "keep". Keeping the output when any job keeps it or its filter errors might fix the API order without that; untried, and the preview API expands only the first job.
2. **#24154 is still needed on dev** (*ran*). Its `test_skipped_mapped_step_filtered_output` fails on this head; the PR body's claim holds only when the collection already exists. The two conflict in `actions/__init__.py`, as the body says, and also `execute.py`.
3. **No workflow test** in the PR, although #21251 and the DADA2 report are both workflows. Added on the review branch (P2 2).
