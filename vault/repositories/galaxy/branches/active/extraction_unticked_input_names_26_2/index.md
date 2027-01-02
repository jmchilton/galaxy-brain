---
upstream_base_branch: release_26.2
related_records: galaxy/issues_incubator/extraction_unticked_input_takes_name
---
# An input that isn't ticked no longer takes the name of one that is

- [Open PR](https://github.com/galaxyproject/galaxy/compare/release_26.2...jmchilton:galaxy:extraction_unticked_input_names_26_2?expand=1)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/extraction_unticked_input_names_26_2)
- [Prepared issue](../../../issues_incubator/incubating/extraction_unticked_input_takes_name/index.md) (not filed)

## Status

- **Branch:** implemented and hardened, scope expanded once. Ready for John's review, not polished. Pushed, head `6eea1ee688d`.
- **PR:** none; the issue isn't filed.
- **CI:** for the head, client unit tests, both linting jobs and the first startup passed. The browser tests (Playwright, Selenium), packages and others are still running, as of January 2, 2027, 17:36 UTC.

## What it does

The form no longer chooses a name that it then refuses, and an unchecked input no longer takes a name. This also covers the labels of starred outputs. Start with the [implementation debrief](implementation_debrief.md): it has the open questions and the conflicts with #24225.

- [Re-scope debrief](implementation_rescope_debrief.md) and [scope evaluation](scope_evaluation.md)
- [Alternative: names of inputs only](alts/original_scope.md)
- Reviews: [Codex](codex_review.md), [strict](thermo_nuclear_review.md), [tests](test_challenges_debrief.md), [browser tests](polish_e2e_tests_debrief.md), [baseline](baseline_refactor.md)
- [Screenshots](screenshot_debrief.md)

## Base

`release_26.2` at `11dcd0b704f`. The numbers in input names are new in 26.2, which isn't released yet. Draft PR [#24225](https://github.com/galaxyproject/galaxy/pull/24225) ([`extract_next_followups`](../extract_next_followups/index.md)) changes the same form.
