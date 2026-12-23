Launchers for gxformat2 issues records; format in [LAUNCHERS.md](../../../agents/_shared/LAUNCHERS.md).

## 💭 New session
agent_dir: workflow_libs
name: {name}

Let's talk about galaxyproject/gxformat2#{name}. The issue record is {record}.

## 🐴 Work on issue
status: untracked, queued, wip, needs_decision
agent_dir: workflow_libs
name: {name}

Run ./WORK_HORSE.md on galaxyproject/gxformat2#{name}

## ✅ Close issue
status: needs_decision, queued, wip, delegated
agent_dir: workflow_libs
name: {name}
profile: Sonnet (medium)

Close issue galaxyproject/gxformat2#{name} according to the processes described in AGENTS.md.

## 🗄️ Shelve
status: needs_decision, queued, wip
agent_dir: workflow_libs
name: {name}
profile: Sonnet (medium)

Shelve the issue {name} per ../_shared/PROCESS_SHELVE.md. The record is {record}. Blocked on: <user_input_here>
