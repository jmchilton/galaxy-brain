# Codex review

Run via gpt-6.2-sol at high effort, in a fresh read-only session, after the first expansion, at `932b608286e`. It had the diff and the main files around it, but couldn't run commands or tests. It reported two problems. Both are real, and neither is changed here.

## Apply Rules on a forward and an unpaired file together

If rules give a single `paired_or_unpaired` collection with both a forward and an unpaired file, the unpaired file is lost without a message. This isn't new: 25.1 also keeps only the forward file. The branch only changes its name in the collection from `forward` to `unpaired`, as in lists.

That result is still wrong. Such a table has to be refused, which is the server check planned for `dev`.

## Negative column numbers

A mapping typed by hand as JSON can name column `-1`. The form doesn't notice, and the click fails. This is the same on 25.1, and the form itself never writes such a number, so it's left alone.
