# Debrief

Prepared 2026-12-07 against dev `f8147a51ae1` and #24435 `aa9f23fa958`. One subagent review round.

## Recommendation

Hold, then post once #24435 and #25261 settle, since both decide what the table says. Worth filing as a design issue; not urgent. No duplicate found.

## Changed from raw

- Raw missed #24435 (open, nekrut; mvdbeek pushed to it), which fixes the Filter null example and adds `accepts_null_elements`. Rescoped to what it leaves.
- Added #25261 (draft, mvdbeek): handles nulls when tools run. Dropped #23676 as peripheral.
- Review: fixed an example whose single boolean couldn't give a mixed list; #25261 isn't limited to required inputs; existing `when` to optional list connections would be flagged too.

## Weak points

- No real workflow is shown to be blocked. Expect "who needs this?".
- The Sort row is avoidable by filtering before sorting. The optional list row is the strongest.

## Not verified

- Nothing was run. A vitest probe against #24435 was denied by the permission system. Earlier runs are in [raw](raw.md).
- Subworkflows: from reading.
- Optional list inputs reading nulls as data: inferred from #24838 and mvdbeek's run with a required input.

## Elsewhere

- By reading, #25261 may skip MultiQC in IWC's RNA-seq workflows when an optional branch is off, if those inputs are required (not checked). May be worth raising there.
- [runtime_dependent_output_filters](../runtime_dependent_output_filters/index.md) recommends `area/workflows/editor`, which a label search didn't find. It may break filing.
