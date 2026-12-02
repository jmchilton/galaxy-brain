# Debrief

Researched on `origin/dev` `c6eaa04af24` and #25178's head while reviewing #25178.

- `galaxy_infrastructure_url` user-facing readers on dev: `run_notifications.py:317`, `notification.py:339`, `completion_hooks/export.py:123`, `api/mcp.py:235` (fallback only; request first), `agents/operations.py:212,904`. Correct internal readers: Pulsar runner, `jobs/__init__.py` destination config.
- `config.hostname` (added `cba683ac87a`, 2023) is derived, not a schema option; only reader on dev is the default `email_from`. 25.1 password reset also prints it. Not exposed by `managers/configuration.py`.
- `instance_access_url` read only by `markdown_util` and the client.
- 25.1 `EmailAction` uses the infrastructure URL; dev replaced it with an inert stub plus run notifications.
- Run notification requests are created inside requests (`tools/execute.py`, `WorkflowInvocation`), so the request URL can be captured; needs a column.
- No duplicate issue found (searched `instance_access_url`, `infrastructure_url`).

Deviations from John's raw idea, argued in the proposal's alternatives: request URL first rather than `instance_access_url` first; no `infrastructure_facing_hostname` (no consumer); no `getfqdn` fallback for internal URLs (they need a full URL and already have a default).

John: `galaxy_infrastructure_url` stays as the last user-facing fallback, after request URL and `instance_access_url` are exhausted (first draft dropped it entirely).

Not yet done: PREPARE_TO_FILE's subagent review round, pending John's call on request-vs-access precedence.
