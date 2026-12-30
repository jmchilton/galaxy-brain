# Implementation debrief

STATUS: READY. One commit, `72d6fe79828`, on `release_26.0`: dependency lines in `packages/test_base/setup.cfg` and `packages/test_selenium/setup.cfg`.

## Scope decision

Hardening first stopped on a recommendation to declare four more direct imports. John called the undeclared imports a bug, so the branch was re-scoped to declare every direct import of both packages ([implementation_rescope_debrief.md](implementation_rescope_debrief.md)). The second scope evaluation recommends keeping that scope.

## Hardening

- **Clean installs**: rechecked on the final head; results are in the record's Evidence section. No tests were added, since a test would only restate `setup.cfg`.
- **Review of the re-scope** ([subagents/rescope_review.md](subagents/rescope_review.md)): fixed the commit message, the merge-forward notes and the line placement.
- **Codex** ([codex_review.md](codex_review.md)): added `>=26.0` to `galaxy-tool-util-models`; left `galaxy-schema` unbounded. Its sandbox doesn't work on this host, so it reviewed from GitHub.
- **Refactor baseline** ([baseline_refactor.md](baseline_refactor.md)): nothing to split.
- **Scope** ([scope_evaluation.md](scope_evaluation.md)): keep as implemented.
- **Branch check**: the diff has no Python, so there was nothing to format or type-check.
- Test challenge, E2E polish, performance, thermo-nuclear review and screenshots don't apply.

The first round's debriefs are in `earlier_drafts/1/`.

## Open for John

- Whether `galaxy-schema` should carry a lower bound. No package bounds it today.
- Whether the `seletools` and `galaxy-schema` lines in `packages/test_selenium` are wanted. John's instruction named `galaxy_test.base`.

## Snapshot

```
created .../differential-review/snapshots/20261228T173536Z-hardening-72d6fe79828d.json
  hardening @ 72d6fe79828d vs origin/release_26.0 (merge-base b375db4677e5)
  first snapshot: 1 commit, 2 files, 2 hunks
```
