# Sample sheet RNA-seq: sources

## Status

**Neither IWC pull request is merged as of 2026-12-23.** No workflow on IWC `main` uses sample sheets yet.

- [iwc#1583](https://github.com/galaxyproject/iwc/pull/1583) `rnaseq-de-sample-sheet`: open and approved. Runs DESeq2 from count tables, a sample sheet and a design formula. Here the sample sheet is a **tabular file**.
- [iwc#1584](https://github.com/galaxyproject/iwc/pull/1584) `rnaseq-pe-de`: draft, waiting for #1583. Goes from paired FASTQ files to DESeq2 results. Here the sample sheet is a **`sample_sheet:paired` collection**. Its test ran 128 jobs.

Both are by Marius van den Beek. Their READMEs and test files are the best description of inputs and expected values.

## Data

- Zenodo [14056162](https://zenodo.org/records/14056162) (CC BY 4.0): four yeast count tables of about 70 KB, a 10 MB GTF, FASTQ files subsampled to 5%, and `sample_table.tabular`.
- Zenodo [13987631](https://zenodo.org/records/13987631): the same reads and GTF without the count tables. Used by #1584.
- SRR5085167 and SRR5085168 are wild type. SRR5085169 and SRR5085170 have the CHD1 gene deleted. They belong to ENA study PRJNA356619 (GEO GSE90997), published as Lee et al. 2017, [doi:10.1093/nar/gkx321](https://doi.org/10.1093/nar/gkx321). The Zenodo records say 2011, which is wrong.

## Known problems

- **The batch column is not supported by the data.** The test sheet assigns `b1` and `b2` to the replicates, but all four samples were sequenced on one flow cell and lane, and the archive records mention no batch. Don't present these labels as real.
- **Two replicates of 5% of the reads.** Fine for learning the steps, weak for conclusions. The workflow test uses an adjusted p-value threshold of 0.1.
- **Tool versions.** The workflow file in #1583 needs DESeq2 `2.11.40.8+galaxy8`. Its description still says `+galaxy7`.

## Related Galaxy work

- 26.2 shows a selected sample sheet's columns and values in the run form ([galaxy#25256](https://github.com/galaxyproject/galaxy/pull/25256)).
- Background: `vault/research/Component - Collections - Sample Sheets Backend.md` and `vault/research/PR 19305 - Implement Sample Sheets.md`.
- Sample sheet wizard on `release_26.2`: `client/src/components/Collections/SampleSheetWizard.vue`.

## Existing coverage

- GTN `transcriptomics/ref-based` teaches RNA-seq and DESeq2 in depth, and `rna-seq-counts-to-genes` starts from counts. A search of the GTN transcriptomics tutorials found no mention of sample sheets.
