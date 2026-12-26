# Quiet finish

For routine runs whose output lands in the vault or on GitHub. When the run is over, mark it clean unless something below is true:

```sh
hc label "$HC_TERMINAL_ID" "gb.clean=$(date +%s)"
```

Leave it unmarked when:

1. The process didn't finish: a step failed or was skipped, or you stopped early. That includes a broken tool, environment or disk. A red CI run that the process just records is routine, and so is a PR opened as a draft to wait on CI.
2. Your final message needs John: a question, a decision, or a finding that isn't written to the vault.
3. You left work behind: your changes aren't committed and pushed, or the vault sync failed.
4. The run started partway through a conversation with John, which closing would end too.

Tasks, blockers, records and 📎 labels are routine; the agent board shows them. Mark it as the last thing you do, and don't mention it.

The Herdr app sidebar shows a marked agent with a ✕ in place of its status. Clicking it closes the agent, and the sidebar closes it on its own after 4 hours. A new prompt drops the mark (`scripts/hc_session_label.sh`).
