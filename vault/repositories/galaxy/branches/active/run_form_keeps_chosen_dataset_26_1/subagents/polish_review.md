Run via Claude Opus.

# Review during the polish

**No reason not to ship, and no case where the workflow runs on a dataset that the user didn't see.** Reviewed at `0ef234cdc94`.

The reviews of the whole branch on structure, tests and performance had seen `b408b549cc9`. This one read what changed since then, and most closely the last fix (`git diff 29d0da07f17 HEAD`), which nobody had reviewed. Then it read the whole branch once. It ran temporary Vitest cases on the real components. It used no Galaxy server and no browser.

## Findings

All are low. None changed the code.

| Finding | Seen | What was done |
| --- | --- | --- |
| A landing request names an element of a collection and, after it, a dataset of another history. Once the user goes to that history, the field shows only the element | yes | Left. The server refuses elements as workflow inputs, so no wrong run follows |
| A landing request with a list that contains a URL stops the form from opening. With `{values: [{src: "url", …}]}` the field looks empty without a message, and the run submits the URL | yes | Left, as lists of URLs didn't work before either. A single URL works |
| Clicking the dataset that is already selected doesn't count as a choice. After a switch to another history, the field takes the newest dataset there | yes | Left, added to the limits. The select reports nothing in this case |
| An optional input with several missing datasets has no "Nothing selected" entry. The user can choose a dataset and remove it again | yes | The debrief and the PR description say "empties the input" now |

It also found a third small difference in tool forms, now in the debrief: a chosen dataset that lacks the tag of its input is kept.

## Checked without a problem

- **The last fix, in both forms:** several datasets and collections of another history come back complete, also unlinked, mixed with library datasets, after a failed lookup, and after switching forms twice.
- **Run forms, 260 random sequences** of choosing, switching the history, deleting, undeleting, adding, loading more, switching the form and failing lookups. The run had to submit exactly the choice, or be blocked with a message. Two things broke this: the third finding, and an emptied required field, which is blocked without a text.
- **Tool forms, 300 random sequences** compared with `release_26.1`: the same values, selections and options, except for the tag.
- **By reading:** late answers, the validation, the number of requests, large selections, and the browser tests.
