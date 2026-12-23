Follow-up to 🔀 #25233 - a tool patch file with a check this Galaxy can't read no longer loses its fix.

A patch file can carry **ops**, which change the tool, and **checks**, which only report whether the loaded tool still has the problem. Suppose a collection starts using a new check type, here a made-up `forbidden`:

```yaml
kind: security
ops:
  - ...            # quotes $label in the command
checks:
  - forbidden:     # a check type this Galaxy doesn't know
      path: command
      reason: The label must be quoted.
```

| A server that doesn't know `forbidden` | Before | After |
| --- | --- | --- |
| The fix | ❌ not applied, the whole file is rejected | ✅ applied |
| The tool's patch state | ❌ none | ✅ `applied`, with `checks: unreadable` |
| The log | `… is invalid, skipped: … checks.0.forbidden Extra inputs are not permitted` | `… has checks Galaxy can't read, not run: "The label must be quoted."` |

Without this, the first new check type or key added to the format would stop every older server from getting that file's fix. ***Nothing is broken today: the public collection has no checks yet, and no Galaxy release includes tool patches. This settles the rule before either changes.*** Marius raised this in [his review of #25233](https://github.com/galaxyproject/galaxy/pull/25233#pullrequestreview-6376063312). ***This changes the position I took [in reply](https://github.com/galaxyproject/galaxy/pull/25233#issuecomment-7817208617), that such a file should fail hard so a tool is never left partially patched.*** ***Setting a check aside can't cause that, because checks never change the tool. Every op is still read strictly, so an unknown op rejects the whole file, and each kind of change (security, compat) still applies all or nothing.***

***`unreadable` means patched but not fully verified, which is why it isn't `passed`.***

***A known check with a missing or invalid value still rejects the file***, with the same errors as before: no reason, a pattern that doesn't compile, a bad path. The exception is a misspelt type or key, which Galaxy can't tell from a new one.

<details><summary>What counts as unreadable, and how it's reported</summary>

A check is set aside in two cases, and the file's other checks still run:

- its type isn't `absent` or `present`, and holds a mapping
- its type is one of those, and it is valid apart from a key Galaxy doesn't know (with a value that isn't null)

In the patch states of `GET /api/tools/{tool_id}` (admins only):

- `checks` is `failed` if a check that ran failed, else `unreadable` if one couldn't be read, else `passed`.
- `unreadable_checks` lists each by its `reason`, or as `check <n>` when it has none.

Each process also logs one warning for each file whose checks it runs. When the file isn't the one supplying the tool's patch, or fails to load for another reason, that warning may be the only sign: as before, such a file normally gets a patch state only when one of its checks fails.

The decision is in `_unreadable_check_label` and `PatchFile._set_aside_unreadable_checks_first` in `lib/galaxy/tool_util/patches/model.py`.

</details>

## Also in this PR

**Removal mismatches say what went wrong.** A removal whose path still selects something afterwards is refused. The message now says so, which points a patch writer at a path that is too broad or positional (`validator[1]` selects the next `validator` once the first is gone):

```diff
- op 0 is not idempotent
+ op 0 is not idempotent: its path still selects 1 element(s) once applied
```

**A shorter admin page.** `doc/source/admin/tool_patches.md` goes from 1,646 to 1,238 words. ***It's for admins running a collection, not for people writing patches.*** The rules for writing patches are in the [patch file format](https://galaxyproject.github.io/tool-patches/#/docs/format) reference.

## Risks

The one-way part is small: an API value and field, `checks: unreadable` and `unreadable_checks`, and a promise to collections that an unknown check won't cost them the fix.

<details><summary>Risk Details</summary>

- A misspelt check type or key now reads as "from a later Galaxy", so it gives a warning where it used to reject the file. A collection's own lint should refuse it.
- Only a check shaped like today's (one type holding a mapping) can be set aside. A later format that writes checks another way would still be rejected by servers with this change.
- Files whose checks Galaxy reads apply exactly as before. Their patch states gain an empty `unreadable_checks`. Tool patching stays off until an admin lists a collection.

