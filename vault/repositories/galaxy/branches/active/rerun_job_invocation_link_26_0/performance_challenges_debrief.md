# Performance challenges debrief

Run via Opus 5.6 at medium effort.

**One change was needed, in the client, and it's in the branch now.** In a history where items share a number, the branch rebuilt the whole list of items each time one of those items was fetched again, even if nothing changed. The new database queries are fast and need no change.

This covers the commits after `0d345ac7042`, up to `bc7821ce14c`, and the new `element_identifiers_and_hda_ids`. The commits before them are in [the first debrief](earlier_drafts/1/performance_challenges_debrief.md).

## Changed: an unchanged group isn't set again

`mergeItem` in `history.utilities.js` set `sub_items` and the item itself again for every item that shares its number, such as a converted dataset. Everything that reads the list then ran again. This isn't rare: the history panel fetches its page of 100 items again after each change to the history, so one such item on the page is enough.

Time to rebuild the list after the same page of 100 items comes again, with one item in ten having a hidden converted version:

| Items in the history | Before the branch | Without the patch | With the patch |
| --- | --- | --- | --- |
| 1,000 | no rebuild | 2 ms | no rebuild |
| 5,000 | no rebuild | 10 ms | no rebuild |
| 20,000 | no rebuild | 72 ms | no rebuild |

- This is without drawing the panel again, which comes on top.
- With one item in a hundred it's the same: a single one causes the rebuild.
- **Items with their own number** cost the same as before the branch: about 3 ms for 1,000 changed items, with no rebuild.
- **The merge itself** of 500 pairs takes 11 ms on the branch, 5 ms with the patch and 2 ms before the branch.

The patch returns early if the item was already in the group and the same item stays on top. It adds a test, "keeps the list if the same items come again", which fails without the patch. The other tests of the store and of `watchHistory` pass too.

## Measured, no change needed

PostgreSQL 16 in a container, with made-up data and everything in memory: 2 million datasets and collection elements, 1 million jobs and workflow steps.

**Comparing the old and the new collection** (`_has_same_elements`), for two collections of 10,000 elements each:

| Collection type | With `dataset_instances` (earlier version) | With `element_identifiers_and_hda_ids` |
| --- | --- | --- |
| `list` | 579 ms | 224 ms |
| `list:paired` | 510 ms | 162 ms |
| `list:list` | 497 ms | 146 ms |
| `list:list:list` | 575 ms | 267 ms |

- The new version is faster, because it doesn't load whole datasets. It also compares the identifiers and their order. With 1,000 elements it takes 13 ms, with 100 it takes 5 ms.
- It's two queries whatever the size, and every table is read through an existing index.
- It only runs when a rerun is submitted that replaces a job which made the whole collection, once for each such collection.
- `replace_failed_elements` takes 205 to 261 ms for 10,000 elements, and saving the changed elements about 3.3 seconds. That code is older than the branch.

**Opening the form for a rerun:** `Job.remappable` runs one more query, and only if the job failed, nothing waits for its outputs and it has no output collections. It uses the index on `job_id` and takes 0.05 ms in the database. The rest is as before, with one query for each output: 4 queries for a job with 1 output, 23 for one with 20. The owner check compares ids of objects that are already loaded, so it needs no query (from reading the code).

## Not measured

- Drawing the history panel in a browser. The client numbers are from the real store in Node with a production build of Vue.
- A cold database cache, real data, and SQLite with large collections.
- A whole rerun through the API with 10,000 elements.
