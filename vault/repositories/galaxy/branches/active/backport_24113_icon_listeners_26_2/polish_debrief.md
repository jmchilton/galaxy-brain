Run via Claude Fable 5.2.

# Polish debrief: backport_24113_icon_listeners_26_2

**Top-line:** ready for final review at `597ff8d53f7`. Polishing changed no code; it added the description, checklist, titles and tags. Fork CI on that head had no failures at hand-off, with the browser jobs still pending.

```
created /home/ubuntu/projects/repositories/galaxy-brain/vault/repositories/galaxy/branches/active/backport_24113_icon_listeners_26_2/differential-review/snapshots/20261227T052618Z-polishing-597ff8d53f73.json
  polishing @ 597ff8d53f73 vs origin/release_26.2 (merge-base 6724495c3252)
  since 20261227T035432Z-hardening-597ff8d53f73:
    commits: 9 same, 0 rebased, 0 changed, 0 new, 0 dropped
    hunks:   28 carried, 0 changed, 0 new, 0 dropped
```

## Checks

- **CI at `597ff8d53f7`:** 2 runs passed, none failed, 6 pending (Integration Selenium, Playwright tests, Tool form harness tests, Toolshed tests, first startup, macOS startup). `test_build_paired_list_swapped` has not run at this head: the last commit changed its selector after the last local pass, so fork CI is its first run.
- **Checklist:** `GENERAL.md` only, all six items pass. The baseline tests commit is sixth on the branch, directly ahead of the fix it belongs to; it applies to `release_26.2` on its own.
- **Static checks:** black, ruff and isort are clean on the one Python file. `make format` and the client type check were not rerun; no code changed since hardening.

## Strengthening round

The review confirmed the nine controls, the compat cause, the merge-forward conflict list (by simulating the merge into `dev`) and that `dev` and 26.1 have the same `onSwap`. It asked for nine changes; seven are applied, all to the description or notes:

- "The last four commits are not on `dev`" was wrong: commit 5's test is new too. It now says commits 5-9.
- The first draft cited the export and swap unit tests as failing on 26.2. They click buttons that don't exist there, so that proves nothing. The description now names the two tests that click an icon and get no handler call.
- "These do nothing when clicked" became "the click handlers never run", and the description says which controls were checked by hand with the backport and which were not.
- Three highlighted sentences were added: why the Swap fix goes to 26.2 first, that the button markup is #24113's own, and that 26.1 is not affected by the listener bug.
- The comparison screenshots are cropped to the grid. The post-Swap screenshot, whose names are cut off, was replaced by the row text read from the page.
- The drag-order risk is marked as read, not run.
- `alts/original_scope.md` said two commits were added on top; it is four.

Not done, both because the host was too loaded for trustworthy browser runs (load average 9-10; the previous polish's local runs timed out):

- Clicking export copy, Remove Filter and the two Hide Attribute buttons in a browser with the backport.
- Rerunning `test_build_paired_list_swapped` at the head. Fork CI covers it.

## Open questions for John

- Squash commit 9 into commit 8? As pushed, the history adds a swap-button attribute and then removes it. It needs a force-push, and a rebase with no content change keeps the approval.
- Should the Swap fix also go to `release_26.1`? Carried over from hardening; read, not run.
- The opener is "Follow-up to 🔀 #24113", the nearest form in the controlled list. Say if a backport should open differently.
