# Initial implementation debrief

Backport of [#24113](https://github.com/galaxyproject/galaxy/pull/24113) to `release_26.2`, base `6724495c325`, head `f7d2a113764`.

```
created .../differential-review/snapshots/20261226T215500Z-implementation-f7d2a1137642.json
  implementation @ f7d2a1137642 vs origin/release_26.2 (merge-base 6724495c3252)
  first snapshot: 5 commits, 13 files, 20 hunks
```

## What was done

- No backport PR existed on 2026-12-26: a search of galaxyproject/galaxy found only #24113 and #24900.
- Commits 1-4 are `git cherry-pick -x` of `1ad7732ee8d`, `7c288c7f90c`, `121add23394` and `ee420ede36f`, in order, with no conflicts. Author is mvdbeek on all four.
- Commit 5 adds `client/src/components/Collections/BuildFileSetWizard.test.ts`: one test that clicks the workbook upload icon in the wizard title and expects the hidden file input's `click()` to be called.

## The new test

| Code under test | Result |
|---|---|
| `release_26.2` wizard and compat config | fails: `expected "click" to be called 1 times, but got 0 times` |
| Commit 1 only (compat config fix) | passes |
| Commit 4 only (handlers on the anchor) | passes |
| Branch | passes |

The click on the svg bubbles to the anchor, so either half of the fix satisfies it.

## Coverage of the icons

A scan of `release_26.2` for FontAwesome tags carrying a listener found the same 9 icons in 8 files John listed. The scan read multi-line tags and looked for kebab-case tags, aliased imports, `FontAwesomeLayers`, render-function calls, and the four components whose root element is a FontAwesome tag (`WorkflowStepIcon`, `CarbonEmissionsIcon`, `GridBoolean`, `ObjectStoreBadgeIcon`); none of those is used with a listener. On the branch no FontAwesome tag carries a listener.

## Merge forward

A dry-run merge of the branch into `dev` at `7a37cb6d63d` conflicts in `client/src/compat-config.js`, `FilterObjectStoreLink.vue` and `ExportLink.test.ts`, beyond the conflicts `release_26.2` already has with `dev`. `dev` has no `BuildFileSetWizard.test.ts`, so the new test merges forward without a conflict.
