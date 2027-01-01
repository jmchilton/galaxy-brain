Run via gpt-6.2-sol at high effort.

# Codex review

Codex made five findings and all of them hold up in the code. One is fixed, one is fixed in part, and three are left open with reasons.

**How it ran.** Codex's command sandbox doesn't start on this machine, so its first attempt read no files and its empty result counts for nothing. For the second run the sandbox stayed on `read-only`, its GitHub connector was off, and it got the diff of `520a322803f...233da936a7a`, the complete changed files and excerpts of the code around them as input. It couldn't browse the repository or run tests. It would have liked to see `services/tools.py`, `history_contents.py`, `fetchModels.ts` and the rest of `FormData.vue`.

| # | Finding | Verdict | What happened |
|---|---|---|---|
| 1 | An archive of separate datasets that can't be downloaded still counts as a success. | Confirmed | **Not fixed here.** Galaxy creates nothing that says so. It needs a server change and is tracked separately. |
| 2 | After a partial failure the data landing page offers no way to try the rest again, though its message said to leave out what was imported. | Confirmed | **Message fixed:** the advice is now only in the rule builder, where rows can be filtered. **For John:** whether the page should allow another import. Its table has no way to remove a row, so that would import the good data twice. |
| 3 | Two imports with folders or archives at the same time can show each other's failures. | Confirmed | **Accepted.** Galaxy doesn't link such datasets to their job. The alternative is to miss failures. |
| 4 | In the sample sheet, correcting a link means going back a step, and that discards what was typed into the sheet. | Confirmed | **Passed on to the scope evaluation.** The values survive a second try with the same links, for instance after an outage, but the link column can't be edited. |
| 5 | If the job can't be read for good (403, 404), the form waits and asks forever. | Confirmed | **Fixed** for the job and for the check of the imported items: the form says that the import can't be checked and to look in the history. Server and network errors are still tried again without end. |

For 5, Codex suggested the job store's own poll. That gives up after three retries, about one second apart, so a short outage would end in an error although the import goes on. The form therefore keeps its own.

**Tests:** a new unit test for a job that may not be read. The 32 tests of the three forms pass.
