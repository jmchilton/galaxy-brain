# Alt: original scope

Branch `backport_24113_icon_listeners_26_2_alt_original_scope`, on the `jmchilton` fork at `f7d2a113764`.

It is the branch as first handed off on 2026-12-26: the four cherry-picks of #24113 and the one new test that clicks the workbook upload icon. Nothing else.

The working branch adds four commits on top of it that fix swapping a pair in the paired list builder. John asked for that on 2026-12-27, after the first hand-off showed that the repaired swap button reaches a bug that is also on `dev` and `release_26.1`.

Use this alt if the backport should go up as a pure backport, with the swap fix as a separate PR.
