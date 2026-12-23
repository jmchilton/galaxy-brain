Run via gpt-6.3-astra (Codex reported reasoning effort: none).

**Acted on:** three of eight findings. Two statements on the admin page were wrong and are corrected in `3fba9a2ab59`. The warn-once logic this branch had duplicated is one helper in `e45e19402aa`, with the same warnings at the same times.

**Not acted on:**

- **Unreadable checks missing from the API in two cases** (Codex's two P1s; reproduced). When an earlier collection supplies the tool's patch, a later collection's unreadable check gives no patch state unless one of that file's readable checks fails. The same holds for a patch file that fails to load. Both still log the warning. This was chosen during implementation and the tests expect it: such files also show nothing when their checks pass, before and after this branch. Reporting them would add new entries to the API, so it is a question for John.
- **No warning for a broken version file under a mismatching override.** True, and also chosen: treating that file as the source of checks would drop the override's own states for a file with no check to run. The load error still names the file.
- **Same-named collections can suppress each other's warning.** Only when name, version, path and labels all match, so the suppressed line would be identical to the logged one.
- **"The problem is still there" is wrong for a check that can't be evaluated.** Refuted for real files: validation refuses the selectors known to raise there. The test Codex cites has to bypass validation to reach that path, and it logs its own warning.

Codex's sandbox could not run commands on this host. It read the pushed branch through GitHub at the same merge base (`95e04ba7418`) and ran no tests. The review covered `3c42d86f52c`; the two commits above came after it.

<details><summary>Codex findings and verdicts</summary>

| Severity | Where (at `3c42d86f52c`) | Finding | Verdict |
| --- | --- | --- | --- |
| P1 | `database.py:660` | Shadowed files lose unreadable check results when the supplier reports a state | NEEDS-DECISION: reproduced; deliberate |
| P1 | `database.py:633` | A file that fails to load can't report unreadable checks unless a readable check fails | NEEDS-DECISION: reproduced; deliberate |
| P2 | `database.py:481` | Fallback selection drops the warning for a broken version file with only unreadable checks | Confirmed by reading; deliberate, not changed |
| P2 | `checks.py:120` | Distinct patch files can suppress each other's warnings | Confirmed by reading; harmless, not changed |
| P2 | `tool_patches.md:47` | "Every setting allows" an `identical` patch, but `tool_patch_dependency_changes: false` can block one (`_demotion`) | CONFIRMED, fixed. The sentence predates this branch |
| P2 | `tool_patches.md:73` | `advisory` says "Nothing was applied", but another kind in the same file may have applied (`test_python2to3_applies_under_the_strictest_cap`) | CONFIRMED, fixed. The trim had removed the text that explained it |
| P2 | `tool_patches.md:53` | A failed check doesn't always show the problem is present | REFUTED, see above |
| P3 | `checks.py:117` | The new warning duplicates the existing warn-once set and lock | CONFIRMED, fixed |

</details>
