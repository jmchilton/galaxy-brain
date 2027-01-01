Run via Opus 5.6 at inherited effort.

# Screenshot debrief

Screenshots successfully obtained. They come from the last complete Playwright run (11 passed), and the one of the rule builder from a run after it. The messages are all readable and next to the form they belong to.

## Kept, in `screenshots/`

| Screenshot | Test | What it shows |
|---|---|---|
| `data_landing_failed_download.png` | `test_failed_download_reported` | **Data landing, partly failed.** An orange message says that some of the data could not be imported and the rest is in the history. It lists 2 and 4 with the reason, and both are red in the history. **Import** is disabled and the table is gone. |
| `data_landing_all_downloads_failed.png` | `test_failed_download_corrected_and_imported` | **Data landing, all failed.** A red message with the reason. The table is still there with the edited name, and **Import** can be used again. |
| `rules_failed_download.png` | `test_rules_failed_download_reported` | **Rule builder, partly failed.** The failed dataset and the reason, a hint to leave out the data that arrived, **Okay** to go back to the rules, and **Import** disabled. |
| `workflow_run_sample_sheet_download_failed.png` | `test_collection_input_sample_sheet_corrected_after_failed_download` | **Sample sheet, a link gives 404.** The red message has Galaxy's reason with the link. The sheet still has the typed "control", and the workflow input is empty and required again. |
| `workflow_run_sample_sheet_link_corrected.png` | the same | **A corrected link** typed into the sheet, with its cell still open. The message of the failed import stays until the next one. |
| `workflow_run_sample_sheet_selected_while_importing.png` | `test_collection_input_sample_sheet_selected_while_importing` | **Sample sheet while importing.** The collection is selected and the workflow can be run. The sheet is hidden. |
| `BEFORE_workflow_run_sample_sheet_selected_while_importing.png` | the same | The same view with the client from before the change. Only the spinners differ, so this view stayed as it was. |

The BEFORE picture was taken at `e05f0758293`, which had new tests but the old client, apart from two selectors. No picture shows an old form after a failed download, so there is no before and after for the main change.

## Fixed after looking at them

- **The rule builder's picture was cut off on the left,** because the wizard's steps are wider than the panel next to the toolbox. The test now closes the toolbox.
- **The rule builder's list had no bullets.** A style of `CollectionCreator.vue` removed them.
- **"Leave it out if you import again"** was unclear with the failed items listed right below it. It now says "Leave out what was imported if you import again."

## Could be better

1. **A partial failure is red in the rule builder and orange on the data landing page.** Small. `warningmessagelarge` exists for the orange look.
2. **The data landing page doesn't say why Import is disabled** after a partial failure, or what to do about the failed items. This belongs to the open question of whether to offer them again.
3. **The sample sheet's message names the link, not the sample,** and gives the link twice. The sheet cuts long links off, so finding the row can mean widening the column. **Import** is below the visible part of the page. The text is Galaxy's own.

The name "Unnamed dataset" is known: Galaxy drops the name of a failed dataset in a folder.

## Without a picture

- **A missing link in the sample sheet,** the message of the newest commit. It was seen once in a real browser with a throwaway test (Playwright): the message named the right column and row, and the sheet stayed. Its picture caught the message sliding in, so it isn't kept.
- **"Could not check the import, trying again"** in all three forms. It needs failing status requests, so it's hard to get in a browser test.
- **"Error importing data: ..."**, when Galaxy refuses the request or the job itself fails.
- **Rule builder when everything failed,** and the rule builder and the data landing page while importing.
- **More than ten failures,** with "and N more".
- **The sample sheet after the corrected import succeeded.** The test checks it without a picture.

## Not kept

- **`data_landing_fetch_grid_edited`, `..._chipseq_table_full`:** the same as before the change, apart from names.
- **`..._chipseq_sheet_created`:** it says "successfully created!" now and "is being imported" before the change. That is timing: runs of this branch have shown both.
- **The other ChIP-seq, collection, rules example and paired list pictures:** views that the branch doesn't change. I opened some of them, not all.
