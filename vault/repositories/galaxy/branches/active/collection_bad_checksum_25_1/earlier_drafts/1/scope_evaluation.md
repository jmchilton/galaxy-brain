Run via Opus 5.6 (`claude-opus-5-6`); effort not known.

# Scope evaluation

**Recommendation: expand, with three small items, in this order.** All three fit `release_25.1`.

1. **Show why an archive failed when the target isn't a collection.** For `hdas` and library targets the reason is lost today, and the files beside the archive are lost too. The branch's new archive checks send more imports down this path. Code in the fetch job and tests; no API change.
2. **Accept checksums on the target itself and on `extra_files`.** The request model drops them without a word. The fetch job already checks them if they arrive. API schema and tests.
3. **Make `allow_failed_collections` a real field of the fetch API.** It's how a user opts out of this branch's new behaviour, but it isn't in the API schema, and requests that upload files lose it. API schema and tests.

Leave the other candidates out. Whether a wrong checksum should fail the collection or only the file is still [John's choice](#fail-only-the-file-not-the-collection), and none of the three items depends on it.

Reviewed at `09ffe8347c0`. "Ran" means a small script that calls `data_fetch.main` or the request model directly (`/var/tmp/bcc/scope_expand.py`, `scope_models.py`, `scope_form.py`). No server or API test was run.

## Possible Decompositions

The branch adds 231 lines and removes 55: 66 added in code, 165 in tests. It could split like this, in landing order:

| | Piece | Contains | Needs |
| --- | --- | --- | --- |
| 1 | Each element of a fetched collection gets its own state and info | the picks from #25490 and `3832e83a8cd`: `discover.py`, element state tests | – |
| 2 | A failed download no longer leaves the job running | the name of a failed element, `test_upload_collection_allow_failed_download` | 1, for its test |
| 3 | Every checksum in a request is checked | the picks from #25489, `_item_hashes`, uploaded and linked archives, SHA keys | – |
| 4 | A wrong checksum fails the collection | `_element_errors`, the names in the message, the `list:paired` test | 1, so that opting out works |

A coarser split is 1 and 2 (element states), then 3 and 4 (checksums). Of the recommended items, 1 and 2 would go with piece 3, and 3 with piece 4. Pieces 2, 3 and 4 all edit `data_fetch.py`, so they'd be stacked, not parallel.

## As implemented

A wrong checksum on any file or archive in `elements` is noticed. In a collection it fails the collection and names the file, unless `allow_failed_collections` is set. That setting now works for failed downloads too.

| Pros | Cons |
| --- | --- |
| <ul><li>Fixes the reported problem, and the ways around it that the reviews found</li><li>Only the fetch job and `_populate_elements` change; no API schema</li></ul> | <ul><li>A wrong checksum on an archive in an `hdas` or library target now imports nothing and gives no reason</li><li>A checksum on the target or on `extra_files` is still ignored</li><li>The way to opt out is undocumented, and doesn't work with uploaded files</li></ul> |

## Expansion 1: show why an archive failed outside a collection (recommended)

When an archive can't be fetched, checked or unpacked, put an element in error, with the reason, in its place. Keep the files beside it. This is for `hdas` and library targets; collections keep failing as a whole.

| Pros | Cons |
| --- | --- |
| <ul><li>Same symptom as the issue: a bad file and no message</li><li>The branch sends more imports down this path than before</li><li>Also fixes failed archive downloads, which take the same path</li><li>Job code only, about 25 lines</li></ul> | <ul><li>Not about collections, so the PR title needs to be wider</li><li>Conflicts a little with `dev`, next to the conflict that's already there</li></ul> |

<details><summary>Details</summary>

**What happens now.** `_fetch_target` expands all archives of a target in one `try`. If one fails, `elements` becomes `[]` and the reason goes in the target's `error_message`. `collect_dynamic_outputs` reads that message only for `hdca` targets.

Ran, an archive with a wrong MD5 beside a good file:

| Target | `galaxy.json` |
| --- | --- |
| `hdas` | no elements, neither the archive's nor the good file |
| library folder | the same |

From reading, not run: for `hdas`, Galaxy has already created a dataset for each item, and nothing marks those as failed. The good file would end up `ok` and empty, which is the issue's own symptom. The API test below should show it before the fix.

**This isn't findings 4, 24 or 39.** Those are about a collection that does show the reason, while the job or a message says it worked. Here the reason is shown nowhere.

**Code** (`lib/galaxy/tools/data_fetch.py`, `_fetch_target`):

- Catch expansion errors per item, not per target, and have `_resolve_item_capture_error` turn them into the element it already makes for a failed download. That keeps the name and `object_id`, so the existing dataset gets the error.
- An item counts with everything inside it, so a bad `extra_files` archive puts its own dataset in error.
- If the target itself is the archive (`elements_from` on the target), return one failed element named after it.
- For `hdca`, keep today's result: any failed archive fails the collection, with `allow_failed_collections` too. An error element can't stand in for a nested collection; see [below](#keep-the-rest-of-a-collection-when-one-archive-fails).

**Tests:**

- Unit, in `test/unit/app/tools/test_data_fetch.py`: a bad archive beside a good file for `hdas` and for a library folder, and a target that is itself a bad archive.
- API, in `test_tools_upload.py`: `hdas` with a bad archive and a good file. The good file is `ok` with its content; the archive's dataset is in error with the reason.

</details>

## Expansion 2: accept checksums on the target and on `extra_files` (recommended)

Give the request model the same checksum fields there that elements already have: `MD5`, `SHA-1`, `SHA-256`, `SHA-512` and `hashes`.

| Pros | Cons |
| --- | --- |
| <ul><li>Closes the last places where a checksum is ignored silently</li><li>No change to the fetch job</li><li>Only adds optional fields</li></ul> | <ul><li>Changes the API schema on a release branch, with a regenerated `schema.ts`</li><li>A request with a wrong checksum there works today and would start to fail, which is the point</li><li>`dev` needs it as well; it arrives with the merge forward</li></ul> |

<details><summary>Details</summary>

**What happens now.** `HdcaDataItemsFromTarget`, `DataElementsFromTarget`, `FtpImportTarget` and `ExtraFiles` have no checksum fields, and pydantic drops unknown ones. Ran: `MD5`, `SHA-1` and `hashes` all disappear from each of these. `fetch_data.py` is the same on `dev` in this respect.

The implementation review counted `extra_files` as fixed. That holds for the fetch job, but its script skipped the request model, so it doesn't hold for the API.

**The job is ready.** Ran, with the checksum put straight into the job's request: a wrong `hashes` entry or `SHA1` on a target fails it with the reason, a right one imports, and a wrong `SHA1` on `extra_files` is refused.

**Code** (`lib/galaxy/schema/fetch_data.py`): move the five fields from `BaseDataElement` to a small shared base class, and use it for `BaseDataElement`, `ItemsFromModel`, `FtpImportTarget` and `ExtraFiles`. Then regenerate `client/src/api/schema/schema.ts` with `make update-client-api-schema`, once for items 2 and 3 together. `release_25.1` has taken schema rebuilds before (`f43eb1ef3cc`).

**Tests:**

- Unit, in `test/unit/webapps/api/test_fetch_schema.py`: the fields survive on each of the four models.
- API: one collection target that is itself an archive URL, with a right and a wrong checksum. `_fetch_archive_with` can be extended for it. One upload with a wrong checksum on `extra_files`.

Do this after item 1. Otherwise a wrong checksum on an `hdas` or library target goes from ignored to nothing imported and no reason.

</details>

## Expansion 3: make `allow_failed_collections` a field of the fetch API (recommended)

Declare it on the fetch payload, with a description of what it keeps and what it doesn't.

| Pros | Cons |
| --- | --- |
| <ul><li>The branch makes more imports fail, so the way out should be findable and work</li><li>Makes it work for uploaded files</li><li>One field, in the same schema rebuild as item 2</li><li>A browser setting, tracked separately, would need it anyway</li></ul> | <ul><li>Makes an undocumented setting official</li></ul> |

<details><summary>Details</summary>

**What happens now.** Only `data_fetch.py` and tests mention the setting, on `dev` too. JSON requests keep it because the payload allows extra fields. Requests that upload files (`multipart/form-data`) are built by `as_form`, which passes on declared fields only. Ran: those are `history_id`, `landing_uuid` and `targets`. So someone who uploads files with checksums can't opt out.

**Code** (`lib/galaxy/schema/fetch_data.py`): `allow_failed_collections: bool = Field(False, description=...)` on `BaseDataPayload`. `dev` added `preferred_object_store_id` in the same place. The description should say that failed files are kept in error, and that an archive that can't be unpacked still fails the whole collection.

**Tests:** an API test that uploads two files into a list, one with a wrong MD5, with the setting on. It covers the form route and the setting.

Data landings store only `targets`, so they still can't set it. Leave that.

</details>

## Fail only the file, not the collection

Put the bad file in error and keep the collection, as `dev` does now. **This is John's choice about behaviour, not a change of scope.**

| Pros | Cons |
| --- | --- |
| <ul><li>Good files don't have to be fetched again</li><li>Matches what #25490 shows on `dev`</li><li>The browser can't set `allow_failed_collections`, so today it can't keep the good files</li></ul> | <ul><li>A wrong checksum and a failed download would then be treated differently</li><li>The collection looks imported, and tools can be started on it</li></ul> |

It's one place to change: `_element_errors` would skip checksum errors. The rest of the branch and all three expansions stay useful either way. The `list:paired` test and the PR text would change.

## Keep the rest of a collection when one archive fails

With `allow_failed_collections`, keep the other subcollections when one archive can't be unpacked. **Not recommended here.**

| Pros | Cons |
| --- | --- |
| <ul><li>The setting would do what its name says</li></ul> | <ul><li>Needs a design: what stands in for the missing subcollection?</li><li>Not new, and nothing is hidden: the collection fails with the reason</li></ul> |

<details><summary>Details</summary>

An archive in a collection becomes a subcollection. The collection builder accepts only subcollections at that level, so an error dataset there would raise an assertion. An empty subcollection would hide the failure. Marking just that subcollection as failed needs support in the builder and wherever a collection's state is worked out. Item 3 documents the limit instead.

</details>

## Elements with the same name replace each other

`CollectionBuilder.add_dataset` keeps only the last element with a given name. **Not recommended here; worth its own finding.**

| Pros | Cons |
| --- | --- |
| <ul><li>Can hide a failed file, or a good one</li></ul> | <ul><li>Happens to good files as well, so it isn't about failures or checksums</li><li>The builder also serves ordinary tools</li><li>Needs a decision: refuse, rename or keep both?</li></ul> |

## Elements of a failed job's `galaxy.json` collection are `ok`

If a tool describes a collection in `galaxy.json` and then fails, the elements are still `ok`. Pass `final_job_state` through `persist_elements_to_hdca`, as `persist_hdas` does. **Not recommended here; a good small branch of its own.**

| Pros | Cons |
| --- | --- |
| <ul><li>About three lines, next to the picked `_populate_elements` change</li><li>`dev` has it too</li></ul> | <ul><li>Changes ordinary tools, not imports: a fetch job writes `galaxy.json` last, so one that crashes has none</li><li>Needs a new test tool that writes a collection and then fails</li></ul> |

This is the closest call of the items left out. Adding it later costs nothing.

## Contract to the proposal

Only fail the collection on a wrong checksum, with the `_populate_elements` pick. Drop the archive checks, SHA keys, names and the stuck job fix.

| Pros | Cons |
| --- | --- |
| <ul><li>About half the code, and one clear subject</li></ul> | <ul><li>Wrong SHA checksums and wrong checksums on archives would still be accepted silently</li><li>Without the stuck job fix, opting out can leave a job `running` forever</li><li>Throws away tested work that `dev` partly has</li></ul> |

Not recommended. If the PR feels too large, split it as above.
