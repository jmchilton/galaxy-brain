# Outline: from a Galaxy Notebook to a workflow that writes its own report

Evidence labels: "checked" means read in source, returned by an API, or calculated locally from the Zenodo files. **Unverified** means nobody has confirmed it. No Galaxy job, notebook or extraction was run for this outline.

## 1. Pitch

Which genes show the clearest change in the milk-producing (luminal) cells of the mouse mammary gland when pregnancy turns to lactation, and do the neighbouring basal cells change the same way? The reader answers the first half with a short table analysis, writes it up in a Galaxy Notebook, and turns that notebook into a workflow. They then run the workflow on the basal cell table and get a second report with new counts, genes and heatmap, without rebuilding anything.

**Why this analysis**

| Option | Steps | Data | Second real dataset | Verdict |
|---|---|---|---|---|
| UC1, MRSA resistance genes | 35 | Four assemblies, Bakta database | Would need choosing | Too long, and the genome browser needs special handling |
| UC2, TAL1 ChIP-seq | 34 | About 1.26 GB of FASTQ | None ready | Too long, conditions are fixed inside the workflow |
| UC3, ATAC-seq | 13 | 590,650-peak table from GEO | Would need preparing | Needs a new Zenodo deposit, and its PDF figures need converting |
| **Mammary gland RNA-seq (new)** | **8** | **About 8 MB, already on Zenodo** | **Yes, same columns and same genes** | **Recommended** |

## 2. Metadata

```yaml
title: "From a Galaxy Notebook to a reusable workflow and report"
level: Introductory
time_estimation: 1H30M        # estimate, to be replaced by a timed run
zenodo_link: https://zenodo.org/records/2491305   # the counts are in a second record, 2529926
questions:
  - Which genes show the clearest change in luminal cells between pregnancy and lactation?
  - How can a written-up analysis be run again on another cell type?
objectives:
  - Record results and interpretation next to the data in a Galaxy Notebook
  - Extract a workflow from the results a notebook shows
  - Separate text that stays true on a new dataset from text that does not
  - Run the workflow on a second dataset and compare the two reports
key_points:
  - The results shown in a notebook decide which steps go into the workflow
  - Tables and figures are refreshed on each run, typed text is not
  - A report is only reusable once its text has been checked
requirements:
  - {type: internal, topic_name: galaxy-interface, tutorials: [history]}
follow_up_training:
  - {type: internal, topic_name: galaxy-interface, tutorials: [workflow-reports, workflow-editor]}
  - {type: internal, topic_name: transcriptomics, tutorials: [rna-seq-genes-to-pathways]}
edam_ontology: [topic_3308, topic_0769]   # Transcriptomics, Workflows
tags: [notebooks, workflows, reports, reproducibility]   # Galaxy 26.2 or later
contributions: TODO
```

## 3. Biology and data

**Study.** Fu et al. 2015, "EGF-mediated induction of Mcl-1 at the switch to lactation is essential for alveolar cell survival", *Nature Cell Biology* 17:365-375, doi 10.1038/ncb3117. Raw data: GEO GSE60450, SRP045534, PRJNA258286 (checked in GEO and the ENA portal API).

**Samples.** Basal and luminal cells from virgin, 18.5-day pregnant and 2-day lactating mice. Two mice per stage, 12 samples.

| Column | Cells and stage | Column | Cells and stage |
|---|---|---|---|
| MCL1.DG, MCL1.DH | basal, virgin | MCL1.LA, MCL1.LB | luminal, virgin |
| MCL1.DI, MCL1.DJ | basal, pregnant | MCL1.LC, MCL1.LD | luminal, pregnant |
| MCL1.DK, MCL1.DL | basal, lactating | MCL1.LE, MCL1.LF | luminal, lactating |

This key comes from `factordata` in record 2491305. The sample records in GEO GSE60450 give the same cell type and stage for all 12 samples (checked 2026-12-26). `SampleInfo.txt` in record 4273218 labels DG and LA differently, so do not use it.

**"Clearest", not "largest".** The top 20 are ranked by P value, not by size of change. In the luminal table, the top 10 by P value and the top 10 by fold change among significant genes share only Csn1s2b and Atp2b2.

**Files.** All CC-BY-4.0. Sizes and checksums match the Zenodo API.

| File | Record | Bytes | Use |
|---|---|---|---|
| `limma-voom_luminalpregnant-luminallactate` | 2491305 | 2,051,000 | First dataset |
| `limma-voom_basalpregnant-basallactate` | 2491305 | 2,003,870 | Second dataset |
| `limma-voom_normalised_counts` | 2529926 | 4,021,086 | Expression values for the heatmap, used in both runs |

The first two are finished differential expression tables, one gene per row: Entrez ID, symbol, name, log2 fold change (column 4), average, t, P value (7), adjusted P value (8). All three files hold the same 15,804 genes.

