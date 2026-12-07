# Debrief

Prepared 2026-12-07 against dev `e83c8bfe8e5`. One subagent review round. Nothing was run in Galaxy this round; runtime evidence is from [raw](raw.md), on #25260 `399a4617d86`.

## Recommendation

Post, after #25260 merges and #25201 reaches dev, and once John accepts the trade-off below. No duplicate found.

## Trade-off to decide

#25201 (merged to release_26.2 on 2026-12-07) stopped workflow steps from creating collections no job fills. "Always create the collection" brings them back, filled with nulls: a step connected to the wrong `fastq_to_fasta` output would run on nulls instead of failing with `output_not_found`. The alternative "create if any job keeps it" avoids this, but leaves the collection's existence dependent on data.

## Changed from raw

- Dropped the tool vs. workflow table: with #25201 the first element decides in workflow steps too.
- Added the #25201 trade-off to Consequences.
- Review: fixed the `input_1.ext` filter; ImageMagick's collection would hold empty lists, not nulls; dropped an unsupported claim about why #7466 hid outputs; noted the filter suggested in #10006 isn't handled.

## Changed afterwards

2026-12-07, at John's request, in gx_reviews: the editor task now types mapped outputs as `list<dataset?>`. Added its details and the cost of flagged connections, and replaced the "mark optional" alternative. Not re-reviewed.

The "Today" column was run against the editor's `terminals.ts` in vitest (#25260 head), using a fixture with the same inputs as Filter null. The proposed column isn't built.

## Not verified

- #25201 and #25260 together. Before filing, rerun the example in both orders, and `output_filter_by_element` in a workflow.
- The editor in a browser (API only).
- ImageMagick, vg giraffe, and `dada2_paired` (from reading; `assignTaxonomyAddspecies`'s `seqs` is required).
