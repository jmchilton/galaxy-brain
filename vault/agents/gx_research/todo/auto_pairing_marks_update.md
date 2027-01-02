# Component - Auto Pairing

Update `vault/research/Component - Auto Pairing.md` against the code. Both `COMMON_FILTERS` (`pairing.ts`, `auto_pairing.py`) now have a fourth entry, `Fs` (`_F`/`_R`), and the note's table, type, detection order and dropdown text list three. Check `guessInitialFilterType()` and its server counterpart again, and add the callers outside the collection builders, such as `getPairNames` in `client/src/composables/upload/collectionElements.ts` (upload form) and what it uses from `pairing.ts`.

## Why

The note conflicts with the code on which filename marks Galaxy knows, which a pairing check depends on.

## Requested by

- vault/repositories/galaxy/branches/active/upload_mismatched_pairs_26_2/brain_research.md: its name check uses `COMMON_FILTERS`.
