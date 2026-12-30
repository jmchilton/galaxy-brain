# Polish debrief

Polished 2026-12-28. The branch is `9e38c06f418`, one commit on `release_26.0` `69b4e6e6df5`. The diff is unchanged from hardening: polishing rebased it and wrote the description.

## What happened

- **Rebase.** #25541 merged into `release_26.0` while this branch waited, so I rebased onto it, without conflicts, and pushed to `jmchilton`. The base's new commits add no third-party import to either package.
- **CI.** Nothing had failed on `72d6fe79828` when checked; both package runs were still pending. On `9e38c06f418`, four checks had passed and the rest were queued or running at hand-off, including `Test Galaxy packages`, the only job that installs these `setup.cfg` files. That job has passed only on the original scope, `66994016600`.
- **Evidence.** Reran the clean installs on the rebased head with nothing patched in: [clean_install_evidence.md](clean_install_evidence.md). Also confirmed the published `galaxy-test-base==26.0.2` fails the same way from PyPI.
- **Checklist** ([pr_checklist.md](pr_checklist.md)): all six items pass. The subagent repeated the installs independently.
- **Description** ([pr_description.md](pr_description.md)), **titles** ([pr_titles.md](pr_titles.md)) and **labels** ([pr_tags.md](pr_tags.md)).
- **Strengthening round.** No branch changes asked for. Description edits applied: who is affected, why `galaxy-test-selenium` gets its own `gxformat2` limit, why a limit and not a backport, that `galaxy-app[test]` picks up the limit, corrected module counts, and one overstated sentence about `galaxy-tool-util-models` bounds.
- **Branch check.** The diff has no Python, so there was nothing to format or type-check.

## Left over

- `Test Galaxy packages` hasn't finished on the full scope. Its result is the one piece of evidence the description doesn't have.
- `galaxy-schema` has no lower bound. Listed under Risks; still John's call.
- The published 26.0.2 install resolved `galaxy-util`, `galaxy-tool-util` and `galaxy-tool-util-models` 26.1.2, because sibling requirements have no upper bound either. Outside this branch; it belongs with the lower-bound follow-up.

## Snapshot

```
created .../differential-review/snapshots/20261228T174639Z-polishing-9e38c06f4181.json
  polishing @ 9e38c06f4181 vs origin/release_26.0 (merge-base 69b4e6e6df5e)
  since 20261228T173536Z-hardening-72d6fe79828d:
    commits: 0 same, 1 rebased, 0 changed, 0 new, 0 dropped
    hunks:   2 carried, 0 changed, 0 new, 0 dropped
```
