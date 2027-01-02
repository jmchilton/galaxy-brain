# Re-scope debrief

The branch now does two more things, as the [first scope evaluation](earlier_drafts/1/scope_evaluation.md) recommended. This is the first of two allowed expansions.

- **Names of pairs:** files downloaded from Galaxy, such as `Galaxy5-[S1_R1.fastq].fastqsanger`, now give a pair called `S1`. It was called `Galaxy-[S1.fastq]`. Spaces written as `%20` are also cleaned up. The preview shows the same names. Names of library datasets stay as they are.
- **Builder for a single pair:** it shows the same warning. Before, it called swapped files "ready to be created". Users can still create the pair.

The check itself was also rewritten in a shorter form, as the [first strict review](earlier_drafts/1/thermo_nuclear_review.md) asked.

The version before this is described in [alts/original_scope.md](alts/original_scope.md).

**For John:** the new names also change pairs that uploaded fine before. The parent branch had left them alone on purpose.
