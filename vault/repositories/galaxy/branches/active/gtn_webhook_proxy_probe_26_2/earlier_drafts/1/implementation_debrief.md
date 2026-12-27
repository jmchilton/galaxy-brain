# Implementation debrief

**STATUS: BLOCKED on a scope decision.** Hardening stopped at the scope evaluation, which recommends a modest expansion. Nothing on the branch changed: head is still `3e8ca7e2c30`, one commit on `release_26.2`, pushed to `jmchilton`. Polish was not started.

```
created /home/ubuntu/projects/repositories/galaxy-brain/vault/repositories/galaxy/branches/active/gtn_webhook_proxy_probe_26_2/differential-review/snapshots/20261227T052318Z-hardening-3e8ca7e2c30f.json
  hardening @ 3e8ca7e2c30f vs origin/release_26.2 (merge-base 6724495c3252)
  first snapshot: 1 commit, 1 file, 1 hunk
```

## The decision

Should the branch grow before polish? [scope_evaluation.md](scope_evaluation.md) recommends adding three things to the same PR:

1. **A test CI can fail.** A class under `test/integration_selenium`, where Galaxy is served at the root URL. One test for the unproxied case, which fails on the old webhook, and one that stubs `/training-material/**` with `page.route()` for the proxied case. The proxied test passes on the old webhook too, so it goes in a "Baseline tests" commit ahead of the fix.
2. **A `.catch` on the probe**, so a rejected request also falls back to the public GTN. Codex reported the same gap independently.
3. **Two sentences in `doc/source/admin/special_topics/gtn.md`**, which still describes the old check.

If the answer is yes, two one-line Codex findings go in with it: compare the content type case-insensitively, and give `showOverlay()` a null guard. See [codex_review.md](codex_review.md).

The alternative is to ship the one commit as it is. The fix is correct for every server checked, but nothing in CI can tell it from the broken webhook.

## What the hardening run found

- **This is a 26.2 regression.** The client catch-all for unknown paths arrived with #22136, which is on `release_26.2` and `dev` only. On 26.1 and earlier `/training-material/` was a real 404, so `release_26.2` is the right target and no backport is needed. This belongs in the PR description.
- **The new probe is no heavier than the old one.** `api/topics.json` is 85.7 KB; the page the old probe fetched is 103 KB. It runs once, when tutorial mode is first opened on a page.
- **Public servers agree with the fix.** usegalaxy.org, usegalaxy.eu, test.galaxyproject.org and the GTN itself serve `api/topics.json` as `application/json`. usegalaxy.org.au and usegalaxy.fr answer 502 for everything under `/training-material/`, so the old and new probes both fall back there.
- **The absolute `/training-material/` paths are right** under a URL prefix: the documented nginx location is at the host root.

## Steps run and skipped

| Step | Outcome |
| --- | --- |
| Test challenges, E2E polish | Skipped: the branch adds no tests. |
| Performance challenge | Checked inline (payload sizes above); no subagent or debrief. |
| Codex review | Done, three findings, none acted on yet. |
| Thermo-nuclear review | Skipped: four changed lines. |
| Baseline refactor | Nothing to split: one commit, no refactoring. No report written. |
| Scope evaluation | Done; recommends expanding. Hardening stopped here. |
| Check branch (`make format`, mypy) | Not run. The only changed file is a plain JS webhook script, which neither covers. |
| Screenshots, browser check at the root URL | Not run. The worktree still has no `.venv` or `node_modules`, and another session's browser test was running. |

## If the expansion is approved

The original commit stays as the fix. Still valid afterwards: the scope evaluation and the server checks above. To redo: the Codex review, on the new diff; test challenges and E2E polish, because tests will exist; the browser run of the new integration_selenium tests and of `test_activate_tutorial_mode` with Galaxy at the root URL; screenshots.

Two things the scope evaluation did not verify and the implementer should: that the `gtn` webhook loads under the integration_selenium driver, and that a locally built GTN site includes `api/topics.json` before the doc promises it.

## Fork CI

Unchanged: three reds on `3e8ca7e2c30`, all diagnosed as unrelated (see the record).
