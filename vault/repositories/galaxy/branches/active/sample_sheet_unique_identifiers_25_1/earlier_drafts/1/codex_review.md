# Codex review

Run via gpt-6.2-sol at high effort, on `da469e9d874`. Its command sandbox didn't start, so it read the diff and six source files, and ran nothing. Five findings: four fixed, one not.

## Fixed

- **A pair's given name was lost.** A table of two links and a name was read as three files to pair. Such rows now count as pairs already, unless the third column is a link. The fault is old, and the first review found it too.
- **Queries broke the pairing of files without an extension:** `sample_1?token=a` and `sample_2?token=b` were no longer a pair. The first review's fix caused this. Pairing ignores queries again. Single files such as `get?id=1` still keep theirs in the name.
- **A sheet dropped on the open sheet did nothing,** and **Import** sent the old rows. The fault is old, and the rewrite in 26.2 fixed it there.
- **Pairs pasted in two columns lost words after `R1`:** `sample_R1_L001` and `sample_R2_L001` became `sample`, and now `sample_L001`, as automatic pairing names them. It's still a function of its own, because `guessNameForPair` makes names like `SRR00` from `SRR100` and `SRR200`.

Each has a component test.

## Not fixed

- **The message about repeated names shows links, and rows can share a link.** It also shows the repeated name, which is enough to find the rows.

## Checked in a browser

Codex's reason for the dropped sheet was only half of it. With that fixed, the sheet still showed the old rows, and **Import** would have sent the new ones, because the grid only notices a new list of rows. Both are fixed now. A one-off test in a browser dropped a sheet, saw its rows and imported them.
