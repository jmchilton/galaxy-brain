Screenshots successfully obtained.

Both are from the browser tests in `test_beta_upload_collection.py`. The image files aren't committed here.

| File | Shows |
| --- | --- |
| `screenshots/upload_list_repeated_names.png` | Three local files, two of them called `quant.sf`. The collection settings announce `quant.sf → quant_1.sf` |
| `screenshots/upload_list_paired_names.png` | Two links as a list of pairs. The preview shows the pair and its name |

- **The pair in the second one is called `.bed`**, because `1.bed` and `2.bed` only share the extension. That is how Galaxy names it today, and there is a separate [prepared issue](../../../issues_incubator/incubating/paired_list_identifier_only_extension/index.md) for it. The name is now visible before the upload.
- **The first one has a tooltip over the table**, from the mouse position of the test.
- The test of pairs took no screenshot before, so a line was added for it.

## For the PR description

Cut from a separate run during polishing, as the two above have a tooltip and the name `.bed`:

| File | Shows |
| --- | --- |
| `screenshots/same_names_before.png` | Without the fix: "a list with 1 txt dataset" after uploading two files |
| `screenshots/same_names_now.png` | With the fix: "a list with 2 txt datasets" |
| `screenshots/same_names_form_list.png` | The form announces `quant.sf → quant_1.sf` |

They have to be hosted when the PR is opened.
