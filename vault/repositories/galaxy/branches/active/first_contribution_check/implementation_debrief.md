# Implementation debrief

Two commits on `dev`, so the text can ship without the check:

1. `1537632b830`: template section and `CONTRIBUTING.md` guidance.
2. `a128f4eba89`: `.github/workflows/first_contribution.yaml`.

## Choices

- Only checks authors with no merged PR (`FIRST_TIMER`, `FIRST_TIME_CONTRIBUTOR`, `NONE`), skipping bots and drafts. In the last 1000 PRs, 160 of 850 member PRs (release merges counted separately) had no license section, so checking everyone would mostly hit maintainers.
- Requires text in the new section, one ticked testing option and the ticked license box. It can't tell whether a person wrote the text.
- One comment per PR, then a red check until the description is edited.
- `pull_request_target`, like the other PR-metadata workflows. No checkout; the body is only read as data.
- `dev` has no required status checks, so red doesn't block merging.

## Evidence

First PRs opened in 2026 by authors who aren't org members now: 62, of which 40 merged, 11 closed, 11 open. 45 kept the license section, 17 dropped it. Beyond the new section, 27 would also have been asked for a testing option or the license box, 14 of them on PRs that merged.

## Testing

- Ran the script extracted from the YAML against a mocked API: 9 crafted descriptions (CRLF, empty body, untouched template, deleted section, existing comment) and the 62 real ones.
- `zizmor` and `actionlint` clean.
- Not run on GitHub: the job only runs under `galaxyproject`, and `pull_request_target` needs the workflow upstream first.
- Committed with `SKIP=prettier`: the hook reformats all of `CONTRIBUTING.md` and the template, which don't conform on `dev`.
