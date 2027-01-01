Run via opus at high effort.

- [ ] What does the user see when it fails? Separate datasets turn red with the reason, and a refused sheet gets a message. In a collection, a wrong checksum shows nothing until `collection_bad_checksum_25_1` is merged.
  <details>

  - **Wrong checksum, separate datasets, rule-based import:** the dataset is red in the history. Its details say "Failed to validate upload with [SHA-256] - expected [...] got [...]", with the expected checksum in lowercase. The job itself ends well, so the import page still says "Data imported and should be available in your history." (`RulesStandalone.vue`).
  - **Wrong checksum, collection, rule-based import:** the upload job records the same message, but `_populate_elements` in `discover.py` doesn't use it. The result is an empty green dataset. MD5 columns already did this. SHA-1 and SHA-256 columns are new to it: before `3a966e2380d`, Galaxy refused the whole import. This is why the item fails. It passes once the other branch is merged first, or together with this one.
  - **One checksum column beside two links, rule-based import:** a red alert above the wizard, and nothing is imported: "There was an error processing the file. The supplied workbook has rows with two URIs, so each kind of checksum needs two columns, one for each URI. Relevant headers are ['MD5']".
  - **The same sheet as a sample sheet:** it isn't refused. The checksum goes with the forward file, and the reverse file isn't checked. Nothing says so.
  - **Delimiter can't be guessed, rule-based import:** the same red alert: "The provided content is not a parsable as a valid CSV or TSV (or at least not one Galaxy knows how to parse). Please check the content and try again. The underlying error was [Could not determine delimiter]". A sheet with only a URI column gets this too. The text is older than the branch.
  - **Delimiter can't be guessed, sample sheet:** no message. `SampleSheetWizard.vue` line 84 only writes the error to the browser console, and the wizard goes on to the grid. This is older than the branch.
  - **SHA columns of sample sheets:** the server of 25.1 drops them, because it reads `SHA-256` but passes on `SHA256`. A wrong one goes unnoticed. MD5 columns are checked.

  **Run:** the parser with both refused sheets, and the upload script with a wrong SHA-256 for a separate dataset and for a collection. **Only read:** everything after that, so the stored state, the history, the alerts and the sample sheet wizard.

  </details>
- [x] Is the diff free of unrelated or stale generated changes? Yes!
- [x] Are unit tests not just testing the literal implementation? Yes, they check parsed rows, sent requests and error messages. One test of the delimiter sample is the exception.
  <details>

  - **The exception:** `test_sniff_sample_stops_at_an_over_long_line` (`test_workbook_util.py` line 39) calls a private function and compares with the imported `SNIFF_LINE_SIZE`. It notices when the limit isn't used, but not when its value is raised. The limit only saves time, so there is no result to test instead.
  - **Mocks:** the grid component is replaced by a stub, and the tests read the rows and columns it is given and the request that is sent. The mocked server in the rule builder tests accepts any name for a hash function. The type of `HASH_FUNCTIONS` ties the names to the API, and the Selenium test sends SHA-256 to a real server.
  - **They fail without the branch:** with the `lib` of the base, 7 cases of `test_fetch_workbooks.py` fail and the other 18 pass. At the head, all 49 tests in the three workbook files and the 3 of `test_simple_path_get` pass. The client and Selenium tests were only read.

  </details>
- [x] Are baseline tests in their own leading commits (if applicable)? Yes, `c4bdfd88b11` comes first and only adds tests.
  <details>

  - It touches three test files and no other code. Its tests describe what 25.1 already does right: MD5 columns, a lone checksum of a pair, and sheets that must not be refused later.
  - The 18 tests in its `test_fetch_workbooks.py` pass at that commit. Its three client tests were only read, and should pass there too.

  </details>
- [x] Are the comments free of excess archeology? Yes.
- [x] If comments contain some description of previous implementation, bugs, etc.. - what purpose do they serve? N/A
  <details>

  The closest are two comments in the commits from 26.2, `workbooks.py` line 322 and `sample_sheet_workbook.py` line 574. They say that unknown columns are skipped "instead of shifting the values" after them. That gives the reason for reading by position, and it makes sense without the history.

  </details>
