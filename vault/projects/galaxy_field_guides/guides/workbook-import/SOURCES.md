# Workbook import: sources

## Existing work

- **Narrated examples.** `jmchilton/galaxy` branch `test-stories-rebased-20260318` @ `76ccbddc52a`, under `lib/galaxy/selenium/stories/data/`: `upload.py` (narration and UI steps), `fragments/workbook_column_mapping.md` (header reference), and `examples/workbook_example_{1..4}.tsv`. This was Galaxy PR #21199, closed 2026-09-30.
- **Not on `selenium_stories_core`.** That branch (Galaxy PR #24137, open draft) carries only the story-writing core. The tutorial narration was left out of its scope. See `vault/projects/playwright/TEST_STORIES_RESCUE.md`, pieces F and G.
- **Tests on dev.** The `workbook_import` branch is merged. Its tests exercise the same workbook flows in the current interface and can become the replay scripts for the guide. See `vault/repositories/galaxy/branches/merged/workbook_import/`.
- **Implementation on `release_26.2`.** `client/src/components/Collections/BuildFileSetWizard.vue`, `client/src/components/Collections/wizard/`, and `lib/galaxy/model/dataset_collections/rule_target_column_specification.yml` for the recognized column headers.

## The four examples

1. Plain datasets with name, URL and genome (PRJDA60709, soil amplicon sequencing).
2. A simple list, with sample identifiers (same data).
3. A list of read pairs (PRJDB3920, *Vibrio* phage DNA).
4. Nested lists with paired data, mouse ChIP-seq by mark and replicate.

Examples 1 to 3 use Zenodo record [3263975](https://zenodo.org/records/3263975) (CC BY 4.0, 20 FASTQ files of 6 MB or less).

## Known problems

- **Example 4 cannot be used as it stands.** The narration says its 12 files are several gigabytes each, and they come from the ENA FTP site instead of Zenodo. It also labels a histone mark `H3K4me27`, which does not exist. ENA lists the mark as H3K27me3, and shows that its two replicate labels are swapped.
- **Wrong genome.** Examples 1 and 3 set the genome to `dm6`, which is *Drosophila*. Neither dataset is from a fly.
- **Interface drift.** The narration dates from March 2026, before the 26.2 upload redesign. Check every label.
- **Two importer bugs.** Rows after a blank row are silently dropped, and numeric sample names fail in Excel files. Both are reproduced and described in [`blockers/`](../../blockers/).
- **No analysis.** The examples stop once data is loaded, so the guide needs a biological reason to load it and a result to look at.

## Existing coverage

- GTN `galaxy-interface/upload-rules` uses the same Zenodo record and teaches the rule builder. A search of it found no mention of workbooks. `upload-rules-advanced` and `collections` are also related.
