# Running Galaxy code and tests

## Running Python

Use the worktree's `.venv` (no `.venv` → `/galaxy-bootstrap`; `pq` errors → `uv pip install psycopg_binary` from the worktree):

- Tests: `source .venv/bin/activate && PYTHONPATH=lib pytest <path>`.
- Scripts: write them to the scratchpad, run with `.venv/bin/python <script>`. Not bare `python3`, and not `uv run python -` heredocs.
- JSON from `curl`: `jq`, not `python3 -c`.
- ruff, black, isort and mypy come from `.venv/bin` at CI's pins; not `uvx`. If one is missing, install `lib/galaxy/dependencies/pinned-{lint,typecheck}-requirements.txt` into `.venv` rather than reaching for another copy.
- Quick mypy: `.venv/bin/mypy <changed files>` from the worktree root (`cd lib` first pulls in unrelated errors). Judge `make mypy` against the base branch, not by raw count.

## Tests

- Run and debug API, integration, framework and framework-workflow tests with `/galaxy-backend-tests`, and Playwright/Selenium tests with `/galaxy-playwright`.
- These are slow. Run only the tests the branch adds or edits, one run at a time. Whole files and suites go to fork CI, which also catches regressions.
- Iterate on E2E tests with Playwright, then do one Selenium pass over them at the end.
- Beside other agents' work, follow "Shared machines" in [AGENT_MESSAGING.md](AGENT_MESSAGING.md).
- Stop the servers you started when you hand off.

## Client tests

Run client vitest under the node pinned in `client/.node_version` (`npm_config_use_node_version=<version> pnpm exec vitest run <path>`); the default node 25 breaks happy-dom's `localStorage` on unmodified `dev`.
