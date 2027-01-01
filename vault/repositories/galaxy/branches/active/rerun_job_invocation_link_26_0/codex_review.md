# Codex review

Run via gpt-6.2-sol at high effort, on `bc7821ce14c`. Its sandbox didn't start, so it worked from the diff and excerpts of the files around it. An earlier round, before the scope was expanded, is in [earlier_drafts/1](earlier_drafts/1/codex_review.md).

Codex had three findings. All three describe real behavior, and two are fixed.

**Acted on**

- **Order of collection elements:** a rerun whose input has the same elements in another order kept the old order. The collection is now only repaired in place if the elements and their order are the same. Covered by one more case in an API test, which fails without the fix.
- **A mapped-over job whose rerun has an additional output:** that output was hidden and in no collection, as before the branch. Fixed later, after the [scope evaluation](scope_evaluation.md) asked for it too.

**Not acted on**

- **Two reruns in a row, where the first one leaves out an output:** the run keeps the failed dataset for that output, and the second rerun can't replace it, because its predecessor didn't have it. The user has to switch an output off and on again to get there. The jobs waiting for it stay paused, as they did after the first rerun.

<details><summary>Findings as reported</summary>

| Severity | Finding | Verdict |
| --- | --- | --- |
| P1 | A rerun that omits an output prevents a later rerun from restoring it | true, very rare |
| P2 | Rerunning with reordered collection elements preserves the old order | true, fixed |
| P2 | A mapped rerun hides new outputs that belong to no old collection | true, fixed |

</details>
