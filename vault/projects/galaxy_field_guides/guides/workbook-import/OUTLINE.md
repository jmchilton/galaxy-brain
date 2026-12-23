# Outline: From a lab spreadsheet to organized sequencing data

Checked 2026-12-23 against Galaxy `release_26.2` at `fe84c387a65`. Nothing here has been run in Galaxy yet. Anything marked **unverified** needs a test run.

## 1. Pitch

Three viruses that infect a coral pathogen were isolated from Okinawan seawater and sequenced as seven small libraries. The reader turns the lab's spreadsheet of file links into one organized Galaxy collection, runs a quality check on all of it at once, and asks: does each library contain the phage its label says? Six look as expected. One contains two phages, and a single plot shows it. The guide is worth having because no GTN tutorial on workbook import was found, and because it gives a bench scientist a reason to care how files are organized.

## 2. Metadata

```yaml
title: "From a lab spreadsheet to organized data: checking seven phage libraries"
level: Introductory
time_estimation: 1H
questions:
  - How do I get many sequencing files into Galaxy from a spreadsheet?
  - How do I keep sample names and read pairs together?
  - Does each library contain the phage its label says?
objectives:
  - Fill in a Galaxy import workbook with file links and sample names
  - Import paired reads as a collection grouped by phage
  - Check that Galaxy read the spreadsheet correctly before importing
  - Compare GC content across libraries and recognize a mixed sample
key_points:
  - Galaxy uses the column headers in a spreadsheet to decide what each column means
  - Import a few rows first, then the whole sheet
  - A collection keeps names, read pairs and groups attached through every analysis step
  - An average can hide a mixture, so look at the distribution
requirements:
  - type: internal
    topic_name: introduction
    tutorials: [galaxy-intro-short]
follow_up_training:
  - type: internal
    topic_name: sequence-analysis
    tutorials: [quality-control, quality-contamination-control]
  - type: internal
    topic_name: galaxy-interface
    tutorials: [upload-rules]
  # plus the field guide sample-sheet-rnaseq. A local link type is needed (extension to the GTN schema).
edam_ontology:
  - topic_3077 # Data acquisition
  - topic_3168 # Sequencing
  - topic_0781 # Virology
zenodo_link: TODO # new deposit, see section 3
tags: [collections, upload, phage, quality-control]
contributions: TODO
```

## 3. Biology and data

