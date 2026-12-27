Run via Claude Fable 5.2.

# Polish debrief: selenium_workflow_preview_import_26.2

**Top-line:** ready for final review at `d7af0650dd1`. Polishing changed no code; it added the description, checklist, titles and tags. Fork CI on that head had no failures at hand-off, but nearly all of it was still queued, so the Selenium backend has still not run.

```
created /home/ubuntu/projects/repositories/galaxy-brain/vault/repositories/galaxy/branches/active/selenium_workflow_preview_import_26.2/differential-review/snapshots/20261227T045508Z-polishing-d7af0650dd15.json
  polishing @ d7af0650dd15 vs origin/release_26.2 (merge-base 6724495c3252)
  since 20261227T043438Z-hardening-d7af0650dd15:
    commits: 2 same, 0 rebased, 0 changed, 0 new, 0 dropped
    hunks:   7 carried, 0 changed, 0 new, 0 dropped
```

## Checks

- **CI at `d7af0650dd1`:** no failed job. Two runs were skipped (CWL conformance, Pulsar packages) and 23 were queued or pending about 20 minutes after the push, including Integration Selenium and Playwright tests.
- **Checklist:** `GENERAL.md` only, all six items pass. The workflow-related checklist was left out: the branch adds tests around importing workflows and touches none of the editor, scheduler, invocations, collection mapping or gxformat2.
- **Static checks:** `make format` leaves the tree unchanged. mypy by path on the four Python files reports 876 errors, the same as at hardening (868 on the base; the difference is untyped new test functions under settings `mypy.ini` relaxes for these packages).

## Strengthening round

The review confirmed the description's counts and coverage claims and asked for eight changes. Seven were to the description and are applied:

- "Every test passes on `release_26.2`" now says what was run: local Playwright runs.
- The sentence on #24618's vitest cases was wrong for `trs_id` links, which only check that the run flag reaches the import component. The corrected sentence makes the case for the `trs_id` test stronger.
- The Dockstore skip is stated exactly: it checks the home page, so an erroring TRS API fails the test.
- Highlighted sentences now answer "why not `dev`?" and "why is there a file under `client/`?".
- The anonymous screenshot's caption claimed Run was asserted as disabled; it says Import only.

The eighth was an experiment, and it did not produce a result: revert #24618's client fix locally and see whether the two TRS tests fail. With the fix in place, the id test passed once and then timed out, and the URL test never got past page load. The host's load average was near 10 and Vite page loads were timing out, so nothing from those runs can be trusted. **The description therefore does not claim these tests would have caught the bug.** The servers started for this were stopped and the worktree is clean.

## Open questions for John

- Should the two TRS tests be shown to fail with #24618's fix reverted before the PR opens? It would let the description say so. It needs a quieter host or a CI run on a throwaway branch.
- Should `test_preview_import_requires_login` also assert that Run is disabled for anonymous visitors? The Run selector matches on its link, which a disabled button may not carry, so this may need the test hook parked on the `run_button_hook` alt.
- `release_26.2` already has an unused `workflow_show.import_link` selector with the same `data-description` as the new `workflows.preview_import_button`. The new one is scoped to the preview modal. Keep both, or reuse the old one?
- `pr_tags.md` recommends `kind/enhancement`; swap it for `kind/bug` if "missing tests count as a bug" should carry to the label.
