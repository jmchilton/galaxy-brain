# Notebook to workflow: sources

## Feature

- Listed in the draft 26.2 user notes as "From Notebook to Workflow" ([galaxy#25310](https://github.com/galaxyproject/galaxy/pull/25310), open).
- [galaxy#22860](https://github.com/galaxyproject/galaxy/pull/22860) added extraction from a notebook (merged to dev 2026-10-06). [galaxy#25344](https://github.com/galaxyproject/galaxy/pull/25344) polished it (merged to `release_26.2` 2026-12-11).
- [galaxy#24225](https://github.com/galaxyproject/galaxy/pull/24225) is **open and marked WIP**. It fixes copied inputs, leftover references in reports, and dataset names containing quotes. The guide should avoid those cases or wait for it.
- [galaxy#22752](https://github.com/galaxyproject/galaxy/pull/22752) added the History Graph, which is useful for tracing a result before extracting.

## Worked use cases

In `vault/projects/history_markdown/usecases/`, each with a recipe, debriefs and extracted workflows:

- **UC1, MRSA.** Mobile antibiotic resistance genes across four *S. aureus* isolates. 35 steps in the full version, and its Bakta and JBrowse steps need special handling.
- **UC2, TAL1.** ChIP-seq peaks to candidate genes, from GTN Zenodo record 197100.
- **UC3, ATAC.** Differential accessibility with DESeq2 from a counts collection and sample sheet. 13 steps.

`EXTRACTION_FIDELITY_FINDINGS.md` lists what does and doesn't survive extraction. The recipes drive Galaxy through its API, so the guide needs interface steps worked out. More use cases, UC4 to UC7, are less developed.

## Known problems

- **The use cases were built as paper demonstrations.** They are probably too long for a first guide. A smaller analysis, or a cut-down version of one, may teach the feature better.
- **PDF figures.** Notebooks can't embed PDFs as images. UC3 converts them with extra tool steps.

## Existing coverage

- GTN `galaxy-interface/history-to-workflow` teaches extraction from the history menu, and `workflow-reports` covers reports. No GTN tutorial covering notebooks was found in the galaxy-interface or transcriptomics topics.
- Background in the vault: `vault/papers/galaxy-notebooks/` and `vault/projects/history_markdown/HISTORY_MARKDOWN_ARCHITECTURE.md`.
