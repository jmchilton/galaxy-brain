# Initial field guides

Three guides to start with, chosen 2026-12-23. Each has a folder under `guides/` with a `SOURCES.md` (what exists already) and an `OUTLINE.md` (the tutorial design). The outlines are waiting for John's review. No tutorial text has been written and nothing has been run in Galaxy yet.

| Guide | What the reader does | Data | Starting point |
|---|---|---|---|
| [`workbook-import`](guides/workbook-import/) | Turn a spreadsheet of file links into an organized collection, then find the mixed sample | Seven *Vibrio* phage libraries | Four narrated examples from the closed Galaxy PR #21199 |
| [`sample-sheet-rnaseq`](guides/sample-sheet-rnaseq/) | Describe an RNA-seq experiment in a sample sheet and get differentially expressed genes | Yeast with and without CHD1 | Two open IWC pull requests, #1583 and #1584 |
| [`notebook-to-workflow`](guides/notebook-to-workflow/) | Write up an analysis in a Galaxy Notebook, then extract a workflow that reruns it on new data | Mouse mammary gland, two cell types | A Galaxy 26.2 highlight, with worked use cases in the vault |

A fourth, [`local-model-tuning`](guides/local-model-tuning/SOURCES.md), is a stub until John finds the details of the use case behind it.

The three can be read alone. Together they form a pathway: get data in, describe the experiment and analyze it, then make the analysis reusable.

## Choosing the 26.2 topic

The user-facing 26.2 notes are still a draft, in Galaxy PR [#25310](https://github.com/galaxyproject/galaxy/pull/25310). The highlights were compared on whether they give a bench scientist a real task that an agent can check.

- **From Notebook to Workflow: chosen.** It covers a whole task, no GTN tutorial for it was found, and three analyses have already been worked through in `vault/projects/history_markdown/usecases/`.
- **History Graph:** a supporting step inside the notebook guide.
- **Curated Workflows from the IWC:** the runner-up for a full guide. What a reader sees depends on which tools their server has.
- **Move Data Between Galaxy Servers, Run Notifications:** good candidates for short how-tos.
- **New Upload Experience:** covered in passing by the workbook guide.
- **Command Palette, More Data Repositories:** no single research task to build a guide around.

## Shared requirements

- **Reader.** A bench scientist who knows the biology and may be new to Galaxy. No command line, no programming. Terms such as "collection" are explained by what they do for the reader.
- **Real application.** Start from a biological question and end with an answer the reader can interpret. Use real published data and cite the study.
- **Data on Zenodo.** Inputs are small, openly licensed, and downloaded from Zenodo by URL. If a new deposit is needed, the outline says what goes in it.
- **GTN metadata.** Questions, objectives, key points, time estimate, level, prerequisites, follow-up training, EDAM topics and Zenodo link, per design goal 11.
- **GTN teaching patterns.** Short hands-on steps, a stated expected result after each, and questions with solutions that check understanding of the biology as well as the clicks.
- **Links before duplication.** Link to GTN tutorials and FAQs where they cover something well. Never copy or lightly reword GTN text. Since 2026-12-31 a guide may teach Galaxy basics again in its own words, and links out for the science behind a method (design goal 3).
- **Checkable.** Every hands-on step has an expected result an agent can verify.
