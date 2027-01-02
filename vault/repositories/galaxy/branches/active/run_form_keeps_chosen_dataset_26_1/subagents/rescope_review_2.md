**What was done:** findings 1, 2 and 4 are fixed, with tests. The function was renamed as proposed.

Not acted on: **3**, an element of a collection that is dropped on a workflow input. The form accepts it, and the server refuses it. That was so before this branch.

Still to add when the branch is polished: a test that a library dataset in a **tool step** isn't reported as missing.

<details><summary>Full review</summary>

Run via claude-opus-5-6.

# Review: landing requests that name items directly

Reviewed the uncommitted addition on top of `e05bf45f6a7`. Paths are relative to `client/src/components/`. **Seen** means reproduced with temporary Vitest cases on the real run form, since removed. **Traced** means read in the code only. All 86 tests in `Workflow/Run/` pass. No Galaxy server was used.

**Verdict:** the common formats work. Finding 1 should be fixed first: a few formats now give an empty field without a message, and a run that the server refuses.

## Medium

### 1. Sources that the field can't show leave it empty, without a reason, and the run fails (seen; the server's answer is traced)

`Workflow/Run/chosenItems.ts`, `!HISTORY_SOURCES.includes(value.src)`

| Request | Before the addition | Now |
| --- | --- | --- |
| `{src: "ld", id}` | showed the newest dataset, submitted the right one | empty, submits `{values: [{src: "ld", ...}]}` |
| `{values: [{src: "ld", id}]}` | empty, with a message, blocked | the same as above |
| `{src: "ldda", id}` for a collection input | not run | the same, with `ldda` |
| `{values: [{src: "ldda", id}]}` for a collection input | empty, with a message, blocked | the same, with `ldda` |
| `{id}` without `src` (the server takes it as a collection) | empty, submitted as it was | empty, submits `{values: [{id}]}` |

- **Cause:** every source other than `hda` and `hdca` now counts as usable. `FormData` only shows `dce` and `ldda`, and a library dataset only in a dataset input. The rest is a lost value that nothing reports, so the form is valid.
- **Result:** the form submits the value as it is, without `batch`. The server only unwraps `values` if `batch` is there, so it refuses the request. An optional input even says "Nothing selected".
- `ld` is deprecated, but the API takes it for workflow inputs and has a test for it (`test_run_with_library_input`).
- **Fix:** name the sources that stay usable (`["dce", "ldda"]`) instead of excluding two. Everything else is then `missing` again, with a message. Mark a library dataset in a collection input as `unavailable` ("doesn't fit this input"). To support `ld` too, add it to `getSourceType` and `otherSources` in `FormData`, and to the list.
- **Test:** one case with a source that can't be shown, which has a message and doesn't run.

## Low

### 2. A list with `null`, or an empty list, still breaks the page (seen)

`Workflow/Run/startValues.ts`, `getRequestedValue`

- **Case:** `[{src: "hda", id}, null]`, `[null]` or `[]`. The form doesn't render, and there is no run button. `[{src, id}, null]` did this before the addition too.
- The server stores lists unchecked. The rerun branch a few lines below filters `null` out for this reason.
- **Fix:** use one helper for both branches, which drops `null`, wraps what is left, and returns nothing if the list is empty. A plain `null` must stay `null`, as it empties an optional input. A list with URL data breaks the page as well, but no API takes that for a workflow input.

### 3. A collection element looks usable, but the server refuses it as a workflow input (shown: seen; refused: traced)

- **Case:** `{src: "dce", id}`, or an inner collection dropped on the input. It's shown as chosen, and the run ends in "Unknown workflow input source" (`lib/galaxy/workflow/run_request.py`).
- Dropped elements had this before the addition, but the new comment says that they stay usable, and the test "keeps an inner collection that was dropped on the input" can't notice, as its server is a mock. In tool steps the element is fine.
- **Fix:** not in this addition. Record it as a Galaxy problem of its own, and limit the comment to "it can't be looked up in the history".

### 4. Library datasets have no name (seen)

- **Case:** two library datasets are shown as "Chosen item (as dataset)" twice. Someone who opens a landing page chose nothing, and can't tell what will run.
- **Fix:** at least "Library dataset". The name could be fetched later.

## Library datasets: is "usable everywhere, not looked up" right?

Yes, for dataset inputs.

- **Run form:** the server checks access when the workflow starts and copies the dataset into the target history. One that doesn't exist or isn't accessible gives a clear error then. A deleted one isn't noticed by the form.
- **Tool steps:** right. The server lists the chosen library dataset with its name and `keep`. Before, the form called it missing and blocked the run. (traced)
- **Reruns:** not affected. The invocation has the copy in the history.

## Tests

- They are at the right level. With the old `startValues.ts` all three new cases fail, and with the old `chosenItems.ts` the library case fails (seen). The browser test fails without the change too (traced), and `values` is still covered by Vitest.
- **Missing:** finding 1. Also the change in `findUnlistedValues` for library datasets in tool steps: no test fails without it. One case in `chosenItems.test.ts` is enough: an `ldda` in the options with `keep` is neither pinned nor missing.
- **Optional:** a request with URL data stays as it is. This is the reason for the `id` check, and nothing tests it.

## Structure and names

- `getRequestedValue` wraps items in two places, with two rules. The helper of finding 2 removes that, and the comment "different from most workflow landings".
- `toForeignOption`: in Galaxy, "foreign" mostly means "from another history". `toUncheckedOption` says what it is.

## Checked, no problem found (seen)

- `{src, id}` and lists for datasets and collections, mixed `hda` and `ldda`, duplicates, `null`, and `values` with `batch` and `product`. Several items become a batch, as with `values`.
- Extra `batch` or `product` next to `src` and `id`: ignored. The server stores such a request unchecked.
- URL data (`src: "url"`, `class: "File"`, `class: "Collection"`, deferred): unchanged, shown by `FormDataUri`, and submitted as it came.
- A dataset for a collection input, the reverse, or an item of another history: message, blocked.
- **Performance:** nothing stands out.

</details>
