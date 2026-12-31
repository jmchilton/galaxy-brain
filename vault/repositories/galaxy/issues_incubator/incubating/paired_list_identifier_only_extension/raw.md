# Paired list builder names a hand-made pair ".fasta"

Found while working on #25633 (branch `issue_25633_paired_names_narrow_26_2`); unrelated to that fix. Agent-written, rough.

## Seen in a browser

`release_26.2`, headless Chromium. Paste two datasets named `thisdoesnotmatch.fasta` and `becausethenamesarentalike.fasta`, select both, Build List of Dataset Pairs, pair them by hand in the builder (link one to the other). The pair's List Identifier cell reads `.fasta`. It shows in the E2E screenshots of `test_build_paired_list_manual_matched` / `test_build_paired_list_columns_fit_grid_width` (`lib/galaxy_test/selenium/test_collection_builders.py`, names in `UNMATCHED_FASTA_NAMES`). "Remove file extensions?" was on (default). If the user doesn't edit the cell, `.fasta` becomes the element identifier in the collection.

## Cause - read from code, NOT run or tested

`client/src/components/Collections/pairing.ts`, `_guessNameForPair`: takes `naiveStartingAndEndingLCS(fwd, rev)`, the common start plus common end of the two names, here `.fasta`. With `willRemoveExtensions` it strips an extension only when `lastDotIndex > 0`, so a result that is nothing but an extension is kept. With `>= 0` the result would be empty; what the code does with an empty result (there is a `_defaultName(fwd, rev)` fallback, `<forward>_and_<reverse>`-like, used when the filtered names are empty) needs checking. `pairing.test.ts` has no case for names with nothing in common but the extension.

## Open

- What should the identifier be: both names joined, the forward name, both with extensions stripped? Design decision.
- Which releases: the code looked the same on older releases but that was not checked branch by branch.
- Whether the same happens with a common prefix of one or two characters (e.g. `a1.fasta`, `ab.fasta` → `a.fasta`→`a`?) - not tried.
