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
- prompt: Launch a review of galaxyproject/galaxy#25026
  agent_dir: gx_reviews
  link: https://github.com/galaxyproject/galaxy/pull/25026
  description: |
    🔎 guerler: keep quoted delimiters inside their column in CSV dataproviders; ready, backend, +100/-9.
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
- prompt: Launch a review of galaxyproject/galaxy#25173
  agent_dir: gx_reviews
  link: https://github.com/galaxyproject/galaxy/pull/25173
  description: |
    🔎 mvdbeek [25.1]: job parameters display coerces integers, numeric strings and booleans to floats; ready, tool state, +60/-3.
  status: recommended
  priority: low
  suggested_by: gx_reviews/SUGGESTED_TASKS.md#Review New PRs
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
- prompt: Launch a review of galaxyproject/galaxy#25143
  agent_dir: gx_reviews
  link: https://github.com/galaxyproject/galaxy/pull/25143
  description: |
    🔎 mvdbeek [26.2]: register Pulsar staging failure runner states; ready, jobs/Pulsar, +258/-12 (dannon, nuwang already commenting).
  status: recommended
  priority: low
  suggested_by: gx_reviews/SUGGESTED_TASKS.md#Review New PRs
- prompt: Launch a review of galaxyproject/galaxy#25088
  agent_dir: gx_reviews
  link: https://github.com/galaxyproject/galaxy/pull/25088
  description: |
    🔎 mvdbeek: serialize tool shed repository operations with a database lock; ready, toolshed bug, +497/-1.
  status: recommended
  priority: low
  suggested_by: gx_reviews/SUGGESTED_TASKS.md#Review New PRs
- prompt: Launch a review of galaxyproject/galaxy#25102
  agent_dir: gx_reviews
  link: https://github.com/galaxyproject/galaxy/pull/25102
  description: |
    🔎 davelopez [26.2]: fix empty #{input} names when renaming mapped-over workflow outputs; ready, workflows bug, +165/-1.
  status: recommended
  priority: low
  suggested_by: gx_reviews/SUGGESTED_TASKS.md#Review New PRs
- prompt: Launch a review of galaxyproject/galaxy#25165
  agent_dir: gx_reviews
  link: https://github.com/galaxyproject/galaxy/pull/25165
  description: |
    🔎 mvdbeek [26.2]: allow cross-origin reads of public dataset bytes; ready, API, +310/-38.
  status: recommended
  priority: low
  suggested_by: gx_reviews/SUGGESTED_TASKS.md#Review New PRs
- prompt: Launch a review of galaxyproject/galaxy#25156
  agent_dir: gx_reviews
  link: https://github.com/galaxyproject/galaxy/pull/25156
  description: |
    🔎 dannon: finish moving zip detection onto the leading-signature check; ready, tool framework/util, +101/-15.
  status: recommended
  priority: low
  suggested_by: gx_reviews/SUGGESTED_TASKS.md#Review New PRs
- prompt: Launch a review of galaxyproject/galaxy#25085
  agent_dir: gx_reviews
  link: https://github.com/galaxyproject/galaxy/pull/25085
  description: |
    🔎 davelopez: Outputs section on tool form to preview, rename, tag, hide outputs; ready, UI/API/workflows, large (+3730/-322).
  status: idea
  priority: low
  suggested_by: gx_reviews/SUGGESTED_TASKS.md#Review New PRs
```
