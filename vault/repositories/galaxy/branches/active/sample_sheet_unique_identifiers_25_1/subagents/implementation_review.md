# Review of the first implementation

Run via Claude Opus 5.6 at high effort, in a fresh subagent. It found a second way to lose samples, which is fixed now, and no wrong import among the cases the branch covers.

## Acted on

- **A `Name` column in an uploaded sheet replaced the identifiers.** Samples with the same name were lost, and every pair lost one of its files. The column is ignored now, in a commit of its own.
- **Names of pairs pasted in two columns could be invented:** `SRR100` and `SRR200` became `SRR00`. Now only the words that both names start with count, otherwise the first file's name.
- **Queries were part of the names of single files:** two links ending in `reads.fq.gz?download=1` became `reads.fq.gz?download=1` and the same with `_2` after the query. Now `reads` and `reads_2`. Links like `get?id=1` keep their query, as it is all that tells them apart.
- **Short rows** are filled up before the name is added.
- **`navigation.yml` merged into 26.2 without a conflict, but with the key `toast` twice.** It now sits where it conflicts.

## Not acted on

- **A third column with identifiers beside pairs is read as another link.** Old, and for the scope evaluation.
- **`reads_2` for a second pair looks like a reverse read.** The sheet has always numbered this way. A question for John.
- **`a` and `a ` count as different.** Galaxy stores both, so nothing is lost.

## Fine

The commit from 26.1 is identical except for its tests. All sources of links pass the check, and existing collections use an API that refuses repeated names. Numbering skips taken names. The advice on merging forward is in the implementation debrief.
