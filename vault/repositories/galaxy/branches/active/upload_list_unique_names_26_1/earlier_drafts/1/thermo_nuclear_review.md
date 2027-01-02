# Thermo-nuclear review

Run via Opus 5.6 at medium effort.

Reviewed at `5d5651b9925`.

## Acted on

- **The preview gets the items that are uploaded.** Each upload method builds its upload items once and gives them to the collection settings and to `buildPreparedUpload`. `filesAreCopied` and the boolean of `getListNames` are gone: each item says whether it is a library dataset. In fixups for the two commits it belongs to.
- **One path in `buildPreparedUploadWithOptions`.** The early return for lists ignored `options.apiItems`. Now only the names depend on the collection type. In a fixup for the fix.
- **One place that names pairs, and one that numbers names.** `buildPairedElements` and `buildCollectionElements` had a copy each of the code that names pairs. Both use `getPairNames` now, which shares `numberRepeatedNames` with lists. Own commit, with the first tests of `buildCollectionElements`. One result differs: for pairs named `a`, `a` and `a_1`, the last one keeps its name and the second becomes `a_2`. Before, they became `a`, `a_1` and `a_1_1`.

## Not acted on

- **`keep_name` stays.** The names must be decided before 26.2 reverses the list, and the payload cleans names up for all other uploads. So the item has to say that its name is final.
- **Cleaning up the names of library datasets too** would simplify `getListNames`, but change the names in lists that work today.
- **`upload.ts` has more than 1,000 lines.** It had before, and is shorter now than on the base. Splitting it would make merging to 26.2 harder.
- **A component for the preview:** it is a few lines and shares its style with the preview of pairs.

## Checks

156 client tests and the type check pass. ESLint and prettier are clean. The browser tests weren't run again.

Merging to `release_26.2` only conflicts in the browser test, as before. Merging to `dev` also conflicts in `CollectionCreationConfig.test.ts`, as before, and now in the imports of `CollectionCreationConfig.vue`.

<details><summary>Review</summary>

**Structure**

1. **Preview and payload agree only by convention.** The settings get the rows of the table, the upload gets items built from them later. A boolean prop has to repeat what the item type already says, and the empty texts were a bug of the same kind. Build the items once and pass them to both.
2. **`getListNames(files, areCopied)` decides for the whole list** with `items.some(...)`, so one library dataset would turn off the cleanup for all. The form doesn't mix them, but the rule belongs to the item.
3. **Three loops number names, with two rules.** The two loops for pairs are copies, along with the code around them. Lists keep names that come up once, pairs don't. Use one function for the names of pairs and one for the numbers.
4. **The early return for lists** makes a second version of the function that drops one of its options.

**Smaller**

5. `keep_name` is a flag that changes how a field is read. Acceptable if it is set in one place.
6. `isNumbered` is needed: a name that was only cleaned up also differs from the one in the form.

**No problem found:** the numbering itself, the shared style of the two previews, the place where names are decided.

</details>
