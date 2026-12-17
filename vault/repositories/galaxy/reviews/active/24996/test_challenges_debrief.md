# Test challenges debrief — #24996 @ 30d2dcaa16a

Single unit test `test_sam_merge_keeps_first_header_and_all_reads` (test/unit/data/datatypes/test_tabular.py).

- Not implementation-mirroring: asserts merged file content via public `Sam.merge`. Keep.
- No mocks; uses `tmp_path`. Fine.
- Right layer: `merge` is a static file-level helper; an API/integration split-job test would be far heavier for no extra signal. Keep as unit.
- Red check (analytical; worktree has no .venv so not run): old code ran `subprocess.check_call(list, shell=True)`, which executes only `egrep` with no pattern -> exit 2 -> CalledProcessError. Test would fail on base, passes on fix.

Suggestions: none required. Optional: one split file with header only (no reads) would cover the empty-part case cheaply; skip unless reviewer wants it.