**Study.** Ramphul et al. 2017, "Genome analysis of three novel lytic *Vibrio coralliilyticus* phages isolated from seawater, Okinawa, Japan", *Marine Genomics*, [10.1016/j.margen.2017.06.005](https://doi.org/10.1016/j.margen.2017.06.005). Reads are in ENA project PRJDB3920 (Illumina MiSeq, paired, up to 301 bases). *V. coralliilyticus* is a coral pathogen, and the authors raise phage therapy as a possible use. Only the abstract and archive records were read for this outline.

**Seven libraries.** The GC columns are the mean for forward / reverse reads.

| Phage (archive label) | Library | Experiment | Read pairs | GC % |
|---|---|---|---|---|
| RYC | B-VC | DRX036147 | 7,061 | 40.0 / 40.5 |
| RYC | D101-VC | DRX036148 | 10,819 | 39.1 / 39.7 |
| RYC | D3rd-VC | DRX036149 | 10,317 | 39.0 / 39.6 |
| RYC | S-VC | DRX036150 | 11,963 | 39.7 / 40.3 |
| RYC | VC-L | DRX036151 | 23,680 | 39.1 / 39.5 |
| CKB-S1 | 7-LMG | DRX036152 | 13,252 | 61.5 / 65.2 |
| CKB-S2 | 6-LMG | DRX036164 | 8,758 | 48.7 / 50.3 |

Published genomes: RYC (AP014858) 158,066 bases, 39.0% GC. CKB-S1 (AP014887) 48,157 bases, 61.4% GC. CKB-S2 (AP014888) 34,713 bases, 46.0% GC.

**The finding.** 6-LMG has two GC peaks, a large one near 46% and a small one in the 60s (62% in forward reads, 66% in reverse reads). The archive record for this sample (SAMD00034152) says it "was contained two phage DNA (CKB-S1, CKB-S2)" at a ratio of 11.6 to 88.4. As an independent check, the forward reads were matched to the three genomes by shared 25-base sequences: 81.8% matched CKB-S2, 16.8% matched CKB-S1 and none matched RYC. In 7-LMG, 98.2% matched CKB-S1. GC values and matches come from a script run outside Galaxy, not from FastQC.

**Reads.** Zenodo [3263975](https://zenodo.org/records/3263975), CC BY 4.0. The guide uses the 14 files named `DRX036147` to `DRX036152` and `DRX036164`, each with `_1.fastq.gz` and `_2.fastq.gz`. They are 1.4 to 5.7 MB each and 37.5 MB in total. Base counts match ENA exactly for all seven libraries.

**New Zenodo deposit.** Four small spreadsheets and a README, under CC BY 4.0, linked to 3263975 as the source of the reads. The reads are not copied.

- `phage_lab_sheet.xlsx`: the starting point, written like a real lab sheet. Columns in this order: `Phage`, `Library`, `Forward reads`, `Reverse reads`, `File type`, `Collection date`, `Isolation site`. Seven rows. File type is `fastqsanger.gz`. Dates and sites come from the BioSample records.
- `phage_first_import.xlsx`: the completed three-row workbook for section 2 of the guide.
- `phage_all_libraries.xlsx` and `phage_all_libraries.tsv`: the completed seven-row workbook for section 3.
- `README`: the table above, ENA run and sample accessions, the Zenodo MD5 for each read file, the paper, and a note that the lab sheet was made for teaching.

## 4. Outline

### 1. Meet the samples (5 min)

- **Reader does:** creates a history named `Phage libraries`, downloads `phage_lab_sheet.xlsx` and opens it.
- **Concept:** each row is one library, and each library has two files because both ends of every DNA fragment were read.
- **Expected:** seven rows, three phage names, 14 links.
- **Agent check:** row, phage and link counts.
- **Question:** Five libraries are labeled RYC. What should their GC content look like? *Solution:* nearly the same, because GC content is a property of the genome and all five should hold the same genome.

### 2. Import three libraries first (15 min)

Teaches the full wizard on a small set, so mistakes are cheap.

1. In the Activity Bar click **More**, then **Rule-based Data Import**. The star pins it to the bar. (It is hidden by default. The other route is **Upload**, switch on **Advanced**, then **Rule-based Data Import**.)
2. On *What is being created?* choose **Collections**, then **Next**. A collection is a labeled folder that Galaxy tools can process in one go.
3. On *Select source* choose **External Workbook**, then **Next**.
4. On *Configure workbook* choose **List of Paired Datasets**, then **Next**.
5. On *Upload workbook*, click **Download workbook.** and open it. Its headers are `URI 1 (Forward)`, `URI 2 (Reverse)` and `List Identifier`.
6. Copy the first three RYC libraries from the lab sheet: forward link, reverse link, library name. Save as `.xlsx`.
7. Under **Step 3: Upload**, click **Drop completed workbook here or click to upload.**
8. The wizard jumps to *Specify Rules*. Read the table before going on.
9. Type `RYC first three` in **Name** and click **Import**.

- **Expected at step 8:** three rows have become six, one per file, with a new column holding `1` and `2` for forward and reverse. The rules list shows **URL**, **List Identifier(s)** and **Paired-end Indicator**.
- **Expected at the end:** the message "Data imported and should be available in your history." The history gains a list of three pairs named B-VC, D101-VC and D3rd-VC. The download is 12.4 MB.
- **Agent check:** `collection_type` is `list:paired`, there are three elements, each has `forward` and `reverse`, and all six datasets are `ok`.
- **Likely mistake:** Galaxy says "Failed to find any URI or URL like column in the supplied workbook." The workbook was saved while its second sheet, *Supplying Extra Metadata*, was in front. Galaxy reads whichever sheet was in front. *Recovery:* click the first sheet, save, upload again.
- **Question:** Why did three rows become six? *Solution:* Galaxy needs one row per file. It split each row and recorded which read each file holds, so the pair stays together.

### 3. Import all seven, grouped by phage (15 min)

Teaches that any spreadsheet works if its headers are ones Galaxy knows, and that a second name column makes groups.

1. In a copy of the lab sheet, rename four headers: `Phage` to `Outer List Identifier`, `Library` to `Inner List Identifier`, `Forward reads` to `URI 1`, `Reverse reads` to `URI 2`. Leave the rest.
2. Return to the Galaxy home page, then open **Rule-based Data Import** again.
3. Click the upload icon beside the page title (its label is *Upload Completed Workbook*) and choose the file. This skips the other steps. There is no need to pick **Collections** first, because Galaxy works it out from the headers.
4. Check the table, name the collection `Phage libraries by isolate`, and click **Import**.

- **Expected:** 14 rows at *Specify Rules*. `File type` is recognized. `Collection date` and `Isolation site` are ignored. The result has three groups: RYC with five libraries, CKB-S1 with one, CKB-S2 with one. The download is 37.5 MB.
- **Agent check:** `collection_type` is `list:list:paired`, group sizes are 5, 1 and 1, and there are 14 `ok` datasets with datatype `fastqsanger.gz`.
- **Likely mistake, silent:** a blank row in the middle of the sheet. Galaxy stops reading there and imports only the rows above, with no warning. *Recovery:* count the rows before clicking **Import**. There should be two per library. Delete the blank row and upload again.
- **Likely mistake, names:** a header such as `Sample type` is read as the file type, `Sample name` as the dataset name and `Genome size` as the reference genome. *Recovery:* rename the column, for example to `Material`.
- **Question:** What happens if the `Library` column comes before the `Phage` column? *Solution:* library becomes the outer group. The order of the columns decides the nesting, not the words "Outer" and "Inner". There would be seven groups of one.
- **Reference box:** a short table of useful headers, limited to link, name, list identifier, file type and genome. Link to the full list in the workbook's second sheet.

### 4. Check every library at once (15 min)

1. Run **Flatten collection** (`__FLATTEN__` 1.0.0) on `Phage libraries by isolate`, with **Join collection identifiers using** set to `underscore ( _ )`. This gives 14 files with names such as `CKB-S2_6-LMG_forward`.
2. Run **FastQC** (0.74+galaxy1) on the flattened collection. Set **Raw read data from your current history** to it.
3. Run **MultiQC** (1.35+galaxy8). Choose the tool **FastQC / Falco**, type **Raw data**, and the FastQC **RawData** collection as input.
4. Open the MultiQC **Webpage** and find *Per Sequence GC Content* (exact heading **unverified**).

- **Concept:** one click runs 14 jobs, and each result keeps its sample name.
- **Why flatten first:** FastQC labels each report with the innermost name. Without flattening, every report would be called `forward` or `reverse`, and MultiQC could not tell the libraries apart.
- **Expected:** 14 samples. The ten RYC curves lie together near 39%. The two CKB-S1 curves peak between 63% and 66%. The two CKB-S2 curves have a main peak between 46% and 48% and a second bump between 60% and 68%. These values come from the script, so replace them with the FastQC values after the first run.
- **Agent check:** in each FastQC RawData file, `Total Sequences` equals the read pairs in section 3. From the `Per sequence GC content` table, average the counts over five neighboring values. For 6-LMG the highest average between 58 and 68 should be above 1% of reads and at least 1.5 times the lowest average between 50 and 60. For the RYC libraries it should stay below 0.5% of reads. The script's values pass for the libraries tried (6-LMG, D101-VC and B-VC). Confirm the limits on the first run. Do not test FastQC's pass or fail flags until a run has recorded them.
- **Likely mistake:** choosing the FastQC Webpage collection for MultiQC, which accepts only the Raw Data.

### 5. What is in library 6-LMG? (5 min)

- **Reader does:** compares the 6-LMG curves with the other two phages, then opens the archive record for SAMD00034152.
- **Question 1:** The table gives 6-LMG an average GC of about 49%. Which phage has that value? *Solution:* neither. CKB-S2 is 46.0% and CKB-S1 is 61.4%. The average sits between them because the library is a mixture.
- **Question 2:** Where could the second bump come from, and what would settle it? *Solution:* it lines up with CKB-S1, so a mixture is a good guess. Matching the reads to the CKB-S1 genome would test it.
- **Reveal:** the depositors recorded this sample as a mix of the two phages, about 12 parts CKB-S1 to 88 parts CKB-S2.
- **Agent check:** the record's description contains `11.6 : 88.4`.

### 6. Wrap up (2 min)

Delete the practice collection `RYC first three`. Reuse the same steps with your own links. If you want to compare groups statistically, record the design in a sample sheet and continue with `sample-sheet-rnaseq`.

## 5. Interpretation

**Can conclude.** The five RYC libraries look alike. RYC, CKB-S1 and CKB-S2 have clearly different GC content. Library 6-LMG is not a single genome at one GC content, and its second peak matches CKB-S1.

**Cannot conclude.** GC content does not identify a species. Two phages with similar GC would look like one, so a single peak does not prove a pure sample. The plot does not show whether the mix came from the seawater, the plaque picking or the library preparation. The ratio cannot be read from peak heights.

**Must say plainly.** The archive links all five RYC libraries to one sample and does not explain how they differ. Do not call them replicates or treatments. Reverse reads are lower quality than forward reads in every library, so judge the pattern from both curves. B-VC has a small high-GC tail. About 0.6% of its forward reads matched CKB-S1, which is too little to interpret here.

## 6. Reuse

- **Link:** GTN `galaxy-interface/collections`, `galaxy-interface/upload-rules` (same Zenodo record, rule builder instead of workbooks), `sequence-analysis/quality-control` (has a section on per sequence GC content), `sequence-analysis/quality-contamination-control`.
- **Embed (all exist in the GTN at `862a5e7`):** `faqs/galaxy/histories_create_new.md`, `histories_datasets_vs_collections.md`, `tools_select_collection.md`, `histories_dataset_colors.md`. All need goal 20's converter.
- **Build on:** the merged `workbook_import` work. `lib/galaxy_test/selenium/test_workbook_mapping.py` and `RuleImportContext` already drive both upload routes. They stop at the rule builder, so the import and quality check need new replay steps.
- **Rewrite, don't reuse:** `upload.py` narration. It says to choose collections before using the shortcut, which is no longer needed.

**Cut.** Individual datasets (old example 1), a plain list (old example 2), the ChIP-seq example, pasted tables, the rule menus, checksums and tags.

**Errors in the old examples.**

- PRJDA60709 is not *Drosophila*. It is 454 amplicon sequencing of soil from farmland, forest, shrubland and desert. PRJDB3920 is *Vibrio* phage DNA. The `dm6` genome in examples 1 and 3 is wrong for both.
- Example 4 is mouse ChIP-seq (PRJNA390409, SMCHD1 study, wild-type clone 1). The mark is H3K27me3. Its replicate labels are also swapped: SRR5680997 is rep1 and SRR5681007 is rep2. The 12 files are 1.3 to 2.0 GB each and 20 GB in total. The test data on `release_26.2` has the mark fixed but still has the replicates swapped.

## 7. Testing plan

- **Where:** usegalaxy.org reported 26.2 rc1 on 2026-12-23 and has FastQC and MultiQC at the versions above. usegalaxy.eu and usegalaxy.org.au reported 26.1. Use a local 26.2 server for replay in CI.
- **Run:** an agent follows the text with a fresh account, starting from the lab sheet. A second run uses only the completed workbooks.
- **Mistakes:** trigger each one on purpose and record the exact message.
- **Evidence:** exported history, both workbooks, collection structure as JSON, the 14 FastQC RawData files, the MultiQC report, and Galaxy and tool versions.
- **Early check without a browser:** the three-row and seven-row sheets, the header mistakes, the blank row and the wrong-sheet error were already run through the 26.2 workbook parser. All behaved as described above.
- **Screenshots:** the activity under **More**, the three *Upload workbook* cards, *Specify Rules* with six rows, the upload icon beside the title, *Specify Rules* with 14 rows, the nested collection in the history, and the GC plot.

## 8. Problems and risks

- **No Galaxy run yet.** The shape of the FastQC and MultiQC curves is predicted from a script. Whether the 6-LMG bump is easy to see among 14 curves is the main thing to test.
- **Numeric sample names fail.** In an `.xlsx` file, a library named `1` causes an error in the 26.2 parser. The guide uses text names, but readers with numbered samples will hit it.
- **Column shift on older servers.** Until a fix dated 2026-12-08, an unrecognized column shifted the values after it. The fix is on `release_26.2`. Whether usegalaxy.org's rc1 has it is **unverified**. The lab sheet keeps ignored columns last, which avoids the problem.
- **File formats.** Clicking to upload offers `.xlsx`, `.xls`, `.tsv`, `.csv` and `.tabular`. Dragging accepts only `.xlsx`. The older `.xls` format is offered but cannot be read. The guide should say: save as `.xlsx`.
- **Second import.** Whether the wizard resets without leaving the page is **unverified**, so section 3 goes through the home page.
- **Changing labels.** The activity says "Rule-based Data Import" and the page says "Rule Based Data Import".
- **Citation.** The full paper was not read. Check how it describes 6-LMG before publishing.

## 9. Decisions for John

1. **Is the phage study the story?** Recommended. It has a real result, uses data already on Zenodo, and gives a small nested example that replaces the ChIP-seq one.
2. **Should the new Zenodo deposit hold only spreadsheets?** Recommended. Copying 37.5 MB of reads would make the guide self-contained but duplicates a citable record.
3. **Import three rows and then seven, or all at once?** Recommend two passes. It adds about ten minutes and teaches both the wizard and the shortcut.
4. **Should the guide prove the mixture by mapping reads to the genomes?** Recommend no. Keep it as a suggested next step so the guide stays about getting data in.
5. **File the numeric-name error and the silent blank-row stop as Galaxy issues?** Recommend yes, before the guide is published.
