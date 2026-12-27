Follow-up to 🔀 #22136 - tutorial mode shows the GTN again, not a second Galaxy saying "Page not found", on servers that don't proxy it.

Clicking the tutorial mode icon in the masthead of a Galaxy with no GTN proxy, which includes a default install:

| | |
|---|---|
| `release_26.2` | ![The tutorial mode frame holds a second copy of Galaxy showing "Page not found: Galaxy has no page at /training-material/"](screenshots/tutorial_mode_release_26_2.png) |
| This PR | ![The tutorial mode frame holds the GTN home page, with "Click to run unavailable." under it](screenshots/tutorial_mode_real_gtn.png) |

The webhook embeds the server's own copy of the GTN when one is proxied at `/training-material/`, and the public site otherwise. It decided by requesting `/training-material/` and accepting any 200. Since #22136 Galaxy answers unknown paths with its client page and a 200, so the check always passes. ***#22136's catch-all stays as it is; what changes is the webhook's assumption that a 200 means the GTN is there.*** It now requests `/training-material/api/swagger.json` and requires JSON back.

***The shipped change is one function and a null guard in the webhook's `script.js`; the rest is tests.***

***Servers that proxy the GTN keep click-to-run: usegalaxy.org, usegalaxy.eu and test.galaxyproject.org all serve that file as `application/json` today.***

***This is a 26.2 regression: #22136 is not on `release_26.1`, where the same path is a 404, so nothing needs backporting.***

***CI could not see this, because the Selenium and Playwright suites serve Galaxy under `/galaxypf`, where `/training-material/` is a real 404. The new tests are in `test/integration_selenium`, which serves Galaxy at the root URL.*** They stub both GTN sites in the browser, so none of them waits on the network:

| Test | `release_26.2` webhook | Fix commit | This PR |
|---|---|---|---|
| `test_proxied_gtn_runs_tools` | ✅ | ✅ | ✅ |
| `test_unproxied_gtn_opens_public_site` | ❌ | ✅ | ✅ |
| `test_failed_proxy_check_opens_public_site` | ❌ | ❌ | ✅ |

The third row is the last commit. If the check's request fails outright, `release_26.2` and the fix alone leave tutorial mode with no frame until the page is reloaded; that now counts as "not proxied" and opens the public GTN.

<details><summary>Why <code>api/swagger.json</code></summary>

It is a static file in the GTN repository, which the GTN's site configuration doesn't exclude from a build. `api/topics.json` was the first choice, but it is written by the GTN's API generator, which only runs in production builds, so an admin proxying a locally built GTN would have lost click-to-run. That comes from reading the GTN's source; no development build was made to confirm it. It is also 20 KB, where the page the old check fetched from a proxied GTN is 103 KB. The check runs once per page load, the first time tutorial mode is opened.

</details>

<details><summary>Commits</summary>

1. Baseline tests: `test_proxied_gtn_runs_tools` opens tutorial mode on a proxied GTN and runs a tool from it. This is the first browser coverage of click-to-run, and it passes on the `release_26.2` webhook. The commit also adds a `tutorial_mode` component to `navigation.yml` and moves the older Selenium test onto it.
2. The fix, with `test_unproxied_gtn_opens_public_site`, which fails on the `release_26.2` webhook at its own assertion (the frame's address is Galaxy's `/training-material/`, not the public GTN).
3. The fallback, with `test_failed_proxy_check_opens_public_site`, which aborts the check's request. A second click on the icon while the check is still running no longer throws; with the check's request held open in a browser, the fix commit logs `Cannot read properties of null (reading 'style')` on that click and this one logs nothing.

</details>

## Risks

Risks are minimal - this change doesn't lock Galaxy into particular difficult to change choices (a two-way door). A proxy that serves GTN pages but doesn't serve `api/swagger.json` as JSON would now get the public GTN without click-to-run, with the "Click to run unavailable." link to the admin docs under the frame.

<details><summary>Risk Review Advice</summary>

The one decision worth a second opinion is the file the check asks for. The documented nginx location forwards everything under `/training-material/`, so it passes; an admin who proxies a narrower set of paths would need to include `api/swagger.json`.

The three new tests run only under Playwright, since they use `page.route()`. The integration_selenium CI job runs under Playwright, so they are not skipped there.

</details>

## Context

Builds on 🔀 #22136. Alternative kept on 🌿[`gtn_webhook_proxy_probe_26_2_alt_original_scope`](https://github.com/jmchilton/galaxy/tree/gtn_webhook_proxy_probe_26_2_alt_original_scope) - one commit that only changes the check, to `api/topics.json`, with no tests or fallback. Developed with [John's Galaxy Brain Branch Factory](https://galaxy-brain.jmchilton.net/factory/galaxy-branches/).

## Human Review

