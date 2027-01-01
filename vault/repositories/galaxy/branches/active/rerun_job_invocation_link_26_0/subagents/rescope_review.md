# Normal review of the expansion

Run via Opus at high effort, read-only, on `798cb2afc42`.

It found one serious problem, which the browser test had found too: in an open history, the failed dataset stayed on top of the new one. That and four of the smaller findings are fixed.

**Acted on**

- **The history panel showed the failed dataset.** The panel groups items with the same number and put the oldest one on top, as the original of a converted dataset. The visible one is on top now, and the items below it are updated too. Its own commit, with unit tests.
- **A collection could keep some failed elements,** if the rerun had another input collection. The run's collection now gets exactly the elements of the rerun.
- **A failed collection that the rerun doesn't make** looked like an output of the rerun. It stays with the failed job now.
- **A rerun in another history** hid the failed dataset, and the new collection. Both stay visible now.
- **Tests:** the owner check is also tested for anonymous users, and two checks no longer depend on order or timing.

**Acted on later,** after the [scope evaluation](../scope_evaluation.md) asked for them too

- **A failed mapped-over job without outputs** wasn't offered the option.
- **An additional output of a mapped-over job's rerun** was hidden and in no collection.

**Not acted on**

- **Outputs that the rerun doesn't make** are hidden without a replacement. Older behavior.
