# Code quality review

Run via Claude Opus 5.6 at low effort.

The structure is sound, and nothing in it blocks the branch. I tidied the rule itself, so that the Python and TypeScript versions now go through the same steps with the same names. Every header is read as before.

## Changed

- **One lookup instead of two (Python):** the loop "take the first candidate that is a known name" was written out twice. It is now a small function, as it already was in TypeScript.
- **Same steps in both versions:** each makes a list of whole titles and a list of terms, and looks them up in that order. They can be compared line by line.
- **The limit on words is explained:** the rule only looks at as many words as the longest term has. An earlier review suggested dropping this limit, but then a very long header would be slow. A comment now says so.
- **The list of names is read once** when the module loads, not three times, and a helper with one line of content is gone.

## Left

- **The TypeScript copy of the rule stays.** The workflow editor checks a column name on each key press. Without the copy, that needs a new API endpoint and a request for each change, with waiting and errors to handle. The copy is about 50 lines, its names come from the shared file, and the shared specification tests both.
- **The copy stays in `fetchWorkbooks.ts`,** although only the workflow editor uses it. It was there before, and the file is short.
- **The two new keys in `rule_targets.yml`:** "must be the whole header" and "can be part of it" are really different, and one key would need a flag for each name. `example_column_names` looks similar, but it is the text of the help sheet.
- **`allowed_types`:** the caller could filter the result instead, but it would have to filter two lists that belong together.
- **`COMMON_COLUMN_TARGET_TYPES`:** the help sheet and the filter now use the same list, which is the point of the fix.

## Results

| Check | Result |
| --- | --- |
| Old and new reading of about 100 headers | same as before my changes, no documented spelling changed |
| 60,000 random headers in Python | same as before my changes |
| Python and TypeScript agree on them | yes |
| Python unit tests and examples in the code | 156 pass |
| Client unit tests for workbooks | pass |
| black, ruff, eslint, prettier | pass |
| Time for headers of 200,000 to 2.4 million characters | grows in step with the length, in both; at most 1.1 s |
| `vue-tsc` | run later, with the next change |

I ran no browser tests, as no behavior changed.

<details><summary>The full review</summary>

**Scope:** `git diff origin/release_26.2...HEAD`, three commits up to `80fd5e35f3b`.

**Verdict:** approve after finding 1, which is fixed. No file comes near 1000 lines, no special cases were added to unrelated code, and two hand-kept lists of 35 to 40 entries are replaced by one shared list.

### 1. The two copies of the rule were built differently (fixed)

`rule_target_columns.py`, `fetchWorkbooks.ts`

A copied rule is only acceptable if a reader can check one version against the other. Python had two loops with early returns and gave `words` a second meaning halfway through. TypeScript had a helper and one expression. Python now has `_first_target_type`, and both build `titles`, `endings`, `beginnings` and `terms`.

### 2. The reason for `MAX_TERM_WORDS` was not written down (fixed)

Trying every beginning and ending looks simpler and gives the same answers, so someone would sooner or later remove the limit. Joining each of them makes the cost grow with the square of the header's length. The comment now gives the reason. In TypeScript, the calculation is split into two readable lines.

### 3. Small indirections in Python (fixed)

`_normalized_titles` wrapped one expression. `target_models()` reads and validates the YAML file on each call, about 10 ms, and was called three times.

### 4. Can the TypeScript copy go away? (left)

- **Ask the server:** needs an endpoint, a schema, a delayed request and handling of late answers, for a hint in a form.
- **One regular expression in the shared file:** splitting `fastqURL` and `文件URL` into words has to happen first, so code would remain on both sides, and the names would be harder to read.
- **Check only when the workflow is saved:** changes what users see.

None is cheaper than 50 lines with a shared test.

### 5. Could the rule be simpler? (left)

- **Title and term in one lookup:** no. `Forward tag` must be ignored while `FASTQ URL (forward)` is a link, and `Genome size` must be ignored while `URL 1` is not.
- **Without joining the words:** no. Joining is what makes `DB Key` and `DBKey`, or `Data type` and `datatype`, the same name without listing both.
- **With and without the last number:** both are needed, for `SHA-256` and `URI 2`.

### 6. `allowed_types` (left)

An optional argument on a shared function deserves suspicion. Here it is one condition beside the existing one for unknown headers, `None` means no limit, and the only other caller is unaffected. Filtering afterwards would give the same numbering, but the headers and the log of read columns would have to be filtered separately and kept in step.

### 7. `COMMON_COLUMN_TARGET_TYPES` beside `COMMON_COLUMN_TARGETS` (left)

The second is derived from the first, so they can't differ. The targets themselves don't know their own type, so the list of types can't be derived the other way around.

### 8. Existing things nearby (left)

- `target_model_by_type` reads the YAML file again on each call, which also happens 11 times at import for the common targets. Worth a cache one day, but not in a bug fix.
- `column_titles_to_headers` has both `column_type_` and `column_type`. Not from this branch.
- `HeaderColumn` and `ParsedColumn` both have the same `name` property. Not from this branch.

### 9. Tests

The specification is the right place for the cases, as both languages run it. The browser tests each cover a different page and reuse existing helpers.

</details>
