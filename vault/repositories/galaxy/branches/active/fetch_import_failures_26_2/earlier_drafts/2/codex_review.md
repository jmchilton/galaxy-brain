Run via gpt-6.2-sol at high effort.

# Codex review

Codex made six findings about `87aa4f67978`. Three are fixed, two are left as they are with reasons, and one is wrong.

**How it ran.** Codex's command sandbox doesn't start on this machine, so it got the diff, the complete changed files and the code around them as input, with the sandbox left on `read-only` and its GitHub connector off. It couldn't browse the repository or run tests. It was told what the first round had already decided.

| # | Finding | Verdict | What happened |
|---|---|---|---|
| 1 | The data landing page ignores a link whose cell is still open, as the sample sheet did. | Confirmed | **Fixed** the same way. The browser test now leaves the cell open. |
| 2 | Going back in the rule wizard while it imports discards the rules, and nothing reports a failure afterwards. | Confirmed by reading | **Fixed:** the wizard can't go back while importing, like the sample sheet wizard. A unit test covers it. |
| 3 | HTTP 408 while checking an import counts as a failed import, and the landing page then offers to import again. | Confirmed | **Fixed,** also for the status codes that proxies add, such as 522. Only the other 4xx codes end the check now. |
| 4 | A dataset that was deleted while uploading counts as imported, so the form says that the rest is in the history. | Right, but rare | **Left.** The user deleted it, and the failed items are still listed. |
| 5 | A failed sample sheet stays in the dropdown of the workflow input until its options refresh. | Refuted by reading | **Nothing to do.** Galaxy only offers collections that are completely filled, so neither a running nor a failed import is among the options. |
| 6 | The sample sheet form doesn't name the failed collection, unlike the other forms. | True | **Left,** as in the first round. It imports one collection, which the user just named, and the same alert shows errors of the other way to create a sheet. |

**Tests:** the unit tests of the three forms pass (44), three of them for the temporary errors.
