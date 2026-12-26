# CWL scatter checks on 2026-12-26

The parser comparison is complete. The execution baseline remains open. Leave `cwl_fixes_5` at `96af0310d25` until the before/after comparison can cover job counts, order, output shape and conditions.

## Import comparison

Use the ten `tests/scatter/*.cwl` files from [CWL v1.2 at f049263](https://github.com/common-workflow-language/cwl-v1.2/tree/f049263fc4e4d40f13c606ed932f10dcf2154b63/tests/scatter). For each one, call `workflow_proxy(path).to_dict()` and inspect the outer `scatterletters` and inner `scatternumbers` inputs.

| Parser | Imported | Correct scatter flags at both levels |
| --- | ---: | ---: |
| `dev` parser at `7a37cb6d63d` | 0/10 | — |
| `cwl_scatter_inputs` at `e72851ee37a` | 0/10 | — |
| `dev` parser with namespace experiment | 10/10 | 1/10 |
| `cwl_scatter_inputs` with namespace experiment | 10/10 | 10/10 |
| `cwl_fixes_5` at `96af0310d25` | 10/10 | 10/10 |

The unmodified parser on both `dev` and its child stops at `Failed to find index for label end_line`. The experiment applied the rule from `13fb162ff4a` in memory. For an inline subworkflow with a blank-node ID (`_:`), use the enclosing step ID plus `/run` as the workflow ID when resolving references. Keep explicit IDs intact. No worktree edits were needed. Test both kinds of ID in a future extraction.

Only `simple-simple` has correct flags with the namespace change alone. Each simple axis uses one input with implicit dot product. An explicit method applies to two letter inputs on the outer step or two number inputs on the inner step. All other ports should be disabled. The remaining nine fixtures pair dot product, flat cross product or nested cross product with itself or with a simple axis in either order.

## Execution

On the original branch with Python 3.12, the v1.2 `-k scatter` selection found 45 cases. `wf_wc_scatter` passed. The run stopped during `wf_wc_scatter_multiple_merge` under heavy host memory pressure. No other case has a result, including the ten above. The environment used Mercurial 7.2.6 because 7.2 was unavailable.

Retry on a quiet host, one Galaxy suite at a time. Use the same pinned test directory and `conformance_tests.yaml` under `test/functional/tools/cwl_tools/v1.2` on both sides. The normal update script downloads moving branches. From the worktree with the environment activated and Galaxy backend test settings enabled, run

```sh
PYTHONPATH=lib python scripts/cwl_conformance_to_test_cases.py test/functional/tools/cwl_tools v1.2
PYTHONPATH=lib pytest -m cwl_conformance_v1_2 -k scatter lib/galaxy_test/api/cwl/test_cwl_conformance_v1_2.py -vv --junitxml=/tmp/cwl-scatter-$(git rev-parse --short HEAD).xml
```

Record per-case outcomes before replay. Check the conditional and nested workflows even if they already carry green markers. The generic mapping branch still needs its own distinct-job and scheduler recovery tests.