- **Direction.** Fold change is pregnant minus lactating, so a negative value means higher in lactation.
- **The fold change cutoff is already in the P values.** Genes with an absolute log2 fold change under 0.58 have t = 0, which is how limma's TREAT test behaves, and it matches the setting in the GTN counts-to-genes tutorial. One filter on adjusted P is therefore enough.

**New deposit.** None needed. An optional single record holding these three files, `factordata`, the citation and the license would give one link in place of two.

## 4. Outline

### 4.1 Get the data (10 min)

- **Reader does:** creates a history "Mammary gland: pregnancy to lactation" and imports the **luminal table and the counts only**. The basal table waits until 4.7.
- **Concept:** a history keeps the data and every step that used it.
- **Steps:** **Upload** > **Paste Links/URLs** > paste two links into "Paste URLs" > **Add URLs** > **Start**. Rename to "Differential expression table" and "Normalised counts". These neutral names will become the names of the workflow's inputs.
- **Expected:** two green tabular datasets, 15,805 lines each including the header.
- **Agent check:** datatype, line count, first header row and names through the API.
- **Question:** Csn1s2b is a milk protein gene. Its fold change is -8.6. Is it higher in pregnancy or lactation? *Solution: lactation, because the comparison is pregnant minus lactating. That is about 390 times higher.*

### 4.2 Find the genes that change (20 min)

Kept brief. Link to the GTN heatmap2 tutorial for the reasoning behind each step.

| # | Tool | Settings that matter | Expected (calculated locally) |
|---|---|---|---|
| 1 | Filter | "With following condition" `c8<0.01`, "Number of header lines to skip" `1`. Rename "Significant genes" | 1,610 genes |
| 2 | Compute on rows | "Input has a header line with column names?" Yes, "Add expression" `c4<0`, "The new column name" `Higher in lactation` | Column 9 holds True or False |
| 3 | Datamash | "Group by fields" `9`, sort input on, header options on, Type `count`, "On column" 9. Rename "Genes by direction" | True 941, False 669 |
| 4 | Sort, on output of step 1 | "on column" 7, "with flavor" **General numeric sort**, "everything in" Ascending order, "Number of header lines to skip" `1` | Csn1s2b first |
| 5 | Select first | 20 lines, "Dataset has a header" Yes. Rename "Top 20 genes" | 17 of the 20 are higher in lactation |
| 6 | Join two Datasets | "Join" Top 20 genes "using column" 1 "with" Normalised counts "and column" 1, "Keep the header lines" Yes | 20 genes, 23 columns |
| 7 | Cut | "Cut columns" `c2,c12-c23`, "Delimited by" Tab | Symbol plus 12 samples |
| 8 | heatmap2 | "Plot the data as it is", "Compute on rows", "Enable data clustering" No, "Label my columns and rows", "Gradient with 3 colors", **"Output format" PNG**. Rename "Heatmap of top genes" | One PNG |

- **Concept:** each result has a recorded chain of steps behind it.
- **Likely mistake 1:** leaving heatmap2 on its default, PDF. A notebook image cell cannot show a PDF. Recover by running the tool again with PNG and renaming the new output.
- **Likely mistake 2:** leaving Sort on "Numerical sort", which does not read values such as 3.8e-15 as intended (from source, not tested). Here the tables arrive sorted by P value, so the mistake may be hard to see. Say why the step is kept: the next table may not be sorted.
- **Agent check:** compare counts, the ordered top 20 and the matrix header with stored values. Check that the image is a PNG and not blank.
- **Question:** the heatmap colours are scaled within each gene. Can you tell from it which gene is expressed most? *Solution: no. It compares samples for one gene at a time.*

### 4.3 Write the notebook (15 min)

- **Concept:** a notebook belongs to a history and shows its datasets live. It holds what was done, what was found and what it means.
- **Steps:**
  1. Click the book icon in the history panel, tooltip **Galaxy Notebooks**. Use the pencil to rename "Untitled Notebook" to "Pregnancy to lactation".
  2. Switch from **Text** to **Editor** at the top. It opens in Text.
  3. Use **Insert a new cell** to add a Markdown cell with the question, study citation, direction of the comparison and sample key.
  4. Add Galaxy cell **Embedded Dataset as Table** and pick "Genes by direction". Add another for "Top 20 genes".
  5. Add Galaxy cell **Image** and pick "Heatmap of top genes".
  6. Add a Markdown cell headed "What I see in luminal cells" with the reader's own two sentences, including the number 941. This is deliberate and pays off in 4.6.
  7. **Save**, then **Preview**.
