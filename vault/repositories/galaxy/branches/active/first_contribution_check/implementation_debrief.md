# Implementation debrief

Two commits on `dev`, so the text can ship without the check:

1. `637a7f511be`: template section and `CONTRIBUTING.md` guidance.
2. `59111037a37`: `.github/workflows/pull_request_template.yaml` and the `CONTRIBUTING.md` sentence about it.

## Choices

- Every PR needs the ticked license line. Bots, `galaxybot` (a regular user account) and drafts are skipped.
- Authors with no merged PR (`FIRST_TIMER`, `FIRST_TIME_CONTRIBUTOR`, `NONE`) also need text in the new section and one ticked testing option. It can't tell whether a person wrote the text.
- First contributions get one comment per PR. Existing contributors only get the red check, whose error gives the line to add.
- `pull_request_target`, like the other PR-metadata workflows. No checkout; the body is only read as data.
- `dev` has no required status checks, so red doesn't block merging.

## Evidence

First PRs opened in 2026 by authors who aren't org members now: 62, of which 40 merged, 11 closed, 11 open. 45 kept the license section, 17 dropped it. Beyond the new section, 27 would also have been asked for a testing option or the license box, 14 of them on PRs that merged.

Of the last 1000 PRs (since 2026-10-19), 962 were opened by people and 170 of those had no ticked license line: mvdbeek 108, dannon 17, richard-burhans 10, paperbenni 6 of 6, jaskirat17 5 of 5. The line covers "all my past contributions", so a later ticked PR covers earlier misses, as it does for mvdbeek and dannon. No PR by paperbenni or jaskirat17 in that window has it ticked.

## Testing

- Ran the script extracted from the YAML against a mocked API: 13 crafted descriptions (CRLF, empty body, untouched template, deleted section, existing comment, members and contributors) and those 962 real ones: 175 fail, 8 of them first contributions.
- `zizmor` and `actionlint` clean.
- Not run on GitHub: the job only runs under `galaxyproject`, and `pull_request_target` needs the workflow upstream first.
- Committed with `SKIP=prettier`: the hook reformats all of `CONTRIBUTING.md` and the template, which don't conform on `dev`.
