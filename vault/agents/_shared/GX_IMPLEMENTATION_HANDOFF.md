If you're an agent building a Galaxy feature, fixing a bug, doing a refactoring, etc... - John does not want you to write a PR description, open a PR, etc...

Security branches don't use this handoff. Don't push or record them; hand them to `gx_security` per [SECURITY_REPORTS.md](SECURITY_REPORTS.md).

When the unit of work is "done" - John wants a branch on their remote with work reviewed and a single line in vault/repositories/galaxy/branches/MY_BRANCHES.md describing the branch under either the branches_implemented_needs_ci section if things are mostly in a shippable state section or the ``branches_need_decision`` if things need more work of the development unveiled significant design issues, preconditions, etc... If this session has resulted a branch we have seen a greenish CI for -please skip branches_implemented_needs_ci and place in branches_implemented. Even if the goal is to abandon the work - please register this in ``branches_need_decision`` with a suggested action of abandoning the work. The branch management agent will go through the debrief process on that - you as the implementer should not.

Place the implementation debrief in `vault/repositories/galaxy/branches/active/<branch_name>/implementation_debrief.md`  following [REPOSITORY_BRANCHES.md](REPOSITORY_BRANCHES.md). 
