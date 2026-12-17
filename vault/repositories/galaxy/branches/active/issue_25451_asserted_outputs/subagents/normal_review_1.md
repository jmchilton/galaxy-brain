# Normal review 1

Run via Opus 5.5 at default effort, on `df8c93e6472..75c241e3888`. The reviewer confirmed finding 1 with a probe test and found nothing security-sensitive. The 78 tests in the changed unit-test files passed.

I sent findings 1-6 and the minor items back to the implementer. Two points become documentation, not code: the race between quick toggles (it was already there in `postChanges`), and that removing the assertion from a DROP output invalidates the connections from it.

<details><summary>Findings</summary>

**High**

1. **Building a dropped asserted output can raise.** A dropped asserted output still goes through normal output building: label, `format_source`, `<actions>`, `structured_like` and `known_outputs`. That code expects the filter to have stopped it first. The probe hit two crashes:
   - **`structured_like`:** an output with `structured_like` set to an unset optional collection raises AttributeError (`actions/__init__.py:797`).
   - **Label:** `label="${cond.txt}"` with the other branch selected raises NameMapper.NotFound (`get_output_name`, ~1403).

   In a workflow, either crash fails the whole invocation as `unexpected_failure`. The fix is to create those outputs minimally.

**Medium**

2. **A `when`-skipped model operation with asserted outputs raises from `model_operations.py:80` before commit.** The invocation fails and commits partial jobs, plus implicit HDCAs stuck in `new`. Check in `ToolModule.execute` before any job is created, and in `get_errors`.
3. **Rerunning a failed asserted job remaps only part of it.** The `KeyError` on `out_data[jtod.name]` is swallowed after some dependents were remapped and resumed. Skip the outputs the new job lacks, or carry the assertion into reruns of workflow jobs.
4. **Pick-value steps show the toggle, but nothing enforces it.** Likewise, a run-form `AssertOutputPresentAction` attaches to the job but is never enforced.

**Low / minor**

5. **In-memory job queue:** a job errored at creation could still be dispatched. Skipped jobs have the same gap today.
6. **Cache hit with LDDA inputs:** the `completed_job = None` reset comes after the LDDA→HDA conversion guarded by `if not completed_job`.
7. **Code shape:**
   - `from_dict` builds throwaway `PostJobAction` objects.
   - `execute` recomputes the asserted set.
   - `asserted_outputs` is threaded through 7 `execute` signatures.
8. **Tests:**
   - Two unit tests are close to trivial.
   - Nothing tests the model-operation path or outputs whose label or structure depends on guarded state.
9. **Client:** two quick toggles race. Removing the assertion from a DROP output removes the output.
10. **Stale assertions:** flag assertions on outputs the tool no longer has.

**Checked and fine:**

- **Post job action paths:** the action never applies to jobs, and none of the other paths execute it: tool-run PJAs, rerun, refactor, the run form, export, format2.
- **Execution:**
  - DB-tracked handlers grab only NEW jobs.
  - Downstream jobs pause on the errored input.
  - The cache hit is dropped for a failing job.
  - Non-asserted dropped outputs still get null placeholders.
- **Editor:** no false DROP errors when connections are unknown.
- **Design:** storing the assertion as a post job action is pragmatic and fits gxformat2's `out:` → PJA mapping.

</details>
