```gb-tasks
- prompt: Launch a review of galaxyproject/galaxy#24613
  agent_dir: gx_reviews
  link: https://github.com/galaxyproject/galaxy/pull/24613
  description: |
    🔎 nekrut: preserve uninitialized collection elements in model-store export/import; collections, ready, real repro w/ backport.
  status: recommended
  priority: low
  suggested_by: gx_reviews/SUGGESTED_TASKS.md#Review New PRs
- prompt: Follow up on galaxyproject/galaxy#23522 (vault/repositories/galaxy/reviews/active/23522/).
  agent_dir: gx_reviews
  link: https://github.com/galaxyproject/galaxy/pull/23522
  record: galaxy/reviews/23522
  kind: human
  description: |
    👀 John directly in reviewRequests; only a comment posted 2026-10-28, natefoo/mvdbeek discussion since.
  status: recommended
  priority: high
  suggested_by: gx_reviews/SUGGESTED_TASKS.md#Needs Follow Ups
  snoozed_until: 2026-11-30
- prompt: Launch a review of galaxyproject/galaxy#24154
  agent_dir: gx_reviews
  link: https://github.com/galaxyproject/galaxy/pull/24154
  description: |
    🔎 Direct ask: John in reviewRequests (never reviewed). mvdbeek [26.1] filtered outputs as skipped placeholders for skipped jobs; draft, +83/-2.
  status: recommended
  priority: high
  suggested_by: gx_reviews/SUGGESTED_TASKS.md#Review New PRs
  snoozed_until: 2026-11-30
- prompt: Launch a review of galaxyproject/galaxy#25002
  agent_dir: gx_reviews
  link: https://github.com/galaxyproject/galaxy/pull/25002
  description: |
    🔎 mvdbeek: rename workflow outputs from connected step inputs via $(inputs.name); ready, workflows, +749/-22.
  status: recommended
  priority: low
  suggested_by: gx_reviews/SUGGESTED_TASKS.md#Review New PRs
- prompt: Launch a review of galaxyproject/galaxy#25008
  agent_dir: gx_reviews
  link: https://github.com/galaxyproject/galaxy/pull/25008
  description: |
    🔎 pauldg: drop pgcrypto requirement from purge_deleted_users_gdpr, redact old private role names; ready, backend/migrations, +57/-10.
  status: idea
  priority: low
  suggested_by: gx_reviews/SUGGESTED_TASKS.md#Review New PRs
- prompt: Follow up on galaxyproject/galaxy#24818 (vault/repositories/galaxy/reviews/active/24818/).
  agent_dir: gx_reviews
  link: https://github.com/galaxyproject/galaxy/pull/24818
  record: galaxy/reviews/24818
  kind: human
  description: |
    👀 John directly in reviewRequests; initial review unposted (only P2 1 + P3 1 comments 2026-11-12, no reply); PR now CI-green/clean.
  status: recommended
  priority: high
  suggested_by: gx_reviews/SUGGESTED_TASKS.md#Needs Follow Ups
- prompt: Follow up on galaxyproject/galaxy#25081 (vault/repositories/galaxy/reviews/active/25081/).
  agent_dir: gx_reviews
  link: https://github.com/galaxyproject/galaxy/pull/25081
  record: galaxy/reviews/25081
  kind: human
  description: |
    👀 Initial review ready, unposted, no actions checked.
  status: recommended
  priority: high
  suggested_by: gx_reviews/SUGGESTED_TASKS.md#Needs Follow Ups
- prompt: Follow up on galaxyproject/galaxy#24190 (vault/repositories/galaxy/reviews/active/24190/).
  agent_dir: gx_reviews
  link: https://github.com/galaxyproject/galaxy/pull/24190
  record: galaxy/reviews/24190
  kind: human
  description: |
    👀 Record leaves #24190's fate to you (superseded on 26.2 by issue_24303 branch).
  status: recommended
  priority: high
  suggested_by: gx_reviews/SUGGESTED_TASKS.md#Needs Follow Ups
- prompt: Launch a review of galaxyproject/galaxy#25168
  agent_dir: gx_reviews
  link: https://github.com/galaxyproject/galaxy/pull/25168
  description: |
    🔎 bernt-matthias: honor <infer_from> suffixes on upload; ready, datatypes, +175/-2.
  status: recommended
  priority: low
  suggested_by: gx_reviews/SUGGESTED_TASKS.md#Review New PRs
- prompt: Launch a review of galaxyproject/galaxy#25132
  agent_dir: gx_reviews
  link: https://github.com/galaxyproject/galaxy/pull/25132
  description: |
    🔎 bernt-matthias: a missing data table conf source no longer aborts the whole reload; ready, tool framework, +56/-3.
  status: recommended
  priority: low
  suggested_by: gx_reviews/SUGGESTED_TASKS.md#Review New PRs
- prompt: Launch a review of galaxyproject/galaxy#25200
  agent_dir: gx_reviews
  link: https://github.com/galaxyproject/galaxy/pull/25200
  description: |
    🔎 Direct ask. mvdbeek: open all tool data tables to user-defined tools by default (follow-up to #24798); +348/-53.
  status: recommended
  priority: high
  suggested_by: gx_reviews/SUGGESTED_TASKS.md#Review New PRs
- prompt: Launch a review of galaxyproject/galaxy#25178
  agent_dir: gx_reviews
  link: https://github.com/galaxyproject/galaxy/pull/25178
  description: |
    🔎 Direct ask. mvdbeek [25.1]: render Markdown as plain text in notification emails; +253/-19.
  status: recommended
  priority: high
  suggested_by: gx_reviews/SUGGESTED_TASKS.md#Review New PRs
- prompt: Launch a review of galaxyproject/galaxy#24710
  agent_dir: gx_reviews
  link: https://github.com/galaxyproject/galaxy/pull/24710
  description: |
    🔎 Direct ask. mvdbeek: let from_url selects use other parameter values; +627/-11.
  status: recommended
  priority: high
  suggested_by: gx_reviews/SUGGESTED_TASKS.md#Review New PRs
- prompt: Launch a review of galaxyproject/galaxy#25246
  agent_dir: gx_reviews
  link: https://github.com/galaxyproject/galaxy/pull/25246
  description: |
    🔎 nuwang: upload Pulsar job outputs without storage credentials in the job; jobs, large +2825/-28; has temporary test commit.
  status: recommended
  priority: low
  suggested_by: gx_reviews/SUGGESTED_TASKS.md#Review New PRs
- prompt: Launch a review of galaxyproject/galaxy#25245
  agent_dir: gx_reviews
  link: https://github.com/galaxyproject/galaxy/pull/25245
  description: |
    🔎 nuwang: follow-ups to mvdbeek's #24484 review (Pulsar object store staging); +505/-30.
  status: recommended
  priority: low
  suggested_by: gx_reviews/SUGGESTED_TASKS.md#Review New PRs
- prompt: Launch a review of galaxyproject/galaxy#25255
  agent_dir: gx_reviews
  link: https://github.com/galaxyproject/galaxy/pull/25255
  description: |
    🔎 mvdbeek [26.2]: leave required restricted workflow parameters unset on the run form; +133/-2.
  status: recommended
  priority: low
  suggested_by: gx_reviews/SUGGESTED_TASKS.md#Review New PRs
- prompt: Launch a review of galaxyproject/galaxy#25215
  agent_dir: gx_reviews
  link: https://github.com/galaxyproject/galaxy/pull/25215
  description: |
    🔎 IViol: remove sessions, chats, API keys and credentials of purged users; backend, +234/-5.
  status: recommended
  priority: low
  suggested_by: gx_reviews/SUGGESTED_TASKS.md#Review New PRs
- prompt: Launch a review of galaxyproject/galaxy#25248
  agent_dir: gx_reviews
  link: https://github.com/galaxyproject/galaxy/pull/25248
  description: |
    🔎 ZuolinCheng: require merged Conda env for multi-package jobs; tool dependencies, +85/-0.
  status: recommended
  priority: low
  suggested_by: gx_reviews/SUGGESTED_TASKS.md#Review New PRs
- prompt: Follow up on galaxyproject/galaxy#25260 (vault/repositories/galaxy/reviews/active/25260/).
  agent_dir: gx_reviews
  link: https://github.com/galaxyproject/galaxy/pull/25260
  record: galaxy/reviews/25260
  kind: human
  description: |
    👀 Round 0 review (3 P2, 8 P3) ready, unposted, no actions checked.
  status: recommended
  priority: high
  suggested_by: gx_reviews/SUGGESTED_TASKS.md#Needs Follow Ups
- prompt: Follow up on galaxyproject/galaxy#25177 (vault/repositories/galaxy/reviews/active/25177/).
  agent_dir: gx_reviews
  link: https://github.com/galaxyproject/galaxy/pull/25177
  record: galaxy/reviews/25177
  kind: human
  description: |
    👀 Round 0 review (2 P2, 2 P3) ready, unposted, no actions checked.
  status: recommended
  priority: high
  suggested_by: gx_reviews/SUGGESTED_TASKS.md#Needs Follow Ups
```
