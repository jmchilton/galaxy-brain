# Alt: original scope

Branch `workbook_blank_rows_26_2_alt_original_scope` at `39580f6766b`, pushed to `jmchilton`. Two commits on `release_26.2`: baseline tests, then the fix.

It is the branch as it stood before the re-scope. It differs from the working branch in one way: how a sheet whose used range runs far past its data is kept cheap to read.

- **Here:** `read_data_rows` stops reading once blank rows outnumber the other rows by more than 1000 (`BLANK_ROW_ALLOWANCE`). The workbook readers are untouched. A sample below such a gap is not read, and nothing says so.
- **Working branch:** the readers gain `iter_numbered_rows`. For Excel it yields only the rows holding a value, read from the worksheet's existing cells. There is no cutoff, so every row with data is read. It uses openpyxl's private `Worksheet._cells`.

Pick this alt if reading a private openpyxl attribute is not acceptable on a release branch.
