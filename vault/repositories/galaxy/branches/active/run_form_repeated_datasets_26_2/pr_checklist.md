Run via Claude Opus 5.6 at medium effort.

- [x] What does the user see when it fails? An empty, required input with a note that says why, and the workflow can't be run until a dataset is chosen.

  <details>

  - **The note:** "The newest dataset that fits here also fits another input. Please choose a dataset." Collection inputs have the same note for collections. It goes away once something is chosen.
  - **Simple form:** "Run Workflow" is disabled.
  - **Expanded form:** clicking "Run Workflow" doesn't start the run. The empty input shows an error.

  **Where a dataset can still be repeated, without a message:** only what the inputs would start on is compared. A landing request or the user can still put a dataset into one input that another one holds too. That was so before.

  **A rerun in the expanded form** ignores the old values, as before (#24176). Inputs that would start on the same dataset are now empty there. A rerun in the simple form still fills in the old values.

  </details>
- [x] Is the diff free of unrelated or stale generated changes? Yes!
- [x] Are unit tests not just testing the literal implementation? Yes, they check the text a user sees and the options the server sends.

  <details>

  - **Client unit test:** the note shows for an empty data or collection input, goes away after a choice, and never shows for a text input.
  - **Client unit test of the input (`FormData`):** it stays empty although it has options, also after new options arrive.
  - **Python unit tests:** four existing tests now also check that converted datasets are marked as converted.
  - **API tests:** they create real histories and check which inputs start empty and which are filled. They cover datasets, collections and conversions.
  - **Browser tests:** they cover the simple form, the expanded form, a rerun in the simple form and a landing request.

  </details>
- [x] Are baseline tests in their own leading commits (if applicable)? Yes, `6738a45b282` has only a test and comes first.

  <details>

  It checks what doesn't change: inputs start on the newest dataset or collection that fits, and an optional input starts empty. The tests for the new behavior are in the same commits as the code they test, except the unit test of `FormData`, which is in the last commit (`584ffb44874`).

  </details>
- [x] Are the comments free of excess archeology? Yes.
- [x] If comments contain some description of previous implementation, bugs, etc.. - what purpose do they serve? N/A
- [x] Which existing workflows change behavior (if any)? Only the run form changes, for workflows with two or more required inputs that would start on the same dataset or collection.

  <details>

  - **How many:** at least 21 of the 136 IWC workflows can be affected. 11 have two required dataset inputs with a format in common, and 10 others have two required collection inputs of the same type. Another 30 have two dataset inputs where at least one declares no format. They aren't counted, but may be affected too.
  - **It depends on the history:** if the inputs would start on different datasets, they are filled as before.
  - **One input can keep the dataset:** if only one of them takes it without converting it or mapping over it, that one stays filled. A new FASTA file still fills a genome input, although a table input could convert it.
  - **The cost:** sometimes the same dataset is right for both inputs. It then has to be chosen in each.
  - **Not changed:** how workflows run, runs started through the API, optional inputs, tool forms, and tool steps in the expanded form.
  - **API responses:** the run form data (`style=run`) has no value for these inputs, and `default_to_first_option: false`. Options that need a conversion have a new key, `implicit_conversion: true`, also in tool forms.

  </details>
- [x] Who hits this in practice and what is the evidence? Anyone who runs such a workflow from the form and overlooks an input; we saw it in real runs, but found no user report of it.

  <details>

  - **A real workflow:** with the inputs as the form filled them, all 8 jobs finished. The report showed a [believable heatmap of the wrong numbers](https://github.com/jmchilton/galaxy-field-guides/blob/main/runs/notebook-to-workflow/2026-12-27-explore-2/screenshots/both-inputs-as-filled.webp). Its columns are logFC, AveExpr and t, not samples.
  - **A small test workflow on 25.1 and `dev`:** two table inputs started on the same dataset. The run was accepted without a message.
  - **IWC examples:** `rnaseq-de-filtering-plotting` has one input for the changed condition and one for the reference. `bacterial_genome_assembly` has one for forward and one for reverse reads.
  - **Known since 2011:** Galaxy got the option `enable_unique_workflow_defaults` to avoid this. It has had no effect since 2016.

  </details>
- [x] Were simpler or existing approaches considered? If yes, describe which and why they weren't pursued. If no, why not? Yes, five; each one guesses, still lets a wrong run start, takes away useful defaults, or doesn't say why an input is empty.

  <details>

  - **Make `enable_unique_workflow_defaults` work again:** the second input would get the next dataset that fits. That is still a guess. Two files added in the order of the inputs would be swapped, which is harder to notice than the same dataset twice.
  - **Keep the choice and add a note:** the run could still start with the wrong data.
  - **Never fill a required dataset input:** simplest, and the same as #25255 for text inputs. But it takes away a default that works well for workflows with one input, which are 58 of the 136 in IWC.
  - **Empty all of them, also if only one takes the dataset without a conversion:** a simpler rule, but a new FASTA file would then also empty the genome input.
  - **Leave out the note:** less code, but an empty input without a reason looks like a bug.

  The branch reuses `default_to_first_option` from #25255.

  </details>
