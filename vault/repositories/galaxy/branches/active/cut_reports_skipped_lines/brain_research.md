```yaml
documents:
  - path: vault/repositories/galaxy/issues_incubator/incubating/cut_drops_hash_lines/debrief.md
    why: Who depends on skipping these lines, the quotation mark case, version and base choices, the design from PR 1190, and `reproduce.sh` beside it runs the script without a server.
  - path: vault/repositories/galaxy/branches/merged/stock_tools_review_clean/initial_implementation_debrief.md
    why: Its "Versions" paragraph records the convention for stock tools from PR 21648, that a bug fix keeps the version and a bump needs a copy of the old one.
    load_when: Deciding whether to change the `Cut1` version, especially if a setting is added.
  - path: vault/research/Component - Tool Profile Versions and Upgrade Advisor.md
    why: A tool without a `profile` is treated as 16.01, where output on stderr fails the job, so the message must go to stdout.
    load_when: Writing or reviewing the message.
  - path: vault/research/Component - Tool Testing Infrastructure.md
    why: How tool tests carry stdout assertions and are run.
    load_when: Adding the tool test with `assert_stdout`.
  - path: vault/research/Component - Job Completion Lifecycle.md
    why: Where `finish()` appends the job's stdout to the output dataset's `info`, which is how the user sees the message.
    load_when: Checking how the message shows in the history.
  - path: vault/repositories/galaxy/issues/closed/24311/debrief.md
    why: Earlier sighting of `chop` in `cutWrapper.pl` eating the last character without a final newline; a `chomp` fix was noted as existing only on `galaxy_ui_driver`.
    load_when: Evaluating the `chop` to `chomp` expansion.
research_requests: []
```
