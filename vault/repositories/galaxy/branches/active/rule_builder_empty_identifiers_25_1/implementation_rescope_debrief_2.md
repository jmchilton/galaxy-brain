# Second rescope debrief

The second scope evaluation ([earlier_drafts/2/scope_evaluation.md](earlier_drafts/2/scope_evaluation.md)) recommended one more small expansion, because the branch had made an old problem worse.

**The problem.** A rule can use a column that is gone, for example after the rule that made it was removed. An emptiness filter then threw, and the form froze in the state before, with the button enabled. On the base, a click then did nothing. With this branch the form went to its waiting screen and stayed there, and the Apply Rules editor saved the broken rules. Other rules didn't throw but went on with the text `undefined`, so samples got names like `s1undefined`. That is the same on the base.

**The change.** `applyRules` now gives such a rule an error, like any other failed rule: "This rule uses a column that doesn't exist." or, if a rule throws for another reason, "This rule can't be applied to this data." The form shows the error beside the rule and disables the button. It's one commit, before the one that had removed the accidental stop, and the form itself needed no change.

Two things came from the reviews. Without rows, as in the tool form of Apply Rules, the columns are counted in a list that "Remove Column(s)" and "Split Column(s)" didn't keep right, so rules on removed columns passed there. And short pasted rows are now filled up in a commit of their own before this one, as the check counts the columns of the first row.

**Side effect.** The tool form of Apply Rules also refuses such rules before the run.

The version without this is [alts/expansion_1.md](alts/expansion_1.md).
