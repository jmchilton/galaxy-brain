Run via Claude Opus 5.6 at medium effort.

- [x] What does the user see when it fails? The input says why the chosen dataset can't be used, for example "Dataset 1 has been deleted. Please choose another one.", and the workflow can't run until the user chooses again.
<details>

- **The chosen item can't be used:** the message says that it has been deleted or discarded, has failed, has datasets that failed, or doesn't fit the input. The input keeps its name.
- **It isn't in the current history:** the input looks empty and says "The chosen dataset isn't in this history. Please choose again."
- **Looking it up fails when the form opens:** the same message appears, although the item may be in the history. The run is blocked, and the next change of the history tries again.
- **Looking it up fails when the history changes:** the form keeps its present options and the choice. Only the browser console has a warning.
- **Looking it up fails when switching forms:** the form stays as it is, with the message "Form not changed: The chosen items couldn't be looked up in the history. Please try again."
- **Loading more options fails:** nothing is shown, as before. Only the console has a warning.
- **Loading the new options of a tool step fails:** the step shows the error, as before.
</details>

- [x] Is the diff free of unrelated or stale generated changes? Yes!

- [x] Are unit tests not just testing the literal implementation? Yes, most of them use the real form against a fake server and check what is shown and which datasets the workflow is run with.
<details>

- **`WorkflowRunChosenData.test.ts`** mounts the whole run form, clicks options and buttons, and reads the submitted request.
- **`chosenItems.test.ts` and `historyOptions.test.ts`** check the resulting options and messages. The server is fake, the code isn't.
- **Closest to the code:** `WorkflowRunDefaultStep.test.js` checks the `pinned` and `missing` values that the step hands to its form, and `historyOptions.test.ts` checks the limit of 10 pages.
- **The test for speed** in `FormData.test.ts` counts how often IDs are read. It holds for any code whose work doesn't grow with the square of the number of datasets.
</details>

- [x] Are baseline tests in their own leading commits (if applicable)? Yes, the first commit has only tests, and all 11 pass without the fix.
<details>

Checked by running them on a copy of that commit (`2a1fcb1ba05`), which has the client code of `release_26.1`. Later commits add tests to the same file and extend its helpers, but don't change what these 11 expect. At the head of the branch, all 326 tests in `Workflow/Run` and `Form` pass.
</details>

- [x] Are the comments free of excess archeology? Yes.

- [x] If comments contain some description of previous implementation, bugs, etc.. - what purpose do they serve? N/A

- [x] Which existing workflows change behavior (if any)? None: saved workflows and runs through the API are the same, and only the form for running a workflow changes.
<details>

- **Runs from the form can use other data than before:** the chosen dataset and not the newest one.
- **Runs from the form can be blocked where they weren't:** if the chosen item was deleted, failed, doesn't fit, or is in another history. This includes optional inputs, until the user picks another item or empties the input.
- **Landing requests** that name data as the API does (`{src, id}`) now open with that data, and not with the newest dataset.
- **Reruns in the expanded form** now start on the original inputs.
- **Tool forms** share some of the code. Three small things change there: datasets set to **Unlinked** stay so when a form opens with them, a validation message goes away when its reason does, and a chosen dataset without the tag that the input asks for is kept.
</details>

- [x] Who hits this in practice and what is the evidence? Anyone who picks an older dataset in a busy history; two Galaxy developers reported the loss when switching forms in #11136, and the loss when the history changes was seen in a browser but has no user report.
<details>

- **Switching forms:** in #11136, one of them "spent way too long not noticing it but wondering what's going on with the workflow runs". The issue has been open since January 2021.
- **The history changes:** reproduced in a browser with 60 datasets. It needs a choice that isn't among the 50 newest datasets that fit the input. It came with #22643 in 26.1; in 26.0 the dataset stays.
- **Why there may be no reports:** the form gave no message, so a user may not notice that the wrong dataset was used.
</details>

- [x] Were simpler or existing approaches considered? If yes, describe which and why they weren't pursued. If no, why not? Yes, five; each leaves some choices lost, makes the form slow again, or needs an API change in a release branch.
<details>

- **Let the server add the chosen items, as for tool forms:** the run form is loaded without its values, so the API would have to change. Collections would also need the fix for #24219 first.
- **Remember the option that was picked:** the smallest change. It doesn't help landing requests and reruns, which only have an ID, and a deleted dataset would stay chosen without a message.
- **Empty the input:** safe for required inputs, but users would lose their choice whenever a job finishes.
- **Load all options again:** brings back the slow forms that #22643 fixed.
- **The same fix without the form switch and the search filter:** about 290 lines less. One click would still swap the choice, and the form would offer collections that it refuses later. It is kept on [its own branch](https://github.com/jmchilton/galaxy/tree/run_form_keeps_chosen_dataset_26_1_alt_original_scope).
</details>
