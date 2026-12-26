Launchers for Galaxy branches records; format in [LAUNCHERS.md](../../../agents/_shared/LAUNCHERS.md).

## 🛡️ Harden
status: active
agent_dir: gx_workhorse
name: {name}

Re-harden branch {name}. BRANCH_DIRECTORY is {record}.

## ✨ Polish
status: active
agent_dir: gx_branches
name: {name}

Run ./POLISH_BRANCH.md {name}

## 🚦 Fix CI
agent_dir: gx_branches
name: {name}
profile: Sonnet (high)

Fix CI on branch {name}. BRANCH_DIRECTORY is {record}. Diagnose each red check; fix the ones the branch caused, rerun the unrelated ones, and record the diagnosis in the branch notes.

## 🔀 De-conflict
status: active
agent_dir: gx_branches
name: {name}
profile: Sonnet (high)

De-conflict branch {name}. BRANCH_DIRECTORY is {record}. Rebase it onto its actual base branch per the rebase rules in AGENTS.md, resolve mechanical and clear conflicts, and stop and ask me about substantial ones. Force-push with `--force-with-lease` to the `jmchilton` fork, update the SHA in the branch record, and note the rebase in the branch notes.

## 🚀 Open PR
status: active
agent_dir: gx_branches
name: {name}
profile: Sonnet (medium)

Open the PR for branch {name}. BRANCH_DIRECTORY is {record}. If the CI is done and green, open it directly otherwise open it as a draft waiting on CI. This launch is my approval of the PR open. Stop and ask if pr_description.md is missing. Title the PR with `pr_title` from the branch record's `index.md` frontmatter; if there is none, take the first option in `pr_titles.md`. Update the branch record and queue, then finish per ../_shared/QUIET_FINISH.md.

## 💬 Respond to review
status: active
agent_dir: gx_branches
name: {name}

Respond to the review of branch {name} per ../_shared/RESPOND_TO_REVIEW.md. BRANCH_DIRECTORY is {record}.

## 💭 New session
agent_dir: gx_branches
name: {name}

Let's talk about branch {name}. The branch record is {record}.

## 🛝 Build Slides - Pitch
agent_dir: gx_branches
name: {name}

Yo agent - let's talk about branch {name}. The branch record is {record}. I'd like to implement slides according to `../_shared/PROCESS_SLIDES.md`. The aim for a five minute pitch for this feature. If this branch has a pr_description.md please update it so the second line is a link to the slides - do not rewrite the PR description around the slides though - just amend that line with a link. The PR description should standalone as it is and should not depend on the slides. That said - if the slides contain images that would improve the `{record}/pr_description.md` those could be incorporated (probably the PR description should have its own images already though). If the implementation of the slides results in ideas for strengthen the branch's implementation or ideas - please offer to John to expand the scope and implement these.

## 🗣 Build Slides - Implementation
agent_dir: gx_branches
name: {name}

Yo agent - let's talk about branch {name}. The branch record is {record}. I'd like to implement slides according to `../_shared/PROCESS_SLIDES.md`. The aim for a 10 minute implementation description for this feature. If this branch has a pr_description.md please update it so the second line is a link to the slides - do not rewrite the PR description around the slides though - just amend that line with a link. The PR description should standalone as it is and should not depend on the slides. That said - if the slides contain images that would improve the `{record}/pr_description.md` those could be incorporated (probably the PR description should have its own images already though). If the implementation of the slides results in ideas for strengthen the branch's implementation or ideas - please offer to John to expand the scope and implement these.

## 🖼️ Build Poster
agent_dir: gx_branches
name: {name}

Yo agent - let's talk about branch {name}. The branch record is {record}. I'd like to build a poster according to `../_shared/PROCESS_POSTER.md`. Don't edit `{record}/pr_description.md` - it should stand alone. If the poster's render or any of its figures would strengthen the PR description, offer that to John instead. If building the poster results in ideas for strengthening the branch's implementation, its evidence or its PR description - please offer to John to expand the scope and implement these.

## 🔬 Build Application Note
agent_dir: gx_branches
name: {name}

Yo agent - let's talk about branch {name}. The branch record is {record}. I'd like to write an application note according to `../_shared/GX_PROCESS_APPLICATION_NOTE.md`.

## 📝 Address diff comments
status: active
agent_dir: gx_branches
name: {name}

Address the open differential-review comments in {record} following ../_shared/PROCESS_DIFFERENTIAL_REVIEW_COMMENTS.md.

## 🗄️ Shelve
status: active
agent_dir: gx_branches
name: {name}
profile: Sonnet (medium)

Shelve the branch {name} per ../_shared/PROCESS_SHELVE.md. The record is {record}. Blocked on: <user_input_here>

## 🪦 Abandon
status: active
agent_dir: gx_branches
name: {name}
profile: Sonnet (medium)

Abandon branch {name}; this launch is my explicit abandonment. The record is {record}. Follow "Abandoned Branches" and "Cleaning up Worktrees" in ../_shared/MY_BRANCHES_INDEX.md. If an open PR exists, stop and ask before closing it. Reason: <user_input_here>
