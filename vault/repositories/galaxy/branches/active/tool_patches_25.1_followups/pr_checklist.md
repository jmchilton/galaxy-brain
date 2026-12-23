Run via claude-sonnet at medium effort.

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
