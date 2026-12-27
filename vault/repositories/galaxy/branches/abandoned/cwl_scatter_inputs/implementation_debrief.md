# CWL scatter input selection

Extracted the parser fix from `5c411467083` onto `dev` `7a37cb6d63d`. `InputProxy.to_dict()` now checks membership in `scatter` before reading `scatterMethod`. Scattered inputs still default to `dotproduct`. All other inputs retain `disabled` even when the step sets a method.

The regression uses the upstream `scatter-valuefrom-wf4.cwl` fixture. Two ports consume the same array. `echo_in1` gets each element while `first` needs the whole array for `$(self[0].instr)`. This change only covers the imported step representation.

## Evidence

- The test failed on the base with `first.scatter_type == "dotproduct"`. All 29 tests in `test/unit/tool_util/test_cwl.py` passed after the fix on Python 3.12. Ruff, Black, isort and `git diff --check` passed.
- Directly checked the same input flags and expression in all three `scatter-valuefrom-wf4.cwl` fixtures. All passed. The fixture revisions were `common-workflow-language` `98e95c4f90c8`, `cwl-v1.1` `3867f2fa4c20` and `cwl-v1.2` `f049263fc4e4`.
- The API run selected `wf_scatter_twoparam_dotproduct_valuefrom` for v1.0, v1.1 and v1.2. An upload job hit a duplicate SQLAlchemy wrapper class error during the first case. The run was interrupted under heavy memory pressure before any case completed. All three `RED_TESTS` entries remain.
- On this base, `scatter_type` exists on the model but the workflow import and execution paths from `cwl_fixes_5` are still missing. Check persistence and runtime behavior separately. The [nested scatter comparison](../../../../../agents/gx_standing/standing_branches/cwl_fixes_5/scatter_baseline.md) also identifies an independent inline ID problem.
