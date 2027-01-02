# Codex review

Run via gpt-6.2-sol at high effort, on `56bdc70b071`, after the scope was expanded. The earlier review is in [`earlier_drafts/1`](earlier_drafts/1/codex_review.md). Codex got the diff and the surrounding files as text, because its shell doesn't work on this machine.

Two of five findings led to changes.

## Fixed

- **Choosing local files one after the other adds the earlier ones again under Selenium.** The form didn't reset its file input, so the new browser test would have failed there. It now does, with the same lines as on 26.2. Own commit. Users also gain: a file can be chosen again right after it was removed.
- **The preview told users to change names that can't be changed.** The names of library datasets are fixed. The text now only says that the files get a number.

## Not changed

- **Extensions with two parts that aren't compression**, such as `sample.source.py`, get the number in the middle: `sample.source_1.py`. Only this rare datatype is affected, only when the datatype is left on automatic and the link is deferred, and the user can change the name.
- **Names of almost 255 characters** can become too long with a number. The import then fails with an error. Before, a file was lost silently.
- **`processDirectBatch` doesn't number names.** Nothing but its own test calls it.
