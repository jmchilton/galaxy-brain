Ask first-time contributors how they use Galaxy, and check that pull requests include the license agreement.

We're getting more first pull requests that look agent-generated, with no sign of who needs the change. Of the 62 outside contributors who opened their first pull request in 2026, 17 dropped the template entirely, including the license agreement. It isn't only newcomers: 170 of the 962 pull requests people opened since 2026-10-19 don't have the license line ticked.

This adds one question to the template:

> **First contribution to Galaxy?** Please tell us a bit about yourself: how you use or plan to use Galaxy (as a platform or a library), and what led you to this change. Using an LLM to translate or check grammar and tone is fine, but please write this in your own words.

A new check fails if the license line is missing or unticked on any pull request. First contributions also need that answer and a testing option, and get one comment:

> Welcome to Galaxy, and thanks for the pull request! For a first contribution we ask for a few things from the pull request template that are missing from the description: …

Editing the description runs the check again.

***This isn't a ban on LLMs. If you already have a merged pull request, all you need is the license line, and a template section to delete.*** 40 of those 62 first pull requests were merged, so the wording aims to be welcoming.

<details><summary>How the check works</summary>

- A first contribution means the author has no merged pull request here. Bots, `galaxybot` and drafts are skipped.
- Existing contributors get no comment, only the failed check, whose error gives the line to add.
- It uses `pull_request_target`, like the labeling and title workflows, so it can comment on pull requests from forks. It checks out no code and only reads the description as data.
- It can't tell who wrote the answer. It gives reviewers something to ask about.
- `dev` has no required checks, so a failure doesn't block merging. No Procedure Document changes.

</details>

## Risks

Risks are minimal - this change doesn't lock Galaxy into particular difficult to change choices (a two-way door).

## Context

Developed with [John's Galaxy Brain Branch Factory](https://galaxy-brain.jmchilton.net/factory/galaxy-branches/).

## Human Review

(PUBLISHING_AGENT: Please include the contents of BRANCH_DIRECTORY/human_review.md before publishing this. If that file doesn't exist please double check that this PR should be published - if user confirms yes publish without this section.)

## How to test the changes?

- [x] Instructions for manual testing are as follows:
  1. The check runs from `dev`, so it can't run before merging. The script was run outside GitHub, with a mocked API, on made-up descriptions and those 962 real ones.

## License

- [x] I agree to license these and all my past contributions to the core galaxy codebase under the [MIT license](https://opensource.org/licenses/MIT).
