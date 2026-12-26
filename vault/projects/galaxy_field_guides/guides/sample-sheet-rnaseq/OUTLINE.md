# Outline: Which genes change when yeast loses CHD1?

Checked 2026-12-23 against Galaxy `release_26.2` at `fe84c387a65`, iwc#1583 at `a80c138` and iwc#1584 at `458316e`. Nothing here has been run in Galaxy yet. Anything marked **unverified** needs a test run.

## 1. Pitch

Yeast cells missing the chromatin remodeler CHD1 were compared with normal cells by RNA-seq. The reader describes the four samples in a Galaxy sample sheet, runs one workflow, and gets a list of genes whose expression differs, with a volcano plot and heatmap. The guide is worth having because it teaches the choices that change the answer (which group is the reference, what counts as a replicate, where to set the cutoff), and because no GTN transcriptomics tutorial on sample sheets was found.

**Main path:** count tables, through a real sample sheet collection. About 20 short jobs. **Optional extension:** the same experiment from sequencing reads with #1584, added only after that pull request merges.

## 2. Metadata

```yaml
title: "Which genes change when yeast loses CHD1? RNA-seq from a sample sheet"
level: Introductory
time_estimation: 1H   # unverified, confirm in a timed run
questions:
  - Which genes change expression when yeast cells lose CHD1?
  - How do I tell Galaxy which sample belongs to which group?
  - What do the sign of a fold change and an adjusted p-value tell me?
objectives:
  - Describe an RNA-seq experiment in a Galaxy sample sheet
  - Choose a reference group and predict the sign of a fold change
  - Run a differential expression workflow and read its report
  - Explain what changes when the adjusted p-value threshold changes
  - Decide whether a design needs a second factor
key_points:
  - A sample sheet keeps each sample's description attached to its data
  - A fold change only has meaning once you know the reference group
  - Replicate numbers are labels, not batches
  - A threshold decides what goes on the list, not what is true
requirements:
  - type: internal
    topic_name: introduction
    tutorials: [galaxy-intro-101]
follow_up_training:
  - type: internal
    topic_name: transcriptomics
    tutorials: [ref-based, rna-seq-viz-with-volcanoplot, rna-seq-genes-to-pathways]
  # plus the field guides workbook-import (before) and notebook-to-workflow (after)
edam_ontology: [topic_3170, topic_3308, topic_0203]   # RNA-Seq, Transcriptomics, Gene expression
zenodo_link: "https://zenodo.org/records/14056162"
tags: [rna-seq, sample-sheet, deseq2, collections, yeast]
contributions: TODO
```

## 3. Biology and data

