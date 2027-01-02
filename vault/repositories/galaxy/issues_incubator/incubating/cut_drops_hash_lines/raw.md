# Cut: lines with # and quoted commas

Two findings in the Galaxy field guides' [`docs/galaxy-findings.md`](https://github.com/jmchilton/galaxy-field-guides/blob/main/docs/galaxy-findings.md), both about **Cut** (`Cut1`, 1.0.2).

- **33. Cut leaves out lines that begin with #, without a message.** One job on 26.2.rc1. Evidence: [`2026-12-27-explore-10`](https://github.com/jmchilton/galaxy-field-guides/blob/main/runs/sample-sheet-rnaseq/2026-12-27-explore-10/findings.md). Suggested: say so in the help, report the number of lines, perhaps add a setting that keeps them.
- **37. Cut with Comma splits a quoted text that has a comma of its own.** The script alone, outside Galaxy. Evidence: [`2026-12-27-explore-12`](https://github.com/jmchilton/galaxy-field-guides/blob/main/runs/sample-sheet-rnaseq/2026-12-27-explore-12/findings.md). Suggested: accept only tabular input, or say in the help that quotation marks are ignored.

The proposal covers 33, and the last character that **Cut** loses, which isn't among the findings. The [debrief](debrief.md) says what became of 37.
