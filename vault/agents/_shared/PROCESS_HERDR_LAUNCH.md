Launch a new Herdr workspace running Claude, Codex or Antigravity (`agy`) in an agent directory and hand it an initial prompt. Callers supply:

- `AGENT_DIR` - directory under `vault/agents/` to start in, e.g. `gx_branches`.
- `PROMPT` - the initial prompt.
- `NAME` - the subject, e.g. `<branch>` or `<PR number>`. The agent runs as `<AGENT_DIR>-<NAME>` (just `<AGENT_DIR>` when empty). The script sanitizes it to Herdr's `[a-z][a-z0-9_-]{0,31}` and de-duplicates it against live agents.

Use whatever agent you are unless the user requests another. If you'll work with the agent after launch, follow [`AGENT_MESSAGING.md`](AGENT_MESSAGING.md).

## Launch

```sh
/Users/jxc755/projects/repositories/galaxy-brain/vault/agents/_shared/scripts/launch_agent.sh \
  <AGENT_DIR> <claude|codex|agy> <NAME> "<PROMPT>" [agent args...]
```

Agent args go to the agent for that session only, e.g. `--model opus --effort xhigh` for Claude `-m <model> -c model_reasoning_effort="high"` for Codex, or `--model gemini-4-carbon --effort high` for `agy`. Pass them only when the user asks for a model or effort.

It creates a background workspace, starts the agent, sends the prompt, waits until the agent is working, and prints the kind, name and pane ID. It talks to the Herdr server's socket, so it works outside Herdr too - the same script backs the launch buttons in Obsidian ([`LAUNCHERS.md`](agents/_shared/LAUNCHERS.md)).

If it fails because the server isn't reachable, say so and stop. If the agent didn't become ready (e.g. a trust/startup dialog), inspect with `herdr agent read <pane-id>` and ask the user before answering it. Never run bare `herdr` - it opens the TUI.

With `herdr: app` in [`DISPATCH_CONFIG.yml`](DISPATCH_CONFIG.yml) it starts the agent with herdr-core in a new Herdr desktop app space instead and prints a terminal address such as `t7` rather than a pane ID. Inspect it with `hc read <terminal> --lines 50` or `hc get <terminal>`. Never run bare `hc` or `herdr-app`.

## Report

Tell the user the kind, name, pane ID (or terminal), and the prompt sent. Mention they can jump to it with `herdr agent focus <pane-id>` (app: `herdr-app do agent.focus --terminal <terminal>`) or check progress with `herdr agent read <pane-id> --source recent` (app: `hc read <terminal>`). Target the pane ID, not the name - the Claude `herdr-session-name.sh` hook clears agent names on every prompt.

## Boundaries

- Don't reuse or take over an existing workspace or pane - always create a new one.
- Don't create worktrees or branches - the launched agent does that.
- Don't close workspaces or stop agents.