**Study.** Lee Y, Park D, Iyer VR. *The ATP-dependent chromatin remodeler Chd1 is recruited by transcription elongation factors and maintains H3K4me3/H3K36me3 domains at actively transcribed and spliced genes.* Nucleic Acids Research, **2017**. [doi:10.1093/nar/gkx321](https://doi.org/10.1093/nar/gkx321), PMC5499586. The Zenodo record links to the right paper but calls it "Lee et al. 2011". The guide must cite 2017.

**Samples.** ENA study PRJNA356619, GEO series GSE90997. All are strain background BY4741, grown in YPD at 30 °C to mid-log phase, paired-end, Illumina HiSeq 2500.

| Run | GEO title | Genotype in GEO | Label in the guide |
|---|---|---|---|
| SRR5085167 | WT_RNA_R1 | wildtype | `wt` |
| SRR5085168 | WT_RNA_R2 | wildtype | `wt` |
| SRR5085169 | delchd1_RNA_R1 | CHD1 deletion | `mut` |
| SRR5085170 | delchd1_RNA_R2 | CHD1 deletion | `mut` |

So `mut` means that the CHD1 gene was deleted, not that it carries a point mutation. The guide keeps the labels `wt` and `mut` so that results can be compared with the workflow's tests.

**The `b1` and `b2` batch labels are not supported by the data.** Neither the GEO sample records nor the paper mentions a batch. The read names in the four subsampled forward FASTQ files show one instrument, one run, one flow cell and one lane for every read (`HWI-ST1216:297:C7R41ACXX:3`). Sequencing batches are therefore ruled out. A culture or library-preparation batch can't be ruled out, but nothing records one. The labels exist to exercise the design formula in the workflow's tests. The guide does not use them.

**Files used by the main path**, all from Zenodo [14056162](https://zenodo.org/records/14056162), CC BY 4.0:

| File | Size |
|---|---|
| `SRR5085167.tabular` | 74,710 bytes |
| `SRR5085168.tabular` | 75,180 bytes |
| `SRR5085169.tabular` | 76,156 bytes |
| `SRR5085170.tabular` | 75,183 bytes |
| `Saccharomyces_cerevisiae.R64-1-1.113.gtf` | 10,588,901 bytes |

Each count table has a header line and 7,127 genes. The counts come from reads subsampled to 5%, which leaves only about 100,000 to 190,000 counted reads per sample. The extension also uses eight FASTQ files, 264 MB in total.

**New Zenodo deposit: none needed.** The guide's own workflow file and its test belong in a repository.

**Second factor.** The guide teaches this as a short paper exercise with samples that have a real one: the *Pasilla* knockdown study in *Drosophila* (GSE18508, Brooks et al. 2011, [doi:10.1101/gr.108662.110](https://doi.org/10.1101/gr.108662.110)). GEO records samples GSM461176 to GSM461182 as four untreated and three knockdown, three single-read and four paired-end. The GTN `ref-based` tutorial runs that two-factor analysis, so the guide links there. An alternative with real pairing is the airway study (PRJNA229998): four cell lines, each untreated and dexamethasone-treated. No ready-made count tables on Zenodo were looked for, so using it would probably mean a new deposit.

## 4. Outline

**The workflow the reader runs.** #1583 takes its sample sheet as a plain table, so its run form never shows Galaxy's sample sheet builder. #1584 has the builder, but starts from reads and has 17 inputs. The guide needs a small **companion workflow**, called "the guide workflow" below. It has to be built:

- Input `Sample sheet of count tables`: collection type `sample_sheet`, format `tabular`, columns `Condition` (text, required) and `Replicate` (integer, optional).
- Inputs `Gene annotation`, `DESeq2 design formula` (default `~ Condition`), `Reference level` (**required**, so that the reader must choose), `Adjusted p-value threshold` and `log2 fold change threshold`.
- Steps: *Sample sheet to tabular* with **Include column headers** on, *Convert sample sheet*, then #1583 as a subworkflow. #1584 uses the same two conversion tools.
- `Count tables have header` is fixed to yes. `Target level` and `Model coefficient` are not shown.
- Its own report, because Galaxy shows no report for a subworkflow.

### 1. Meet the experiment (5 min)

- **Does:** reads the sample table and writes down a prediction for one gene: how many CHD1 reads should the `mut` samples have?
- **Concept:** a biological replicate is a separately grown culture. Sequencing one culture twice doesn't add a replicate. GEO titles call these R1 and R2 but don't say how the cultures were prepared, so the guide says so.
- **Question:** the samples are numbered 1 and 2 in each group. Does `wt` 1 belong with `mut` 1? **Solution:** nothing in the record says so. The numbers are labels. They would only mean something if, for example, each pair had been grown on the same day.

### 2. Get ready (5 min)

- **Steps:** create a history named `CHD1 RNA-seq`. Open **Upload**, choose **Paste Links/URLs**, paste the GTF link, click **Add URLs**, set the type to `gtf` and start the upload. Then open **Workflows** and import the guide workflow.
- **Expected:** one green GTF dataset, and the workflow in the reader's list.
- **Agent check:** dataset state `ok`, extension `gtf`, MD5 `4acc763c343072dba17fcda96bdfe580`. The workflow has no missing tools.

### 3. Describe the samples (15 min)

- **Does:** builds the sample sheet inside the workflow's run form. Galaxy loads the count tables and attaches a condition to each one in a single step.
- **Concept:** a collection is a labeled folder that a tool can process as one item. A sample sheet is a collection that also carries a small table describing each sample. The description travels with the data, so nobody has to match a separate spreadsheet by hand later.
- **Steps:**
  1. Open the guide workflow's run form. At `Sample sheet of count tables`, click **Create**.
  2. Under **Select source**, choose **Pasted Table** and click **Next**.
  3. Paste the four Zenodo links, one per line. Click **Next**.
  4. In the grid, check that **Element identifier** shows the four SRR names without `.tabular`. Type `wt` or `mut` in **Condition** and 1 or 2 in **Replicate**.
  5. Set **Type** to `tabular` and **Collection Name** to `CHD1 samples`. Click **Import**.
- **Expected:** a sample sheet collection of four datasets, already selected in the form. On 26.2 a line below the input reads `Columns: Condition: wt, mut · Replicate: 1, 2`.
- **Agent check:** collection type `sample_sheet`, four elements in state `ok`, two column definitions, and rows equal to the table in section 3.
- **Look at the data:** open the collection and click **View Sheet**. Then open the four count tables and find `YER164W`, which is CHD1. The Zenodo files contain 12 and 27 reads in `wt`, and 0 and 0 in `mut`. The deletion is visible before any statistics.
- **Likely mistake:** typing `WT` in one row and `wt` in another. Galaxy accepts both and the summary line shows three conditions. DESeq2 then stops with "Multiple factor levels detected without explicit target_level specification" and lists the levels. **Recovery:** build the sheet again with matching labels. Choose **An Existing Collection** as the source, so nothing is downloaded twice.
- **Boundary with `workbook-import`:** this guide gives the four links and explains nothing about naming, pairing or nesting files. A box says: "Already have your files in a collection? Choose **An Existing Collection** and start at the grid." Anyone who needs help getting there goes to `workbook-import`.

### 4. Choose the comparison and run (10 min)

- **Concept: the design formula.** `~ Condition` means "explain each gene's expression by condition". It must use the column name exactly as written.
- **Concept: the reference.** The reference is what you compare *against*. Fold change here is `mut` divided by `wt`, on a log2 scale. Positive means higher in `mut`, negative means lower in `mut`, and −1 means half.
- **Steps:** select the GTF as `Gene annotation`. Leave the formula as `~ Condition`. Enter `wt` as `Reference level`, `0.1` as `Adjusted p-value threshold` and `0.5` as `log2 fold change threshold`. Click **Run Workflow**.
- **Why these thresholds:** they are the values in the workflow's tests, and they are looser than its defaults of 0.05 and 1. The guide says they suit a tiny teaching dataset and aren't a recommendation.
- **Question before running:** CHD1 has no reads in `mut`. With `wt` as reference, will its fold change be positive or negative? **Solution:** negative.
- **Expected:** all steps finish and the invocation has a **Report** tab with the sample table, significant genes, volcano plot and heatmap.
- **Agent check:** invocation completed with no failed jobs, and every labeled output exists and isn't empty.
- **Likely mistake:** entering `WT` as the reference. DESeq2 stops with "Reference level 'WT' not found in factor 'Condition'" and lists the available levels. **Recovery:** run again with `wt`.

### 5. Read one gene properly (10 min)

- **Does:** opens `DESeq2 Normalized Counts` and `Annotated DESeq2 results table` and follows PHO84 (`YML123C`), which encodes a phosphate transporter.
- **Expected values, from the first test in #1583:**

| Gene | Normalized counts, `wt` | Normalized counts, `mut` | log2(FC) | P-adj |
|---|---|---|---|---|
| PHO84 | 210.5, 180.4 | 48.6, 52.4 | −1.954 | 7.9e-11 |
| TEF4 | 313.8, 322.4 | 223.5, 199.2 | −0.585 | 0.097 |

- **Concept:** normalized counts are corrected for how deeply each sample was sequenced. In the raw tables TEF4 has *more* reads in SRR5085169 (340) than in either `wt` sample (237 and 311). That library simply has more counted reads. After normalization it has fewer.
- **Question:** work out PHO84's fold change from the four numbers. **Solution:** the `mut` average is about 50.5 and the `wt` average about 195.4. That is about 0.26, or roughly four times lower in `mut`, close to 2^−1.954.
- **Agent check:** match both rows against the patterns in the test file.

### 6. Swap the reference (5 min)

- **Does:** predicts, then opens the finished invocation, clicks the button titled **Rerun Workflow with same inputs**, changes `Reference level` to `mut` and runs it.
- **Expected:** PHO84 changes from about −1.95 to about +1.95 and its p-value stays the same. This follows from the definition, because the workflow applies no fold change shrinkage. No test covers it, so the first run must record the values.
- **Concept:** the biology didn't change, only the question. "PHO84 is up" is meaningless without "in what, compared with what".
- **Aside:** in #1583 a blank reference uses the condition of the first sample in the collection, so sorting samples can flip every sign. This is why the guide workflow requires a value.
- **Agent check:** same absolute log2 fold change and adjusted p-value for PHO84 in both runs, with opposite signs.

### 7. What the cutoff does (5 min)

- **Does:** goes back to the first run and finds TEF4 in `Significantly differentially expressed genes`.
- **Concept:** testing thousands of genes produces some small p-values by chance. The adjusted p-value controls for that. With a cutoff of 0.1, expect up to about 10% of the genes that pass it to be false alarms, on average. It isn't the chance that one particular gene is wrong. This workflow then also drops genes with a small fold change, so the 10% doesn't carry over to the final, shorter list.
- **Question:** would TEF4 be on the list at 0.05? Did its expression change? **Solution:** no, because 0.097 is above 0.05. Its measurements are the same. Only the rule for making the list changed. PHO84 stays on the list at either cutoff.
- **Question:** a gene isn't on the list. Is it unaffected by CHD1 loss? **Solution:** not necessarily. With two replicates and few reads, many real changes can't be detected. CHD1 itself has only 12 and 27 reads in `wt`. **Whether it makes the list is unverified** and must be filled in from the test run.
- **Agent check:** PHO84 and TEF4 are both in the filtered table. The tests don't state how many genes it holds.

### 8. When do you need a second factor? (5 min, no computing)

- **Does:** reads the seven-sample *Pasilla* table (treatment and library type) and chooses a formula.
- **Question:** you care about treatment, but some libraries were sequenced single-read and others paired-end. Which formula? **Solution:** `~ Library + Treatment`. In this workflow the last name is the comparison that gets reported.
- **Question:** what if every treated sample were paired-end and every untreated one single-read? **Solution:** no formula can separate the two effects. This has to be fixed when planning the experiment.
- **Question:** should our CHD1 sheet have a batch column? **Solution:** no. The record shows none, and inventing one from the replicate numbers would be wrong.
- **Then:** link to GTN `ref-based` to run this design.

### Optional extension: start from the reads (after #1584 merges)

- **Does:** builds the same sheet from eight FASTQ files with #1584 and compares its result with the main path.
- **Settings:** those in its test, including `sacCer3`, `stranded - forward`, featureCounts on, and the same thresholds.
- **Expected, from #1584's test:** PHO84 at about −1.89, a filtered table of 14 ± 3 lines including its header, and **TEF4 absent**.
- **Lesson:** TEF4 was just inside the cutoff and drops out when the counting route changes. PHO84 holds. Genes near a cutoff deserve caution.
- **Cost:** 128 jobs on usegalaxy.org. The pull request reports that DESeq2 steps began about 7 minutes after the start. Total time isn't stated, and busy servers will take longer.

## 5. Interpretation

**The reader can say:** in this small dataset, PHO84 RNA is about four times lower in cells without CHD1, and the evidence is strong by this test. CHD1 reads are absent from the deletion strain, as expected.

**The reader can't say:**

- That CHD1 directly controls PHO84. Losing CHD1 may act through other genes or through differences between cultures.
- That genes missing from the list don't respond.
- That this reproduces the paper. The authors used the full data with edgeR and limma, and their main findings concern histone marks and intron retention. With a false discovery rate below 0.05 and a fold change above 2, they reported no differentially expressed genes involved in RNA splicing.
- That two replicates are enough for a real study. Use more, and use all the reads.

## 6. Reuse

- **GTN tutorials to link:** `transcriptomics/ref-based` (from reads, two factors), `rna-seq-counts-to-genes`, `rna-seq-viz-with-volcanoplot`, `rna-seq-viz-with-heatmap2`, `rna-seq-genes-to-pathways`.
- **FAQs to embed** (all exist in `faqs/galaxy/` at `862a5e7`): `histories_create_new.md`, `workflows_run.md`, `analysis_differential_expression_help.md`, `analysis_results_may_vary.md`.
- **FAQs not to embed yet:** `workflows_import.md`, `workflows_report_view.md` and `datasets_import_via_link.md` describe labels or menus that differ from the 26.2 client source. Fix them upstream first.
- **Earlier work:** the READMEs, tests and report templates of #1583 and #1584, and the vault notes on sample sheets listed in `SOURCES.md`.

## 7. Testing plan

1. **Workflow test.** Add a Planemo test for the companion workflow with a `sample_sheet` input. Reuse the PHO84 and TEF4 checks from #1583's first test. Add runs for the swapped reference and the misspelled condition.
2. **Full walk-through.** An agent follows the published text in the browser on a 26.2 server with the exact tool versions. Time each section.
3. **Evidence saved:** Galaxy version, tool versions, workflow revision, invocation IDs and export, the sample sheet as JSON, the results tables, the report, and the two deliberate error messages.
4. **Screenshots, from a replayable script:** source cards, filled grid, column summary in the run form, **View Sheet**, report with volcano plot, and the two PHO84 rows with opposite signs.
5. **Fill the gaps:** size of the significant list, whether CHD1 is on it, the swapped fold change and the run time. Add these as workflow assertions before publication.

## 8. Problems and risks

- **#1583 is open and approved, not merged.** The guide needs its DESeq2, annotation, filter, plot and report steps, its output names and its test values. If input names, thresholds or the DESeq2 version change, sections 4 to 7 must be rechecked. If it is never merged, the companion can embed a pinned copy (MIT license), and the guide then maintains it.
- **#1584 is a draft.** Only the extension needs it. If it changes or stalls, the main path is unaffected. Its embedded copy of #1583 still uses DESeq2 `+galaxy7`, behind #1583's current `+galaxy8`.
- **The companion workflow doesn't exist.** Until it runs, the builder steps in section 3 are read from source, not observed. How a subworkflow treats the hidden optional inputs is also **unverified**.
- **No checked server has everything.** On 2026-12-23 usegalaxy.org ran 26.2rc1 with DESeq2 `2.11.40.8+galaxy7`. usegalaxy.eu had `+galaxy8` on Galaxy 26.1. usegalaxy.org.au had `+galaxy6` and lacked both conversion tools. The builder exists on 26.1, but the column summary is new in 26.2.
- **Blank conditions.** Text columns can be left empty even when required. The companion should add a check for this, as #1584 does.
- **Small data.** The result teaches the method. The page must say so next to the results, not only at the end.

**Cut from scope:** quality control, mapping, strandedness, PCA and dispersion plots, interaction terms, more than two groups, and pathway analysis.

## 9. Decisions for John

1. **Build the companion workflow?** Recommend yes. It is the smallest route that uses real sample sheets and still runs quickly. The fallback is #1583 alone with a typed table, which teaches the design but not the sample sheet collection.
2. **Where should it live?** Recommend proposing it to IWC once #1583 merges, and keeping a tested copy with the guide until then.
3. **Teach the second factor on paper only?** Recommend yes, with a link to GTN `ref-based`. A hands-on version with the airway data could be a later guide.
4. **Publish without the reads extension?** Recommend yes. Add it when #1584 merges.
5. **Ask for the Zenodo citation to be corrected from 2011 to 2017?** Recommend yes. The guide can use the record either way.
