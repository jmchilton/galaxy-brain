# Initial implementation debrief

The sample sheet form, Rule-based Data Import and the data landing page now say which data failed to import and why. Before, they reported success whenever the fetch job was `ok`, which it also is when a download failed. The job's state is unchanged, and the API description tells clients what else to check.

## Choices

- **How failures are found:** once the job is done, the client asks the history for the datasets and collections that the job created. At most one request for each of the two types, limited to what was added since the import. A request for each item would be too many for large imports, and the response doesn't name every item.
- **Items that aren't linked to the job:** Galaxy doesn't link what only the running job creates (nested elements, the contents of archives, collections without a name). These count when the request can lead to them. Such items of another import running at the same time can be listed too.
- **Partial failure:** the failed items are listed with the reason. The data landing page doesn't allow the same import again, as that would duplicate the data that did arrive. If everything failed, it does.
- **Values typed into the sheet:** the grid stays in the page, hidden, while importing. That wasn't enough in the workflow run form, which passes equal but new column definitions when it selects the collection, so the wizard keeps the old ones.
- **A failed check** is repeated every three seconds like the job status, and the forms say so.
- **Refused requests:** the form shows Galaxy's reason.

The rule builder now follows its import with the same composable as the other two forms, instead of its own polling.

## Reused work

Two commits come from an unposted review branch for #25258: a required input stays empty after its import failed, and the wizard stays when a history refresh fails. Without them a failed sheet was replaced by another collection, or the form was lost.

## Not changed

- An archive of separate datasets that can't be downloaded still reports success: nothing is created that could say otherwise. It needs a change on the server and is tracked separately.
- A nested element gives an extra, empty dataset with the name of the folder.

## Tests

- **API:** one new test, passes. It pins down what the forms rely on.
- **Vitest:** the form tests pass (34). A run of all related folders gave 815 passed and 4 failed on a busy machine: three timeouts, and one real flaw in the new tests, a form left mounted that kept polling. That is fixed; the full run wasn't repeated.
- **Playwright:** three new tests and the three existing ones next to them pass. The two sample sheet tests need the local test HTTP server, which Galaxy's tests don't use with an external Galaxy, so they ran with a small plugin from outside the repository that turns it on.
- `vue-tsc`, eslint and ruff: no errors.

## Snapshot

```
created /home/ubuntu/projects/repositories/galaxy-brain/vault/repositories/galaxy/branches/active/fetch_import_failures_26_2/differential-review/snapshots/20270101T040706Z-implementation-689d7335b730.json
  implementation @ 689d7335b730 vs origin/release_26.2 (merge-base 520a322803ff)
  first snapshot: 5 commits, 23 files, 70 hunks
```
