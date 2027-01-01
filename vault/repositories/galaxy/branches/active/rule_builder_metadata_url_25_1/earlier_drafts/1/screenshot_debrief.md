Screenshots not relevant for this change.

Run via opus at default effort.

The fix only changes one select in the rule builder, and only when the builder was opened with remote files. The existing browser tests open the rule builder with pasted text, datasets or collections, never with remote files, so none of their screenshots change. A new browser test just for a picture isn't worth it; the Jest test already checks the entry's label and the column it adds.
