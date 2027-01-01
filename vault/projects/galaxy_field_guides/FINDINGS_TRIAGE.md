# Triage of the Galaxy findings

Started 2026-12-31. Source: [`docs/galaxy-findings.md`](https://github.com/jmchilton/galaxy-field-guides/blob/main/docs/galaxy-findings.md), 45 findings. Run by the `field_guides` agent for John, at most two rows at a time. Nothing here is filed on GitHub and no PR is opened until John says so.

Each row goes through these stages:

1. **Triage.** A subagent looks for duplicates and work in progress. If there are none, it verifies the problem and prepares an issue with [`PREPARE_TO_FILE.md`](../../agents/gx_issues/PREPARE_TO_FILE.md).
2. **Branch.** If the issue is worth filing, or real but too small to file, a `gx_workhorse` subagent implements it. It may expand the scope twice.
3. **Polish.** If the branch comes back hardened, a subagent runs [`POLISH_BRANCH.md`](../../agents/gx_branches/POLISH_BRANCH.md).

Rows that stop early say why under Outcome.

## Rows

Findings with one likely cause share a row. The order is roughly by harm: silent wrong results first.

| Row | Findings | Problem | Stage | Outcome |
|---|---|---|---|---|
| A | 32 | Wrong checksum becomes an empty green file in a collection | Blocked, needs John | Worth filing, not filed: [proposal](../../repositories/galaxy/issues_incubator/incubating/collection_bad_checksum_not_failed/proposal.md). Branch `collection_bad_checksum_25_1` is hardened after two scope expansions, but the third evaluation recommends making it smaller. Four commits picked from `dev` let an edited collection landing import, and files its table can't show are then dropped silently. CI on the fork also fails one API test, for an empty archive; the fix is written for both versions. **For John:** take `collection_bad_checksum_25_1_alt_no_collection_landing_edits`, which leaves those commits out (recommended)? Should one bad checksum fail the whole collection (as now) or only the file? Is an API schema change fine on a release branch? |
| B | 35 | The page of a run counts failed jobs as complete | Polished, CI passes | Worth filing, not filed: [proposal](../../repositories/galaxy/issues_incubator/incubating/invocation_page_hides_failed_jobs/proposal.md). Branch [`invocation_failed_jobs_text_26_0`](../../repositories/galaxy/branches/active/invocation_failed_jobs_text_26_0/index.md), ready for final review ([PR description](../../repositories/galaxy/branches/active/invocation_failed_jobs_text_26_0/pr_description.md)). **For John:** is "1 failed, 8 of 8 jobs finished." the wording you want, and one PR or three? B2 builds on this branch |
| B2 | 35, Debug tab | With paused jobs left, a finished run has no Debug tab, keeps its Cancel button and never stops polling | Blocked, needs John | Worth filing, not filed: [proposal](../../repositories/galaxy/issues_incubator/incubating/invocation_page_paused_jobs_as_running/proposal.md). Affects 26.0 and later. Branch [`invocation_paused_jobs_settled_26_0`](../../repositories/galaxy/branches/active/invocation_paused_jobs_settled_26_0/index.md) is hardened and its tests pass, but after two scope expansions the third evaluation asks for one more small fix. It builds on B, which should land first. **For John:** (1) the page has a second polling loop that can go on after the page is closed. That is older than this branch and was found by reading the code. Fix it here too (one condition and one unit test, recommended), or polish the branch as it is? (2) With only paused jobs left, the page polls every 10 seconds, keeps Cancel, and enables Report and Export. Is that right? |
| B3 | From B2's branch | After a failed job is rerun successfully with "Resume dependencies from this job?", the run keeps the failed job and its failed output | Branch | Worth filing, not filed: [proposal](../../repositories/galaxy/issues_incubator/incubating/rerun_job_not_linked_to_invocation_step/proposal.md). Reproduced on `dev` and 26.0. Worse than first seen: the run's outputs and metrics keep the failed one too, and steps scheduled after the rerun stay paused. Steps mapped over a collection do follow the rerun. Related to #19918. **For John:** should the run point to the rerun (proposed), or keep the failed job and link the two? Moving the link means the run no longer shows that a job failed first |
| C | 4, 24, 39 | Imports report success when a download failed | Polished, CI passes except one test that fails on `release_26.2` too | Worth filing, not filed: [proposal](../../repositories/galaxy/issues_incubator/incubating/fetch_failed_download_reported_as_success/proposal.md). The forms only check the import job, which is meant to end `ok`. Affects 25.1 and later. Branch [`fetch_import_failures_26_2`](../../repositories/galaxy/branches/active/fetch_import_failures_26_2/index.md) is ready for final review ([PR description](../../repositories/galaxy/branches/active/fetch_import_failures_26_2/pr_description.md)), after two scope expansions. The sample sheet form, the rule builder and the data landing page now name each failed item and the reason, keep what was typed, and let a broken link be corrected in the sheet. The one CI failure, `test_batch_input_labels_dropped_collection_elements` in Playwright, also fails upstream at the commit this branch starts from. **For John:** (1) Should the landing page offer the failed items again after a partial failure? (2) Edited collections on the landing page are refused on 26.2. Backport the landing part of #25489, which fixed it on `dev`? (3) One PR, or three: small fixes, the issue itself, and the corrections in the sheet? (4) A failed download into a data library still shows success on the landing page (read, not tried). Check that too, or leave it out of this branch? |
| C2 | From C's triage | When an archive imported as separate datasets can't be downloaded, the job is `ok`, the history stays empty and the reason is lost | Covered by A | Real, in 25.1 and later, but both versions of A's branch already fix it: they add a red dataset with the reason and keep the good files. No issue written. If the archive part of A's branch is dropped, this needs its own issue |
| D | 29 | Samples without a group end up in a group called None | Blocked, needs John | Worth filing, not filed: [proposal](../../repositories/galaxy/issues_incubator/incubating/empty_list_identifier_becomes_none/proposal.md). It's in Galaxy, not a tool, and affects 25.1 and later. Branch [`rule_builder_empty_identifiers_25_1`](../../repositories/galaxy/branches/active/rule_builder_empty_identifiers_25_1/index.md) stops the import and names the rows without an identifier, collection name or link. It's hardened after two scope expansions, but it made one thing worse: a pasted row that lacks its last cell, if that is the Type, is now stored without a type, where Galaxy used to detect it. **For John:** (1) add the repair, about 20 lines plus tests (recommended)? It also fixes workbooks with an empty Type cell, an older bug. (2) Cells with only spaces now count as empty before the rules run. Keep that (recommended)? |
| D2 | From C's and D's branches | Samples or files with the same identifier, or none, overwrite each other, and the import says it worked | Blocked, needs John | Worth filing, not filed: [proposal](../../repositories/galaxy/issues_incubator/incubating/sample_sheet_repeated_identifiers/proposal.md). Reproduced with real imports on `dev` and 25.1. Branch [`sample_sheet_unique_identifiers_25_1`](../../repositories/galaxy/branches/active/sample_sheet_unique_identifiers_25_1/index.md) fixes sample sheets: samples with the same file name are numbered, a sheet with missing or repeated names isn't sent, and automatic pairing no longer mixes files of different samples. It's hardened after two scope expansions, and the last evaluation would still add one convenience. **For John:** (1) Should an uploaded sheet get names for rows that have none, as a pasted table does? Today it's refused with a message, so nothing is lost. I'd leave it out and polish the branch. (2) Automatic pairing no longer pairs names that are only 99% the same. Keep that (recommended)? It's a commit of its own. (3) Pairing changes for the list builders too, and names like `reads_1_sample_2` can pair worse than on 25.1. Accept that (recommended)? Names that end in the read are more common, and pair much better. (4) Should the server also refuse repeated identifiers in `POST /api/tools/fetch`? Recommended, only on `dev`, as a separate PR |
| D2b | From D2's triage | **Upload** straight into a list keeps only one of several files with the same name | Waiting | In D2's [proposal](../../repositories/galaxy/issues_incubator/incubating/sample_sheet_repeated_identifiers/proposal.md). It starts in 26.1, and D2's branch is based on 25.1, so it needs its own branch |
| D2c | From D2's branch | In an uploaded workbook for a list of pairs, the server gives `sample_12` and `sample_13` the same name, `sample`, if the name column is empty | Waiting | Nothing is lost: the rule builder stops with a message about duplicates (read, not run). In `paired_element_list_identifier`, `auto_pairing.py` |
| D3 | From D's branch | With the optional pair indicator, a sample that has only one file is stored empty, with no message | Branch | Worth filing, not filed: [proposal](../../repositories/galaxy/issues_incubator/incubating/optional_pair_lone_file_dropped/proposal.md). In 25.1 to `dev`, reproduced with scripts and a client test. The form's help text promises `unpaired` for a lone forward file, but that step never worked. A lone reverse file is lost too. From datasets in the history, these lists mostly can't be built at all: the form fails after the click and keeps waiting. **For John:** (1) Refuse a lone reverse file with a message (proposed), or make it `unpaired`? (2) Should the server also refuse such samples, and only on `dev` (recommended)? |
| D3b | From D3's triage | Galaxy's own workbook for lists of paired or unpaired files is always read as a list of pairs, so a sample without a second link is refused | Waiting | Checked with the parser on 25.1, 26.2 and `dev`; the refusal was read, not run. In D3's [debrief](../../repositories/galaxy/issues_incubator/incubating/optional_pair_lone_file_dropped/debrief.md). The fix is in `workbooks.py`, which E's branch changes too |
| D3c | From D3's triage | A pair may be lost if Galaxy stores a large list of paired or unpaired files in batches and a batch ends inside the pair | Waiting | Not confirmed: seen only with the collection builder alone. The batch size is 1,000 by default. In D3's [debrief](../../repositories/galaxy/issues_incubator/incubating/optional_pair_lone_file_dropped/debrief.md) |
| D4 | From D's branch | "URL" in the rule builder's metadata menu for remote files always fails | Waiting | Older than D's branch, which doesn't fix it |
| E | 30, and the single checksum column of 32 | Most checksum columns in an import sheet are refused, ignored or used for the wrong file | Polished, CI passes | Worth filing, not filed: [proposal](../../repositories/galaxy/issues_incubator/incubating/rule_builder_sha_checksum_columns/proposal.md). One issue, in 25.1 and later. Branch [`import_checksum_columns_25_1`](../../repositories/galaxy/branches/active/import_checksum_columns_25_1/index.md) is ready for final review ([PR description](../../repositories/galaxy/branches/active/import_checksum_columns_25_1/pr_description.md)), after two scope expansions. Each checksum is now checked against its own file, blank cells are skipped, and many longer text sheets that 25.1 can't read are read. CI passes except macOS startup, which never got a machine. Merge it right after A, with no release in between: alone, it lets a wrong SHA checksum in a collection end as an empty green file. **For John:** (1) Rule-based import now refuses one checksum column beside two links. Keep that (recommended)? It's a commit of its own. With `SHA512`, such a sheet imports today, unchecked. (2) Make the four commits picked from 26.2 and the line limit their own PR, and merge it first (recommended)? |
| E2 | From E's branch | On 26.2, finding the delimiter of a text workbook reads whole lines, which can be slow for a crafted file on older Python patch releases | Waiting | Only in unreleased 26.2 and `dev`. Small fix: cap the length of the sampled line. E's branch picks the same commit |
| F | 3, 26 | Workbook headers such as Urine and Sample type are taken for links or file types | Waiting | |
| G | 6 | The run form fills several inputs with the same dataset | Waiting | |
| H | 12 | Uploaded files are paired by order, not name | Waiting | |
| I | 14 | Sample sheet grid: Tab overwrites names, and tables without a header lose data silently | Waiting | |
| J | 21 | An empty optional number cell stops a pasted sample sheet | Waiting | |
| K | 18 | The sample sheet grid ignores column validators | Waiting | |
| L | 19 | Workbook list identifier mistakes end in a 500 | Waiting | The number and date causes were fixed by #25540 |
| M | 33, 37 | Cut drops `#` lines and splits quoted CSV text, both silently | Waiting | |
| N | 25 | A deleted failed download takes the name of a workflow input | Waiting | |
| O | 9 | Two files from one upload request block workflow extraction | Waiting | |
| P | 34 | Auto Build List pairs culture_1 with culture_2 | Waiting | |
| Q | 38 | A page made from an invocation ignores the content sent with it | Waiting | |
| R | 41 | STAR outputs lose the genome after a data table reload | Waiting | |
| S | 40 | Editing a paired sheet can lose a cell's text | Waiting | |
| T | 42 | A good compressed GTF gets a type warning | Waiting | |
| U | 17 | A failed run's message uses the inner workflow's step numbers | Waiting | |
| V | 20 | A subworkflow stays gray with a clock in a finished run's diagram | Waiting | |
| W | 7 | The History Graph is empty without tool requests, with a misleading message | Waiting | |
| X | 16 | A red item cuts its message off before the reason | Waiting | |
| Y | 23 | Card buttons have no accessible name when narrow | Waiting | |
| Z | 22 | At 200% zoom the side panels leave no room for the middle | Waiting | |
| AA | 11 | The bad workbook message stays after a good workbook | Waiting | |
| AB | 10 | Notebook tables count columns from 0, and `id="center"` is there twice | Waiting | |
| AC | 2 | `/api/whoami` fails with the bootstrap admin key | Waiting | |
| AD | 43 | Phone layout problems not covered by #25617 | Waiting | The two worst come from Marius's open #25498 |

## In tools-iuc

These need a fix in `galaxyproject/tools-iuc`. The issue and branch processes above only cover `galaxyproject/galaxy`, so they come last.

| Row | Findings | Problem | Stage | Outcome |
|---|---|---|---|---|
| IA | 27 | DESeq2 joins count tables without comparing genes | Waiting | |
| IB | 36 | heatmap2 draws wrong colors for decimal commas | Waiting | |
| IC | 28 | DESeq2 reads the last column of a table without column names | Waiting | |
| ID | 45 | BEDTools either-side overlap includes a pair that only touches | Waiting | |
| IE | 31 | Compute stops at NA in a column it doesn't need | Waiting | |

## Already handled before this triage

| Findings | Problem | Where it stands |
|---|---|---|
| 1 | The upload icon does nothing | Merged for 26.2 in [#25552](https://github.com/galaxyproject/galaxy/pull/25552) |
| 5, 15 | Wizard cards need a mouse | [#25631](https://github.com/galaxyproject/galaxy/issues/25631), branch `issue_25631_keyboard_wizard_cards` ready, no PR |
| 8 | The focus can't leave a notebook cell | #25631, branch `issue_25631_keyboard_notebook_cell_26_2` ready, no PR |
| 13 | Enter on Connect output removes a connection | #25631, branch `issue_25631_keyboard_workflow_editor_26_2` waits for John's scope decision |
| 44 | Typed text disappears from a new report | [#25616](https://github.com/galaxyproject/galaxy/issues/25616), branch `issue_25616_page_editor_double_load_26_1` ready, no PR |
| 43, sample sheet part | The pasted sheet form is cut off when narrow | [#25617](https://github.com/galaxyproject/galaxy/issues/25617), branch `issue_25617_sample_sheet_narrow_26_0` ready, no PR |
