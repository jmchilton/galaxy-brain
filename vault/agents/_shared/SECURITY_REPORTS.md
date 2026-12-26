# Private security reports

Write suspected security findings and sensitive evidence directly to a unique
`~/security-<project>-<task>-<date>.md` report with owner-only permissions
(`0600`). Tell John privately where it was saved.

- Never record sensitive findings or private report paths in repositories
  (including ignored files), commit messages, or public outputs. Exception: retro
  session dumps (`PROCESS_DUMP_SESSION_FOR_RETRO.md`).
- Keep ordinary review findings in normal notes. This overrides repository output
  instructions. Give subagents this policy before starting; their returned
  summaries must be non-sensitive.
- Request approval if home-directory writing requires it. Never fall back to the
  repo if blocked.
- If sensitive material is already in the repo, stop syncing it and notify John.
  Deleting a file doesn't erase Git history; don't rewrite history on your own.

## Security branches

A branch is a security branch if it fixes a suspected vulnerability in released
code, or its diff, tests or name would reveal one. Our normal process is public,
so until disclosure a security branch skips it. This overrides every other
process document and any tool's advice to publish. No:

- **galaxy-brain files**, ignored ones included: branch, issue or review records,
  `MY_*.md` lines, debriefs, snapshots, screenshots, incubator drafts, research
  requests, task cards or vault notes.
- **Pages**: claude.ai artifacts or docs, slides, posters, gists or site pages.
- **Public GitHub activity**: pushes to John's fork or any other public remote
  (so no fork CI), PRs, issues or comments.

Don't leave a placeholder saying something was withheld; that's a hint too.

## Handing off Galaxy findings

`gx_security` owns suspected security issues in Galaxy and the Tool Shed. Write
the report, then launch `gx_security` per
[PROCESS_HERDR_LAUNCH.md](PROCESS_HERDR_LAUNCH.md) on the same machine, with a
neutral name and only the report's path in the prompt. Launch once per task, from
the coordinator, not from subagents. If it can't launch, tell John.

- **Unrelated to your branch**: carry on with your work.
- **Your branch is a security branch**: stop and don't push. Put the worktree path
  and branch name in the report. If it's already pushed or recorded, tell John
  right away; don't delete or force-push it.

`gx_security` may find it's fine to handle in public; John or it will say so.
For other projects, stop and ask John.
