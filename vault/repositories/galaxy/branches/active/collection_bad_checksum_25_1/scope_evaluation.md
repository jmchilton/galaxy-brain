Run via Opus 5.6 (`claude-opus-5-6`); effort not known.

# Scope evaluation, round 2

**Recommendation: expand once more, with four small items, in this order.** About 40 lines of code without tests, and all fit `release_25.1`.

1. **Check the checksums of a file landing.** `POST /api/file_landings` accepts `hashes` for each file and drops them without a word, so a bad file is imported as good. This is the same problem as the issue, and none of the reviews found it.
2. **Find the uploaded `extra_files` of an uploaded file.** Today this always fails, with no reason given. One branch of an `if` goes away.
3. **Let `extra_files` come from a URL or a path.** The API refuses it, although Galaxy's own staging client sends it.
4. **Don't create an empty dataset for an archive that is unpacked into a history.** It stays behind, empty. Drop this one first if the branch gets too large.

Items 2 and 3 complete the `extra_files` checksums that the last expansion added: today those only work for an upload beside pasted or downloaded content.

After this the scope should be closed. What is left needs a decision about behaviour, or isn't about fetching.

**Open question for John, about behaviour and not scope:** should a wrong checksum fail the whole collection, as now, or only the file? All four items are useful either way. The first evaluation has the [pros and cons](earlier_drafts/1/scope_evaluation.md#fail-only-the-file-not-the-collection).

Reviewed at `cc91758a7e7`. "Ran" means a script in `/var/tmp/bcc/se2` that sends a request through the request model, the server's normalizing, the upload action and the fetch job, with the app and dataset creation mocked. No server or API test was run.

## Possible Decompositions

The branch adds 422 lines and removes 130, without the generated `schema.ts` (127 lines): 145 added in code, 277 in tests. By subject, in landing order, with the commits as reordered at `d186def8019` (same files):

| | Piece | Commits | Needs |
| --- | --- | --- | --- |
| 1 | Each element of a fetched collection has its own state and info | `f45dc3a8381` to `3619770f21d`, picked from `dev` | – |
| 2 | Every checksum in a request is checked: SHA keys, archives, archive targets, `extra_files` | `9b51115d890` to `cf2517d70fa` (the first three picked), `37d5acf8720`, `0fe8ac7a906`, `e7cbc1898cd` | – |
| 3 | A failed download no longer leaves the job running | `a09429503b7` and its test, in `e0ed5f83a9b` | 1, for the test |
| 4 | A wrong checksum fails the collection, and `allow_failed_collections` is documented | `003eced1a16`, the other tests in `e0ed5f83a9b`, `7d9da80998f` | 1, 3 |
| 5 | A failed archive gives its reason and keeps the files beside it | `6d623cfd141`, `0936634944f`, `4c3b929c4aa` | 2, 4 |

Coarser options:

- **Two PRs:** pieces 1 to 4 (checksums and collections), then 5 (archives).
- **Three PRs:** piece 1, then 2 to 4, then 5.

Of the new items, 1 belongs to piece 2 and 4 to piece 5. Items 2 and 3 could be a PR of their own, "fix `extra_files` in the fetch API", after piece 2. Pieces 2 to 5 all edit `data_fetch.py`, and `schema.ts` needs a rebuild in each PR that changes the request model, so they'd be stacked. Some commits would need small edits to stand alone.

## As implemented

A wrong checksum on a file, an archive, an archive target or `extra_files` is noticed. In a collection it fails the collection and names the file, unless `allow_failed_collections` is set. A failed archive gives its reason in every kind of target.

| Pros | Cons |
| --- | --- |
| <ul><li>Fixes the issue, and the nearby ways a bad file got through</li><li>Reviewed and tested as it is</li></ul> | <ul><li>Checksums of file landings are still ignored</li><li>`extra_files` checksums can only be used in some requests</li></ul> |

This could go out as it is. The reason to expand is mostly item 1.

## Expansion 1: checksums of a file landing (recommended)

Pass `hashes` on when a file landing is turned into a fetch request.

| Pros | Cons |
| --- | --- |
| <ul><li>The issue's own symptom: a checksum is given, doesn't match, and nothing is said</li><li>About 8 lines, in a function this branch already edits</li><li>The API schema already promises it, so nothing changes there</li><li>`dev` has the same bug</li></ul> | <ul><li>Landings with a wrong checksum work today and would start to fail, which is the point</li><li>A landing can't set `allow_failed_collections`, so one bad file fails its collection</li></ul> |

<details><summary>Details</summary>

**What happens now.** `BaseDataRequest` in `lib/galaxy/tool_util_models/parameters.py` has a `hashes` field. `file_landing_payload_to_fetch_targets` in `lib/galaxy/webapps/galaxy/services/tools.py` copies every other field and leaves that one out, both for single files and for files in a collection. Ran, with a wrong MD5 on each: no hashes in the fetch request, and both files import without an error. Workflow requests do use the field (`model/dereference.py`).

**Code:** add `hashes` to both `UrlDataElement(...)` calls. The two hash models are different classes, so convert them, for example with `[h.model_dump() for h in request_item.hashes]`.

Ran with this change: the single file is in error, and the collection fails and names the file.

**Tests:** in `lib/galaxy_test/api/test_landing.py`, a file landing with a file and a collection that both have `hashes`. Check that the claimed landing's `request_json` still has them. No job is needed.

</details>

## Expansion 2: uploaded `extra_files` of an uploaded file (recommended)

Look for uploads inside an item that is itself an upload.

| Pros | Cons |
| --- | --- |
| <ul><li>Always fails today, and the message is empty after "Error expanding elements/items for upload destination."</li><li>Two lines fewer</li><li>Makes `extra_files` checksums work for the most obvious request</li></ul> | <ul><li>Not about checksums</li></ul> |

<details><summary>Details</summary>

**What happens now.** `replace_file_srcs` in `lib/galaxy/tools/actions/upload.py` replaces `src: files` and looks at nested values only in the `else`. Ran: an uploaded file with an uploaded `extra_files` zip fails in an `hdas` and in an `hdca` target. With pasted content instead, it works.

**Code:** drop the `else`, so nested values are always searched. The files must then be sent in the order of the request, the item before its `extra_files`. Ran with this change: both targets get the dataset with its extra files.

**Tests:** in `lib/galaxy_test/api/test_tools_upload.py`, upload a file and `testdir.tar` as its `extra_files`, modelled on `test_upload_composite_as_tar_fetch`, and check with `_check_testdir_composite`.

</details>

## Expansion 3: `extra_files` from a URL or a path (recommended)

Give `ExtraFiles` the location fields that archive targets already have.

| Pros | Cons |
| --- | --- |
| <ul><li>The staging client (`tool_util/client/staging.py`, used by Planemo) sends a directory's tar as `extra_files` with `src: url`, unless it uploads the file itself</li><li>`src: url` is listed in the schema and refused</li><li>`src: ftp_import` and `server_dir` raise a `KeyError` on the server</li><li>Worked until the request model was added in 2022, from reading</li></ul> | <ul><li>A new feature in practice: four optional fields and a `schema.ts` rebuild on a release branch</li><li>Needs a guard, or it can empty a folder on the server (see details)</li></ul> |

<details><summary>Details</summary>

**What happens now.** Ran: `src: url` is refused with "src specified as 'url' but 'url' not specified". `src: path` is accepted and then fails in the job with `'path'`.

**Code, in order:**

1. `lib/galaxy/schema/fetch_data.py`: move `path`, `ftp_path`, `server_dir` and `url` from `ItemsFromModel` to a base class that extends `HasChecksums`, and use it for `ItemsFromModel` and `ExtraFiles`. `ExtraFiles` keeps its own `src`, because a unit test uses `pasted` there.
2. `lib/galaxy/tools/data_fetch.py`, `walk_extra_files`: move a file only if it's in the job's working directory, and copy it otherwise. **This is needed.** With `items_from: directory`, the files come straight from the given folder. Ran without the guard: the source folder was empty afterwards. With it, the files stayed. No request can get there today.
3. Rebuild `client/src/api/schema/schema.ts`.

The checks on URLs and paths need no change. `validate_and_normalize_targets` visits everything that has a `src`, `extra_files` too. Ran for the admin check on paths: it's called.

Ran with 1 and 2: an archive by path works, one with a wrong MD5 from a `file://` URL gives the checksum message, and the 27 unit tests in `test_data_fetch.py` and `test_fetch_schema.py` pass. A good archive over HTTP wasn't run.

**Tests:**

- API, in `test_tools_upload.py`: `extra_files` from a URL, using the `mock_http_server` fixture as in `test_fetch_url_archive_to_folder`. One right and one wrong checksum.
- Unit, in `test/unit/app/tools/test_data_fetch.py`: `extra_files` from a directory leaves the directory as it was. An API test would need admin path imports.

</details>

## Expansion 4: no empty dataset for an unpacked archive (recommended, last)

Don't create a dataset in advance for an item that will become several.

| Pros | Cons |
| --- | --- |
| <ul><li>An empty dataset that looks fine is the symptom the issue complains about</li><li>Two lines</li><li>An archive as the target already works this way</li></ul> | <ul><li>The response's `outputs` no longer has an entry for the archive, so its position in the list can't be matched to the request</li><li>A failed archive's dataset then appears only when the job ends</li><li>A test of this branch has to change</li></ul> |

<details><summary>Details</summary>

**What happens now.** `_precreate_fetched_hdas` in `lib/galaxy/tools/actions/upload.py` creates a dataset for each top-level item. Ran, with a good archive beside a good file: the archive's dataset id ends up on the group of unpacked files. `persist_hdas` only reads the id of a single file, so nothing fills that dataset. An item with nested `elements` in an `hdas` target does the same. That the job then marks the dataset `ok` is from reading `jobs/__init__.py`, so let the API test show it first.

**Code:** in that loop, skip items with `elements` or `elements_from`. Ran: only the good file gets a dataset in advance, and the unpacked files are unchanged.

**Tests**, in `test_tools_upload.py`:

- A good archive beside a good file: the history holds exactly the unpacked files and the good file.
- `test_fetch_failed_archive_is_error_beside_good_dataset` reads the archive's dataset from `outputs`. Look it up in the history, as the empty archive test does.

</details>

## An unnamed URL ending in `/`

Such a file gets an empty name. **Not recommended here; belongs with the next one.**

| Pros | Cons |
| --- | --- |
| <ul><li>One line: use the fallback of `_has_src_to_name`</li></ul> | <ul><li>Happens to good files too, and is rare</li><li>A fixed fallback name doesn't solve two such files in one list, where one replaces the other</li></ul> |

Codex expected this to stop the collection with an assertion. Ran on the collection builder: it doesn't. The element is called `None`, and a second one replaces the first.

## Elements with the same name replace each other

**Not recommended; worth its own finding**, together with the one above.

| Pros | Cons |
| --- | --- |
| <ul><li>A file can disappear without a message</li></ul> | <ul><li>The builder serves ordinary tools too</li><li>Needs a decision: refuse, rename or keep both?</li></ul> |

## Checksums that are still ignored

On a `src: composite` element itself, and lower-case `md5` on targets and `extra_files`. **Not recommended.**

| Pros | Cons |
| --- | --- |
| <ul><li>Would leave no checksum ignored</li></ul> | <ul><li>A composite element has no file of its own, so there's nothing to check. Refusing the field would break requests that work today</li><li>`md5` is an unknown key like any other. Elements refuse those, targets drop them, and changing that is a wider decision</li></ul> |

The PR text shouldn't say that every checksum is checked.

## Keep the rest of a collection when one archive fails

**Not recommended**, as before.

| Pros | Cons |
| --- | --- |
| <ul><li>`allow_failed_collections` would cover everything</li></ul> | <ul><li>Needs a design for a subcollection that failed</li><li>The collection fails with the reason, and the field's description now says so</li></ul> |

## Elements of a failed job's `galaxy.json` collection are `ok`

**Not recommended here**, as before; a good small branch of its own.

| Pros | Cons |
| --- | --- |
| <ul><li>About three lines</li></ul> | <ul><li>Changes ordinary tools, not fetching, and needs a new test tool</li></ul> |

## Contract

Go back to the [original scope](alts/original_scope.md), or leave out piece 5.

| Pros | Cons |
| --- | --- |
| <ul><li>Shorter, with no API schema change</li></ul> | <ul><li>A wrong checksum on an archive in a history import would again give no reason</li><li>The archive code is simpler now than before the branch, and would be lost</li><li>The work is done and reviewed</li></ul> |

Not recommended. If the PR feels too large, split it as above.