- **Expected:** two tables, one figure, three pieces of text.
- **Likely mistake:** pasting a screenshot of the heatmap. Galaxy cannot trace a screenshot back to a tool, so its steps would be missing from the workflow. Use the Image cell.
- **Agent check:** saved page content has exactly two table directives and one image directive, each pointing at the right dataset. Preview shows no warning boxes.
- **Question:** which two things in this notebook would be wrong if the data changed? *Solution: the typed number and the typed interpretation. The tables and figure come from datasets.*

### 4.4 See where the heatmap came from (5 min)

- **Steps:** **History Options** > **Show History Graph**. Click "Heatmap of top genes" and follow it back to the two imported files.
- **Expected:** the heatmap traces back to both inputs. "Genes by direction" sits on a separate branch from the same filtered table.
- **Concept:** this is the chain that extraction will follow.
- **Agent check:** graph contains the eight tool steps and two inputs. Screenshot.
- **Question:** if the notebook showed only the heatmap, which steps would be left out? *Solution: Compute and Datamash, since the heatmap does not depend on them.*

### 4.5 Extract the workflow (10 min)

- **Steps:** return to the notebook and click **Extract Workflow**. Name it "Expression change report". Check the cards, then click **Create Workflow**.
- **What the form should show:** two **Input Dataset** cards and eight **Workflow Step** cards, already ticked. Stars are already on for the two tables and the heatmap ("Do not expose this output" is the tooltip on a lit star).
- **Expected:** message "Workflow created successfully", then the workflow editor. **Concept:** the reader did not choose steps. The notebook's results chose them. This is the difference from the GTN history-to-workflow tutorial.
- **Likely mistakes:** double quotes in an input name, or removing a star (section 8). If the form says the notebook doesn't reference any outputs, go back, embed the results and save.
- **Agent check:** workflow has 2 inputs, 8 tool steps, no unconnected required inputs, and 3 labelled outputs named after the renamed datasets.

### 4.6 Make the report fit any dataset (10 min)

The centre of the guide.

- **Concept:** the notebook's text is copied into the workflow's report word for word. Tables and figures are replaced with "whatever this run produces".
- **Steps:**
  1. In the editor, open **Report** and confirm both tables and the image are still there.
  2. Sort the text into two groups. The citation, direction and sample key hold for both runs. "What I see in luminal cells" does not.
  3. Replace that section with a prompt such as "Interpretation: write after checking this run". Change any title text that says luminal.
  4. Open **Best Practices** and add the missing input descriptions. **Save**.
- **Expected:** a report template with no typed result in it.
- **Likely mistake:** leaving 941 in the text. The basal report would then state a luminal number above a table that says 115. Recover by editing Report, saving and running again. The original notebook keeps the luminal interpretation, so nothing is lost.
- **Agent check:** template has three output directives with labels, no dataset IDs, and neither "941" nor "luminal cells" in the findings section.

### 4.7 Run it on basal cells (15 min)

- **Steps:** import the basal table and rename it "Basal differential expression table". Click **Run** on the workflow. Choose the basal table and the same counts. Under **Workflow Run Settings** turn on **Send results to a new history**. Click **Run Workflow**. When it finishes, open **Report** on the run page.
- **Expected (calculated locally):** 274 significant genes, 115 higher in lactation and 159 higher in pregnancy. Igfbp6 is first. Only Csn1s2b is also in the luminal top 20.
- **Likely mistake:** choosing the luminal table again. The report then repeats 941 and 669. Check the **Inputs** tab.
- **Agent check:** counts, ordered top 20 and matrix from the run match stored values. The report's dataset IDs belong to this run. The heatmap differs from the first one.
- **Question:** which parts of the report changed, and which did not? *Solution: both tables and the figure changed. The background text did not, and it is still true.*
- **Say this on the page:** the heatmap now shows the basal top 20, but its columns are still all 12 samples from both cell types, because the counts file is the same.

### 4.8 Compare and write the conclusion (5 min)

- **Reader does:** opens the luminal notebook beside the basal report, then adds a short comparison to the notebook and saves it.
- **Question:** Wap, Lalba and Egf pass the cutoff in luminal cells but not basal cells. Does this show they do not change in basal cells? *Solution: no. It shows that this experiment did not find a change past the cutoff.*

## 5. Interpretation

**Can conclude.** Many more genes pass the same cutoff in luminal cells (1,610) than in basal cells (274). Of the 65 that pass in both, 50 change in the same direction. Milk protein genes rise strongly in luminal cells, as expected at the start of lactation.

**Cannot conclude.**
- That basal cells change less in general. There are two mice per group, and a gene count depends on variability as well as effect size.
- That a gene differs between cell types because it passes in one table only. That needs a direct test.
- Why Csn1s2b rises in basal cells. It may be real expression or carry-over from luminal cells, and these data cannot separate the two.
- That the top 20 are the most important genes. They have the smallest P values.
- Anything about the paper's Mcl-1 finding. Mcl1 itself does not pass the cutoff in either table.

