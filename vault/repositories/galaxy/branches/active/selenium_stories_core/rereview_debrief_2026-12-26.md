# Rebase and re-review — 2026-12-26

Rebased #24137 from `c9cbdb03895` (31 commits, base `c63ffc2ccae`) onto dev `7a37cb6d63d` as `fbe5f753726` (11 commits), fixed what the re-review found, and pushed.

Run via claude-opus-5-6.

## Conflicts

Both came from dev editing functions this branch moves. The moved code was cut from dev's current file by script, not from the branch's old copy.

- `managers/markdown_util.py`: dev had made `to_pdf_raw` load only `data:` URLs, and added `to_plain_text`, the PDF render pool and public `check_can_convert_to_pdf_or_raise`. The converters (`to_html`, `to_plain_text`, `to_pdf_raw`, the URL fetchers, `weasyprint_available`) now live in `galaxy.util.markdown_convert`. The pool and branding code stays.
- `managers/notification.py`: imports only.
- dev's tests for the moved code (`test_markdown_pdf.py`, `test_markdown_to_plain_text.py`) moved to `test/unit/util` with it.

## Found and fixed

| Finding | Fix |
|---|---|
| The branch's `to_pdf_raw(directory=)` rendered from a file and resolved relative URLs on disk. dev now refuses anything but `data:` URLs, so keeping it would have undone that, and dropping it would have left stories' PDFs with no images. | `directory=` is gone. A story embeds its screenshots as `data:` URLs for the PDF. |
| dev now requires new modules to be fully typed (`mypy.ini`). The moved code failed with 4 errors. | Annotated. No red-list entry added. |
| The "Test Failed" note used a fenced block, but `to_html` doesn't enable fences. A browser error with a blank line lost its formatting, and its markup was interpreted. | Quoted as an indented block with `galaxy.util.markdown.literal_via_fence`. |
| A skipped test's story looked like a complete one. | It ends with "Test Skipped" and the reason. |
| `latest` was dead when the directory was given as a relative path, and broke if the tree was moved. | Relative link. |
| A failed `gx-dump-tour` story said "stopped after the step above", even with no steps, and gave no reason. | Quotes the error, through a helper shared with `selenium_test`. |
| Dead flexibility: `screenshot_path(extension=)`, the `NarratesScreenshots` protocol, and a Markdown-missing branch in a module that exists for Markdown. | Removed. The tour callback takes a `GalaxySeleniumContext`. |
| `NavigatesGalaxy.screenshot` was typed `-> None` although `screenshot_if` returns its result. | `-> str \| None`. |
| `GALAXY_TEST_STORIES_DIRECTORY` was documented only in the PR. | Section in `doc/source/dev/writing_tests.md`. |

The PDF, failure-note, skip and `latest` tests were each run against the old behaviour and failed.

## History

The 31 commits included many fixups of each other. The 11 are: celery import, markdown move, stale highlight, tour loading move, stories package, context wiring, `selenium_test` wiring, Apply Rules captions, `DriverWrapper`, `StoryTourCallback`, `gx-dump-tour`. Each was checked on its own for lint, lock freshness and the story, tour, context, decorator, markdown and notification unit tests. That check ran before the last small fix, the shared failure note, was folded in.

It still reads as one PR. The move, the model and the wiring have no use without each other.

## Scope questions

- **celery import: split it out, targeting a release branch.** dev has not fixed it. #23525 introduced it on `release_25.1`, and it's on every branch since. `import galaxy_test.base.api` raises `ModuleNotFoundError: galaxy.celery` on a clean install of the published `galaxy-test-base` 25.1.3 and 26.1.2. A PR against dev alone wouldn't fix those. 25.1.0 was released 2025-12-12, just past the one-year window, so `release_26.0` is the policy answer. It's the first commit here because the new package suite needs it; drop it once the fix merges forward.
- **Stale highlight: keep it.** It's its own commit, about 10 lines, and tour stories are what hit it.

## Verification

Local, on `fbe5f753726` unless noted:

- `test/unit/selenium`, `test/unit/test_selenium`, the Markdown and RST suites, notifications and workflow Markdown: 744 passed, 5 skipped, 5 failed. The 5 are in `test_driver_factory.py`, which matches dev: no chromedriver or geckodriver on `PATH`, and missing system libraries for Firefox.
- The same Markdown and story tests with weasyprint 70 loaded, so dev's URL-fetcher tests run instead of skipping: 181 passed.
- `make mypy` equivalent (2769 files), ruff, black, isort, and `update.sh --check` with the pinned uv: clean.
- Live Playwright, `test_run_apply_rules_tutorial` with `GALAXY_TEST_STORIES_DIRECTORY` set: passed, on the same code before the commits were rebuilt. It wrote 15 screenshots, `story.md`, `story.html` and a 15-page `story.pdf` with every image in it.
- Live `gx-dump-tour core.history`, before the failure-note fix: 9 highlighted steps, then the upload job outlasted the CLI's 15-second wait on a machine at load 29. The partial story and its PDF were written. **No complete tour walk since the rebase.** `test_core_history` with stories on was stopped at load 55 before it started.

CI on `fbe5f753726`, checked 2026-12-26 21:07 UTC. Green: Playwright (both shards), Integration Selenium, unit, lint on 3.11 and 3.15, API, startup (including "Installed startup test", red on the old head), and packages on 3.15. Two reds, both network failures:

- Packages on 3.11: `test_predictions_match_tensorflow` got a 503 from raw.githubusercontent.com. The util, selenium and test_selenium packages passed before it.
- Integration host-services: Minikube setup timed out downloading kubectl, before any test ran.

One integration shard was still running.

## Left alone

- `pytest.skip()` inside a test isn't a `unittest.SkipTest`, so `selenium_test` doesn't see it and the story directory is left without a document. One test does this.
- A discarded retry's screenshots stay in the story directory. They're left out of the document and the zip.
- `dump_tour` reads the tour file twice, once for the title.
