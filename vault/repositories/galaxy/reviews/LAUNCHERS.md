Launchers for Galaxy reviews records; format in [LAUNCHERS.md](../../../agents/_shared/LAUNCHERS.md).

## 💬 Respond to review
status: active
agent_dir: gx_reviews
name: {name}
profile: Sonnet (medium)

Respond to galaxyproject/galaxy#{name}. This launch is my approval to run the actions checked in the latest round's findings YAML (or its initial_response_action.md, for a round on Markdown) - which may include opening pull requests, creating issues, pushing commits to the target PR branch, and posting comments. Then finish per ../_shared/QUIET_FINISH.md.

## ✂️ Trim findings
status: active
agent_dir: gx_reviews
name: {name}

Trim the findings for galaxyproject/galaxy#{name} following ../_shared/PROCESS_TRIM_FINDINGS.md. The review record is {record}. Requests beyond the include toggles: <user_input_here>

## 💭 New session
agent_dir: gx_reviews
name: {name}

Let's talk about galaxyproject/galaxy#{name}. The review record is {record}.

## 🔎 Review
status: untracked
agent_dir: gx_reviews
name: {name}

Launch a review of galaxyproject/galaxy#{name}

## ⚡ Quick merge
status: untracked, active
agent_dir: gx_reviews
name: {name}
profile: Sonnet (medium)

Quick merge pull request galaxyproject/galaxy#{name} - skip the initial review process. Check it is still open, not a draft and mergeable; if not, stop and report without merging. Otherwise merge it according to the processes described in AGENTS.md. This launch is my approval to merge. Then clean up the review record and relevant worktree (if present).

## 📝 Address diff comments
status: active
agent_dir: gx_reviews
name: {name}

Address the open differential-review comments in {record} following ../_shared/PROCESS_DIFFERENTIAL_REVIEW_COMMENTS.md.

## 🗄️ Shelve
status: active
agent_dir: gx_reviews
name: {name}
profile: Sonnet (medium)

Shelve the review of {name} per ../_shared/PROCESS_SHELVE.md. The record is {record}. Blocked on: <user_input_here>
