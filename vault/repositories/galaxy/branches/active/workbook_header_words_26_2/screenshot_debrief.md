# Screenshots

Screenshots successfully obtained, with Playwright on the final head `bbec37c3ae3`. All four show what they should.

| Screenshot | Shows |
| --- | --- |
| `workflow_run_sample_sheet_extra_columns.png` | A sample sheet with six extra columns. The message names the four that are ignored. The samples keep their own links and names, and the grid has the group and name tags |
| `rule_builder_workbook_unrelated_columns.png` | The rule-based import of a sheet with `Genotype`, `Urine` and `Genome size`. The message names them, and only the three other columns have rules |
| `rule_builder_second_workbook.png` | The same sheet, uploaded while another one was in the rule builder. The rules are those of the new sheet, and the collection still needs a name |
| `workflow_editor_column_name_galaxy_reads_itself.png` | The workflow editor refuses "Genome build" as a column name |

The samples' links start with `base64://`, because the test brings its own files.
