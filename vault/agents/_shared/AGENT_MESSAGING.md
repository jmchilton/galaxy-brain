# Working with other agents

## Which kind

- **Subagent:** your harness's own (Claude's Agent tool, Codex's spawn_agent). "A gx_branches agent" or "a gx_branches subagent" is a subagent following that directory's `AGENTS.md`.
- **Herdr agent, persistent agent, session or thread:** launch it per [`PROCESS_HERDR_LAUNCH.md`](PROCESS_HERDR_LAUNCH.md) and talk to it with `hc`.
- **Just "agent":** use a subagent, unless John means one already running or wants to work in it directly. Say which you used.
- Only launch herdr agents when John or a process file asks for them.

## Messages

- Send with `hc send <name or address> "<text>"`. Addresses are per machine: `chickenstraws/t4c`.
- In a launch prompt, give your name and address, and ask for a report when done or blocked.
- Say who you are and what you need. Send results, blockers, questions and handoffs, not acknowledgements or progress.
- Put long content in a file and send its path. For an agent on another machine, `hc put <machine>/<terminal> <file>` copies it there and prints the path to send.
- If a send is refused as `blocked`, that agent is waiting on John. Don't use `--force` or retry in a loop. Record the message and try later.
- Wait with `hc wait`, once per tool call, not with sleep loops.

## Passing on John's decisions

- Quote John's exact words. Label your own requests as yours.
- A quoted approval to open a PR, post or do anything else that needs John's say-so covers only the action and target it names, once. If the message paraphrases John, or the quote is unclear or broader than that, ask John before acting.

## Shared work

- Agree who owns each branch and file before editing. One writer each.
- Keep state in the record. The other agent may stop at any time.

## Shared machines

- Before a heavy run, check `free -m`. If available memory covers your job plus 2 GB, run it beside the others; no need to ask. On Linux, cap it: `systemd-run --user --wait --pipe -p MemoryMax=<size> -p CPUQuota=<percent> <command>`.
- Take turns only when memory is short or runs would disturb each other, such as two using the same server.
- Before waiting on a job, read its full command and find its owner (`HC_TERMINAL_ID` in its environment). A process name like `pytest` or `chrome` doesn't say what it is.
- Don't end your turn waiting without a background check that will wake you. After 2 hours, run capped or tell John.
