# Workflow run form replaces the chosen dataset with the newest one when the history changes

If you choose an older dataset in the workflow run form, the form can swap it for the newest one when the history changes, and the workflow runs on the wrong data.

![Top: sample_05.txt is chosen. Bottom: a job has finished, and the input holds other_job_output.txt. The green tick is still there](https://raw.githubusercontent.com/jmchilton/galaxy-brain/main/vault/repositories/galaxy/issues_incubator/incubating/run_form_chosen_dataset_replaced/before_after.png)

Top: `5: sample_05.txt` was found with the search and chosen. Bottom: the same form a few seconds later, after a job finished. Nobody touched it. The green tick stays on, there is no message, and **Run Workflow** uses `61: other_job_output.txt`.

It happens when the chosen dataset isn't among the 50 newest that fit the input. Seen in a browser on `dev`, in a history with 60 datasets or 55 lists unless the row says otherwise:

| What the user does | What the form holds afterwards |
| --- | --- |
| Chooses an older dataset by search or scrolling, then a job finishes | ❌ The newest dataset |
| Chooses the oldest of 48 datasets, then five more arrive | ❌ The newest dataset |
| Chooses an older list for a collection input, then a list is added | ❌ The newest list |
| Chooses an older dataset for an **optional** input, then a job finishes | ❌ "Nothing selected" |
| Chooses 4 datasets to run the workflow on each, 2 of them older, then a job finishes | ❌ Only the 2 newer ones |
| Opens a **landing page** whose request names an older dataset | ❌ The newest dataset, from the start |
| Reruns an invocation that used an older dataset | ❌ The newest dataset, but marked as changed |
| Chooses an older dataset in a **tool form**, then a job finishes | ✅ Still the chosen dataset |

It's a regression in 26.1. The first row gives the same result in 26.1 and 26.2, and in 26.0 the chosen dataset stays. The same goes for landing pages.

In the expanded run form, inputs of the workflow behave as in the first row. A dataset input of a tool step is worse: an older dataset can't be chosen at all. It shows for a moment, then the newest one is back.

A workaround in the simple run form: drag the dataset from the history into the input. Then it stays chosen.

<details><summary>Steps to reproduce</summary>

1. Put 60 text files in a history.
2. Open a workflow with one required dataset input that accepts text files.
3. Search for the fifth file in the input and choose it.
4. Upload another text file, or wait for a job to finish.
5. The input shows the new file. Run the workflow: the invocation's input is the new file.

[The script](https://github.com/jmchilton/galaxy-brain/blob/main/vault/repositories/galaxy/issues_incubator/incubating/run_form_chosen_dataset_replaced/reproduce_browser.py) for all rows, and [its results](https://github.com/jmchilton/galaxy-brain/blob/main/vault/repositories/galaxy/issues_incubator/incubating/run_form_chosen_dataset_replaced/results.json).

</details>

<details><summary>Cause</summary>

- When the history changes, [`WorkflowRun.vue`](https://github.com/galaxyproject/galaxy/blob/f7bed96c7b2ae7806c2027841da8c076f8694706/client/src/components/Workflow/Run/WorkflowRun.vue#L236-L243) loads the whole form again. Since 26.1 the response has only the first 50 options of each input. Options that were loaded by scrolling or searching are gone.
- [`FormData.vue`](https://github.com/galaxyproject/galaxy/blob/f7bed96c7b2ae7806c2027841da8c076f8694706/client/src/components/Form/Elements/FormData/FormData.vue#L189-L219) looks for the chosen dataset in these options. If it isn't there, a required input takes the first option, which is the newest dataset. It can't tell "nothing was chosen" from "the chosen dataset isn't in the list". Landing requests and reruns go through the same code when the form opens.
- Tool forms send their values along, and the server adds chosen datasets that aren't on the page as `pinned`. The run form sends no values.
- For a tool step in the expanded form, the server does send `pinned`, but [`WorkflowRunDefaultStep.vue`](https://github.com/galaxyproject/galaxy/blob/f7bed96c7b2ae7806c2027841da8c076f8694706/client/src/components/Workflow/Run/WorkflowRunDefaultStep.vue#L135-L153) only takes over `options`. Choosing a dataset already triggers a reload there.

</details>

## Context

Regression from 🔀 #22643 (26.1), which loads the options in pages. 🔀 #23384 (26.1) fixed loading further pages in the run form, but not what happens to a choice from them. Related to 🎯 #24219, the same loss for collections in tool forms: the fix proposed there is on the server and doesn't reach the run form.

## Proposed Approach

The form never swaps a choice for another dataset. If a chosen dataset isn't among the loaded options, the run form looks it up by its ID and keeps it in the list. It takes the first option only if the input has no value yet.

<details><summary>Details</summary>

- **One lookup for every case:** choices made by hand, landing requests, reruns, several datasets, optional inputs, collections. The run form already queries the history contents for searches, and that API can filter by ID (`type_id-in`), so one request can cover all missing items of the current history.
- **The lookup comes first:** `FormData` sends its value when it opens and each time its options change. If the new options arrive before the lookup is done, the choice is already lost.
- **A deleted dataset:** the input should do what the tool form does: keep showing its name, say "the previously selected dataset has been deleted", and block the run until the user chooses again.
- **A dataset whose job failed** needs the same, with its own message.
- **A hidden dataset** is still a valid input and should stay chosen.
- **A dataset from another history,** for example after the user switches histories with the form open: the lookup doesn't find it. The input should then be empty and say why, not take the newest dataset.
- **Both run forms** have their own copy of the code that loads options. The lookup should be one shared function.
- **Tool steps in the expanded form** need `pinned` from the response as well.
- **Values that the server fills in** aren't choices. For a collection input, this can be a collection that the input doesn't offer. The form must not keep it only because it has an ID.

</details>

<details><summary>Also lost without 50 datasets</summary>

All were seen on `dev`, and deleted and converted datasets in 26.0 too. They end in the same lines of `FormData.vue`, so the lookup should cover them in the run form.

- **Deleted:** a chosen dataset from the first page is deleted. The run form takes the newest one without a message. The same happens if it is hidden.
- **Failed:** the output of a running job is chosen, and the job fails. The run form takes the newest dataset without a message.
- **Converted:** a FASTA file is chosen for a tabular input, listed as `1: old.fasta (as tabular)`. Then another job converts it. The list now has the converted dataset, which has another ID, so the choice is lost. This happens in tool forms too.

</details>

## Alternative Approaches

The choice should survive, wherever it came from. Each alternative covers only part of that or changes more.

<details><summary>Alternatives In Detail</summary>

### Alternative: The server adds the chosen datasets, as for tool forms

The run form sends its values with each reload, and the response has them as `pinned`. Forms would then work the same way, and the server can also say that a dataset was deleted. But the run form is loaded with a `GET` without values, so the API has to change, and collections need the fix for #24219 first.

### Alternative: `FormData` remembers the option that was picked

The smallest change, since it already does this for dragged datasets. It doesn't help with landing requests and reruns, which only have an ID. And a deleted dataset would stay chosen with a tick: that is what happens to a dragged one today.

### Alternative: Leave the input empty

Safe for required inputs, because the run is blocked. But users lose their choice whenever a job finishes, and an optional input would still be dropped without a word.

### Alternative: Load all options again

As before 26.1. This brings back the slow forms that #22643 fixed.

</details>