</details>

<details><summary>Risk Review Advice</summary>

Look hardest at `_unreadable_check_label`: it must never set aside a known check with a missing or invalid value. The `STRICT_CHECKS` cases in `test_tool_patches.py` list the entries that must still reject the file.

Then consider whether `unreadable` is the right word to commit to in the API, and whether a warning is loud enough when a security file's check didn't run.

</details>

## Context

Builds on 🔀 #25233. Developed with [John's Galaxy Brain Branch Factory](https://galaxy-brain.jmchilton.net/factory/galaxy-branches/).

## Human Review

(PUBLISHING_AGENT: Please include the contents of BRANCH_DIRECTORY/human_review.md before publishing this. If that file doesn't exist please double check that this PR should be published - if user confirms yes publish without this section.)

## Agentic Checks

### ✅ Second Frontier Model Review

<details><summary>Eight findings: three fixed, none in what gets set aside or applied.</summary>

Fixed: two inaccurate statements on the admin page, and warn-once logic this branch had duplicated. Kept as designed: a file that isn't supplying the tool's patch, or doesn't load, reports an unreadable check only in the log unless another of its checks fails. The rest were harmless or didn't hold.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/tool_patches_25.1_followups/codex_review/). Run via gpt-6.3-astra.

</details>

### ✅ [John's Agentic Checklist](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/gx_pr_checklists/GENERAL.md)

<details><summary>All 6 general items pass.</summary>

- [x] What does the user see when it fails? An unreadable check logs one warning per file per process while the ops still apply; a malformed file logs an "is invalid, skipped" error; a removal mismatch logs a warning saying how many elements the path still selects.
<details><summary>Detail</summary>

- Unreadable check: the API shows `checks: unreadable` (or `failed` if another check fails) and `unreadable_checks`. A shadowed file whose only problem is an unreadable check gets no API state when the supplying file reported one, and a file that fails to load with only unreadable checks gets none either; both still log the warning.
- Malformed file: the Pydantic errors are those of the file as written, so beside a real problem they also list the unreadable entry. Checks that validate on their own still run.
- Removal mismatch: `patch mismatch from <collection>:<file>: op N is not idempotent: its path still selects K element(s) once applied`, with a `revision_mismatch` advisory. The wording is aimed at patch writers; the admin page says what an admin should do about a `mismatch`.
</details>

- [x] Is the diff free of unrelated or stale generated changes? Yes!
- [x] Are unit tests not just testing the literal implementation? Yes, they assert load results, errors, patch states, patched XML and logged warnings.
- [x] Are baseline tests in their own leading commits (if applicable)? Yes, `0b388c62f5b` and `e496bb8dc9e` are test-only and precede `deac59f88c6` and `61a431fa1c6`.
- [x] Are the comments free of excess archeology? Yes.
- [x] If comments contain some description of previous implementation, bugs, etc.. - what purpose do they serve? N/A

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/tool_patches_25.1_followups/pr_checklist/). Run via claude-sonnet at medium effort.

</details>

## How to test the changes?

- [x] I've included appropriate [automated tests](https://docs.galaxyproject.org/en/latest/dev/writing_tests.html).

<details><summary>Tests</summary>

Two baseline commits pin the old behavior first: a file with an unknown check type or key is rejected with no ops applied, and a positional removal path is a mismatch. `test/unit/tool_util/test_tool_patches.py` then covers:

- unknown types and keys alone, beside passing checks and beside failing ones; the tool must equal one patched by the same file without the entry
- malformed known checks beside unknown keys, which still reject the file
- files that fail to load, files another collection overrides, and the warning logged once
- the removal message for broad and positional paths

`test/integration/test_tool_patches.py` starts Galaxy with a file like the one above. The fix applies, and the tool API reports the unreadable check. The base code rejects that same file.

</details>

## License
- [x] I agree to license these and all my past contributions to the core galaxy codebase under the [MIT license](https://opensource.org/licenses/MIT).
