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
- prompt: Launch a review of galaxyproject/galaxy#25246
  agent_dir: gx_reviews
  link: https://github.com/galaxyproject/galaxy/pull/25246
  description: |
    🔎 nuwang: upload Pulsar job outputs without storage credentials in the job; jobs, large +2825/-28; has temporary test commit.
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
- prompt: Launch a review of galaxyproject/galaxy#25494
  agent_dir: gx_reviews
  link: https://github.com/galaxyproject/galaxy/pull/25494
  description: |
    🔎 Direct ask 2026-12-28. guerler: tool_execution table for direct and workflow tool runs, building on your EXEC_STATE idea; asks if it fits your plans; early draft, +1251/-623.
  status: recommended
  priority: high
  suggested_by: gx_reviews/SUGGESTED_TASKS.md#Review New PRs
- prompt: Launch a review of galaxyproject/galaxy#25501
  agent_dir: gx_reviews
  link: https://github.com/galaxyproject/galaxy/pull/25501
  description: |
    🔎 Direct ask: review re-requested 2026-12-23, after your 12-22 approval. davelopez [26.2]: discard outputs of jobs deleted by cancelling an invocation; mvdbeek still worried about lock time; draft, +237/-21.
  status: recommended
  priority: high
  suggested_by: gx_reviews/SUGGESTED_TASKS.md#Review New PRs
- prompt: Launch a review of galaxyproject/galaxy#25557
  agent_dir: gx_reviews
  link: https://github.com/galaxyproject/galaxy/pull/25557
  description: |
    🔎 mvdbeek [26.2]: stopped interactive tool jobs no longer race into error state; jobs, ready, +206/-33.
  status: recommended
  priority: low
  suggested_by: gx_reviews/SUGGESTED_TASKS.md#Review New PRs
- prompt: Launch a review of galaxyproject/galaxy#25520
  agent_dir: gx_reviews
  link: https://github.com/galaxyproject/galaxy/pull/25520
  description: |
    🔎 afgane [26.2]: submit jobs in the container recorded for them instead of resolving it twice; job runners, ready, +12/-13.
  status: recommended
  priority: low
  suggested_by: gx_reviews/SUGGESTED_TASKS.md#Review New PRs
- prompt: Launch a review of galaxyproject/galaxy#25570
  agent_dir: gx_reviews
  link: https://github.com/galaxyproject/galaxy/pull/25570
  description: |
    🔎 mvdbeek: script the custom tool agent's models in its tests instead of patching them; testing refactor, ready, +265/-505.
  status: recommended
  priority: low
  suggested_by: gx_reviews/SUGGESTED_TASKS.md#Review New PRs
- prompt: Launch a review of galaxyproject/galaxy#25461
  agent_dir: gx_reviews
  link: https://github.com/galaxyproject/galaxy/pull/25461
  description: |
    🔎 zerafachris [26.0]: keep resubmit rules of generated destinations across restarts; jobs, ready, +110/-21.
  status: recommended
  priority: low
  suggested_by: gx_reviews/SUGGESTED_TASKS.md#Review New PRs
- prompt: Launch a review of galaxyproject/galaxy#25489
  agent_dir: gx_reviews
  link: https://github.com/galaxyproject/galaxy/pull/25489
  description: |
    🔎 dannon: fix collection data landings, show sample sheet landings as a table; collections, ready, +1030/-87.
  status: recommended
  priority: low
  suggested_by: gx_reviews/SUGGESTED_TASKS.md#Review New PRs
- prompt: Follow up on galaxyproject/galaxy#24996 (vault/repositories/galaxy/reviews/active/24996/).
  agent_dir: gx_reviews
  link: https://github.com/galaxyproject/galaxy/pull/24996
  record: galaxy/reviews/24996
  kind: human
  description: |
    👀 You approved 2026-12-17, not merged; no author response since. Two Test (3.10) jobs not green, rest pass.
  status: recommended
  priority: high
  suggested_by: gx_reviews/SUGGESTED_TASKS.md#Needs Follow Ups
- prompt: Follow up on galaxyproject/galaxy#25469 (vault/repositories/galaxy/reviews/active/25469/).
  agent_dir: gx_reviews
  link: https://github.com/galaxyproject/galaxy/pull/25469
  record: galaxy/reviews/25469
  kind: human
  description: |
    👀 Round 0 review (1 P2) ready, unposted, nothing checked. mvdbeek asked 2026-12-28 to drop the scheme argument instead of fixing it.
  status: recommended
  priority: high
  suggested_by: gx_reviews/SUGGESTED_TASKS.md#Needs Follow Ups
- prompt: Follow up on galaxyproject/galaxy#25497 (vault/repositories/galaxy/reviews/active/25497/).
  agent_dir: gx_reviews
  link: https://github.com/galaxyproject/galaxy/pull/25497
  record: galaxy/reviews/25497
  kind: human
  description: |
    👀 Round 0 review (3 P1, 4 P2, 4 P3) ready, unposted, nothing checked. mvdbeek posted an overlapping review; bgruening would fix quay.io manifests, not Galaxy.
  status: recommended
  priority: high
  suggested_by: gx_reviews/SUGGESTED_TASKS.md#Needs Follow Ups
- prompt: Follow up on galaxyproject/galaxy#25498 (vault/repositories/galaxy/reviews/active/25498/).
  agent_dir: gx_reviews
  link: https://github.com/galaxyproject/galaxy/pull/25498
  record: galaxy/reviews/25498
  kind: human
  description: |
    👀 Round 0 review (8 P2, 12 P3) ready, unposted, nothing checked; new commits since the reviewed head.
  status: recommended
  priority: high
  suggested_by: gx_reviews/SUGGESTED_TASKS.md#Needs Follow Ups
- prompt: Follow up on galaxyproject/galaxy#23986 (vault/repositories/galaxy/reviews/active/23986/).
  agent_dir: gx_reviews
  link: https://github.com/galaxyproject/galaxy/pull/23986
  record: galaxy/reviews/23986
  kind: human
  description: |
    👀 sveinugu addressed you 2026-12-18: threat model needs major design changes; not urgent, input for next year.
  status: recommended
  priority: high
  suggested_by: gx_reviews/SUGGESTED_TASKS.md#Needs Follow Ups
```