(PUBLISHING_AGENT: Please include the contents of BRANCH_DIRECTORY/human_review.md before publishing this. If that file doesn't exist please double check that this PR should be published - if user confirms yes publish without this section.)

## Agentic Checks

### ✅ [Scope Evaluation](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/GX_PROCESS_SCOPE_EVALUATION.md)

<details><summary>Keep the scope: the fix, tests for both outcomes of the check and the fallback.</summary>

- The evaluation also covered an admin doc paragraph naming the file; it was dropped afterwards as detail admins don't need.
- Not taken:
  - `data-` attributes on the webhook's markup for the tests. The current selectors are unambiguous, and the frame's address is the stronger assertion.
  - A retry in `tutorial_mode_activate`. No race was found, and a retry would hide the symptom the failed-check test looks for.
  - A test for the second-click guard. It removes a console error only, and the framework has no page-error assertion under Playwright.
  - Parsing the media type instead of looking for "json". No known server sends a misleading header, and a stricter parse is a new way to lose click-to-run.
  - Dropping the fallback commit.
- Rejected in the first evaluation and still rejected: URL-prefix handling in the script, having Galaxy 404 unknown paths, and a `HEAD` request.
- Follow-up: browser tests for the rest of tutorial mode (workflow and upload buttons, resuming, closing), which the stub and component added here make cheap.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/gtn_webhook_proxy_probe_26_2/scope_evaluation/). Run via claude-fable-5-2 at high effort.

</details>

### ✅ [Cursor's Thermo Nuclear Review](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/prompts/thermo-nuclear-code-quality-review.md)

<details><summary>No structural problem; three optional suggestions, all applied.</summary>

- The check is now its own function, `gtnIsProxied()`, above the 150-line `addIframe()`.
- The frame id is a constant next to the two existing frame constants.
- The proxied test asserts that the public GTN was never contacted.
- Considered and left alone: folding `showOverlay()` and `removeOverlay()` together, which would edit base code to save three lines.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/gtn_webhook_proxy_probe_26_2/thermo_nuclear_review/). Run via claude-fable-5-2 at high effort.

</details>

### ✅ [John's Galaxy Test Challenges](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/GX_PROCESS_CHALLENGE_TESTS.md)

<details><summary>The three browser tests held up; a shared helper and one screenshot were added.</summary>

- Each later test fails without its commit: the unproxied test at its hostname assertion, the failed-check test at the wait for the overlay, which is the visible symptom.
- No unit test for the check: the webhook is a standalone script with nothing to import, and the behaviour depends on what Galaxy's server answers for an unknown path.
- No test for a second click during the check (see Scope Evaluation).

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/gtn_webhook_proxy_probe_26_2/test_challenges_debrief/). Run via claude-fable-5-2 at high effort.

</details>

### ✅ Second Frontier Model Review

<details><summary>Five of six findings over two rounds fixed, one declined.</summary>

- Fixed: a failed request left tutorial mode dead until reload; the content type was compared case-sensitively; a second click during the check threw; the proxied stub answered any `.json` path, which would have hidden a mistyped URL in the webhook; the older test duplicated the frame handling.
- Declined: the check accepts any content type containing "json" (see Scope Evaluation).
- The review read the diff and surrounding code; it ran no tests.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/gtn_webhook_proxy_probe_26_2/codex_review/). Run via gpt-6.3-astra at none effort.

</details>

### ✅ [Refactoring of base branch](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/GX_PROCESS_REFACTOR_BASELINE.md)

<details><summary>No refactoring of the base branch was performed; the leading baseline commit already holds the behavior-preserving work.</summary>

The first commit doesn't touch the webhook and can be split into its own PR as it is. The later commits contain no refactoring that would stand on its own ahead of the fix.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/gtn_webhook_proxy_probe_26_2/baseline_refactor/). Run via claude-fable-5-2 at high effort.

</details>

### ✅ [John's Agentic Checklist](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/gx_pr_checklists/GENERAL.md)

<details><summary>All 6 items pass.</summary>

- [x] What does the user see when it fails? A probe that is rejected, not OK or not JSON opens the public GTN with a "Click to run unavailable." link to the admin docs; a probe that never settles shows nothing, as before.
- [x] Is the diff free of unrelated or stale generated changes? Yes!
- [x] Are unit tests not just testing the literal implementation? N/A - no unit tests; the three browser tests assert what the user gets (frame address, the "unavailable" link, the tool form), not how the probe works.
- [x] Are baseline tests in their own leading commits (if applicable)? Yes - `c67184a3031` leads, leaves the webhook alone and holds the proxied test plus the helper refactor; its stub already answers `api/swagger.json`, which the base webhook never requests.
- [x] Are the comments free of excess archeology? Yes.
- [x] If comments contain some description of previous implementation, bugs, etc.. - what purpose do they serve? N/A

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/gtn_webhook_proxy_probe_26_2/pr_checklist/). Run via claude-fable-5-2 at medium effort.

</details>

## How to test the changes?
- [x] I've included appropriate [automated tests](https://docs.galaxyproject.org/en/latest/dev/writing_tests.html).
- [x] Instructions for manual testing are as follows:

<details><summary>Manual steps</summary>

1. Start a default Galaxy at the root URL, with no `/training-material/` proxy in front of it.
2. Click the graduation cap in the masthead. The GTN home page should load in the frame, with "Click to run unavailable." under it.

</details>

## License
- [x] I agree to license these and all my past contributions to the core galaxy codebase under the [MIT license](https://opensource.org/licenses/MIT).