## 6. Reuse

**GTN tutorials to link**
- `galaxy-interface/history-to-workflow`: plain extraction from a history. This guide does not repeat it.
- `galaxy-interface/workflow-reports` and `workflow-editor`: more on reports and the editor.
- `transcriptomics/rna-seq-counts-to-genes`: how the tables were made.
- `transcriptomics/rna-seq-viz-with-heatmap2`: **same luminal data and nearly the same steps as 4.2.** This guide should say so and send readers there for the reasoning. What is new here is the notebook, the extraction, the report and the second run.

**GTN FAQs, all present in `faqs/galaxy/`:** `histories_create_new.md`, `histories_rename.md`, `datasets_import_via_link.md`, `datasets_rename.md`, `datasets_change_datatype.md`, `tools_rerun.md`, `tools_sorting.md`, `workflows_run.md`, `reports_tables.md`. Avoid `workflows_report_view.md`, which describes older menus. FAQ licensing is still open in DESIGN_GOALS.md.

**Earlier work:** `vault/projects/history_markdown/usecases/` for extraction limits and debriefs, `vault/papers/galaxy-notebooks/` for terminology. No GTN tutorial covers Galaxy Notebooks (repository searched at commit 862a5e7).

## 7. Testing plan

1. **Tools through the API** on a 26.2 server. Compare with the numbers above, first luminal, then basal. Upload each file in its own request (section 8).
2. **Whole guide in a browser**, using only the printed labels: notebook, extraction, report edit, second run.
3. **Negative checks:** leave heatmap2 on PDF, leave 941 in the text, and pick the wrong table. Confirm the guide's description of each.
4. **Point releases:** repeat 4.5 to 4.7 on 26.2.0, and again on a release containing PR 24225 if it merges.

**Evidence to save:** both histories, the extracted workflow, the edited workflow, the report template, both reports, tool versions, server version and run times.

**Screenshots (7):** notebook button, notebook preview, History Graph on the heatmap, extraction form, Report panel before and after the edit, basal report, both heatmaps side by side.

## 8. Problems and risks

**Galaxy PR 24225** is an open draft against release_26.2. If it does not merge, these affect a learner.

| Effect on 26.2.0 | How the guide avoids it |
|---|---|
| Double quotes in an input name cause an error on Create Workflow | Neutral names given in 4.1 |
| A tool output copied from another history leaves a step unconnected | Import from Zenodo, one history for the analysis |
| Results placed inside a sentence, and visualization cells, keep pointing at the old data | One table or image per cell |
| Removing a star from a result the report uses is silently undone | Leave the stars alone |
| An empty notebook gives a blank report | Embed and save first |
| Copies of an input in the same history can disable Create Workflow | Do not copy datasets |
| The warning about dropped results disappears after 3 seconds | Check the Report panel in 4.6 |

**Another extraction limit, from source and not tested.** If one upload job creates several datasets, 26.2 shows them as one input card with a shared name, and Create Workflow is disabled. The upload panel appears to send one request per link, so readers should be safe. A script that sends both files in one request would hit it.

**Server availability.** usegalaxy.org reported 26.2 rc1. usegalaxy.eu and usegalaxy.org.au reported 26.1, which has notebooks but no Extract Workflow button in them. All eight tools are installed on all three.

**Unverified**
- Every tool result inside Galaxy. The filter and compute steps used Galaxy's own scripts locally. Sort, join, cut and count were imitated. heatmap2 was not run.
- Final Datamash labels, and whether it writes True and False rows in a fixed order.
- How table cells show headings. From source, a plain tabular file may show column numbers above its own header row. `show_column_headers=false` may tidy this, and needs a check that it survives extraction.
- Editing steps inside the Report panel, and the exact card layout for these eight steps.
- Time estimates.

**A correction for whoever builds this.** Compute rejects `'text' if c4 < 0 else 'text'` with "Invalid expression" (tested with the tool's script). Use `c4<0`.

**Cut from scope:** pathway analysis, volcano plots (current wrapper writes PDF only), collections, AI assistance in notebooks, notebook sharing and revisions, PDF export.

## 9. Decisions for John

1. **Use the mammary gland analysis instead of a cut-down UC1, UC2 or UC3?** Recommend yes. It is the only option with a matched second dataset and no new deposit.
2. **Accept the overlap with the GTN heatmap2 tutorial?** Recommend yes, stated openly, with 4.2 kept to one table.
3. **Wait for PR 24225?** Recommend no. The guide avoids all seven effects. Retest if it merges.
4. **Keep the deliberate stale number (941) in the notebook?** Recommend yes. It teaches the one thing readers are most likely to get wrong.
5. **Which server to name?** Recommend usegalaxy.org at first, with "Galaxy 26.2 or later" as the stated requirement.
