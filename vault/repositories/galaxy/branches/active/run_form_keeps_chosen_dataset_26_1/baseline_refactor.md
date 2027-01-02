Run via claude-opus-5-6.

Three refactorings now come before the fix, after the baseline tests: reading the values of a request, finding chosen options by key, and one shared function that loads more options.

The final code is the same as before. Only the commits are new.

## Extract getRequestedValue from the simple workflow run form

The code that reads a landing request or rerun moves from `WorkflowRunFormSimple.vue` to `startValues.ts`. The fix calls it before the form exists, for both forms. No change in behavior.

## Find the chosen options of a data input by key

- `FormSelect.vue` and `FormData.vue` build an index of the options once, instead of searching the list for each chosen item. The test that counts the reads is in this commit; it fails on the base.
- `FormData.vue` gets the chosen options and the default option separately. The fix needs to tell them apart.
- Which option is selected doesn't change.

## Share the loading of more options between the workflow run forms

Both run forms had a copy of this code. It is now `loadHistoryOptions` in `historyOptions.ts`. The fix adds the filter for collections that fit, the page limit and the check for outdated answers.

Requests, options and selected values were compared with the base in both forms. The only difference is that loaded options now have `batch: false`, as the options on the server's first page already do.

## Left in the fix

- The change of `onUpdate` in `WorkflowRunDefaultStep.vue` to `async`: without the lookup it has no purpose.
- `defaultToFirstOption` in `FormSelect.vue`: only the fix uses it.
