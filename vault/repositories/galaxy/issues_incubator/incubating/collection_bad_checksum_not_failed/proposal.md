# Wrong checksum on a file fetched into a collection doesn't fail the collection

When a file fetched into a collection doesn't match its checksum, Galaxy drops the file's content but still creates the collection as if the import had worked.

A list of two URLs, one of them bad, sent to `POST /api/tools/fetch`:

| What is wrong | Collection | The bad file |
| --- | --- | --- |
| The download fails | ❌ failed, with the reason | not created, and neither is the good one |
| The checksum doesn't match, 25.1 to 26.2 | ✅ ok, no message | ✅ **ok, 0 bytes, no message** |
| The checksum doesn't match, `dev` | ✅ ok, no message | ❌ error, with the reason |
| The checksum doesn't match, not in a collection | – | ❌ error, with the reason |

✅ and ❌ are the states Galaxy shows, not whether they are right.

On 25.1 to 26.2 nothing tells the user. The fetch job is `ok`, the collection is green, and tools run on the empty file: `cat1` mapped over this collection finished with two `ok` jobs, one with an empty output. The empty dataset even records the checksum it failed. A user who supplies checksums to catch a bad download gets an empty file in the analysis instead.

**To reproduce**, post this to `/api/tools/fetch` with a `history_id`. The `base64://` URLs hold the file contents, and both files are given the MD5 of `good`:

```json
{
  "targets": [{
    "destination": {"type": "hdca"},
    "collection_type": "list",
    "name": "two files",
    "elements": [
      {"src": "url", "url": "base64://Zm9yd2FyZAo=", "name": "good", "ext": "txt", "MD5": "3bd78f157f1711e1c03f13368dc5ee47"},
      {"src": "url", "url": "base64://cmV2ZXJzZQo=", "name": "bad", "ext": "txt", "MD5": "3bd78f157f1711e1c03f13368dc5ee47"}
    ]
  }]
}
```

It also happens in the browser, when a workbook with an `MD5` column is imported as a collection through **Rule-based Data Import**.

<details><summary>Why it happens</summary>

In `lib/galaxy/tools/data_fetch.py`, `_resolve_item_with_primary` catches a checksum mismatch and returns the element with an `error_message`. A failed download raises instead, and `_resolve_item_capture_error` adds it to `failed_elements`. Files that fail one by one only fail the collection through `failed_elements`, so a mismatch isn't counted.

Before #25490, `_populate_elements` in `lib/galaxy/model/store/discover.py` also ignored the element's `error_message` and created the dataset as `ok`.

</details>

<details><summary>What was checked, and on which version</summary>

- An API test ran the cases in the table, and a `list:paired` collection, on `release_25.1` (`a8120bf2f91`), `release_26.2` (`520a322803f`) and `dev` (`83f14d24a3d`). `list:paired` behaves like `list`.
- 25.1 and 26.2 gave the same results. 26.0 and 26.1 weren't run; the code described above is the same there.
- With `allow_failed_collections: true`, the bad file is also `ok` and empty on 25.1 and 26.2, and in error on `dev`.
- The browser import was done on 26.2.rc1.

</details>

## Context

A follow-up to 🔀 #25490, which is only on `dev` (27.0) and puts the bad file in error, but leaves the collection `ok`. Related to 🔀 #25489, also only on `dev`: a wrong checksum on an archive that is unpacked into a collection fails the whole collection there.

## Proposed Approach

Treat a checksum mismatch like a failed download: fail the collection and give the reason, unless the request sets `allow_failed_collections`. In that case, keep the collection and put only the bad file in error. As with a failed download, one bad file then means none of the files are imported.

<details><summary>Details</summary>

- In `_resolve_item_capture_error` (`data_fetch.py`), also add an element that comes back with an `error_message` to `failed_elements`. Tried on `release_25.1`, this gives a failed collection with "Failed to fetch collection element(s): - Failed to validate upload with [MD5] - expected [...] got [...]", and the unit tests in `test_data_fetch.py` still pass.
- For the release branches, also take the `_populate_elements` change from #25490. Without it, `allow_failed_collections: true` still gives an empty `ok` file.
- Add API tests for a wrong checksum in a `list` and a `list:paired`, and one with `allow_failed_collections: true`. `dev` already has the last one, from #25490.

</details>

## Alternative Approaches

Only taking #25490 to the release branches would put the bad file in error, but the collection would still count as successfully imported, unlike after a failed download.

<details><summary>Alternatives In Detail</summary>

### Alternative: Only backport the `_populate_elements` change from #25490

<details><summary>Description</summary>

#### Details

The bad file is in error, the other files are kept, and the collection is `ok`. This is what `dev` does now.

#### Why the proposed approach is preferred

It treats two ways of not getting the right file differently, and `allow_failed_collections` then makes no difference for a wrong checksum. It does save the user from fetching the good files again. API users can already choose that with `allow_failed_collections`, but the browser has no setting for it. If that matters, it should be offered there for failed downloads too.

</details>

</details>
