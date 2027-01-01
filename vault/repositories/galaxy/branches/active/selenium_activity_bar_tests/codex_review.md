Run via gpt-6.2-sol at high effort.

Codex raised seven findings on the twice-expanded branch (head `fc4027038cc`); four were fixed, one was already how the suite works, and two were declined.

Codex could not start its sandbox and read the pushed branch, which was the same commit. Its [first round](earlier_drafts/2/codex_review.md) was on the branch before the second expansion.

## Not acted on

- **The logged-out masthead test needs a Register button, so it fails on a server with registration off.** Left as it is. The existing `test_registration_from_masthead` clicks the same button with no guard, and the suite has no convention for servers without registration.
- **The logo test assumes the logo links to the root.** Declined: a non-default `logo_url` is a config-dependent case, which this branch leaves to integration tests.
- **The bar can be used before the user's saved state loads.** Declined again, as in the first round: closing it needs a readiness marker driven by the store, which is more than an inert attribute. The wait is now one shared helper, `home_and_wait_for_user`, so a marker would have one place to go.

## Details

| Finding | Verdict | What was done |
| --- | --- | --- |
| Masthead test requires public registration | True of the whole suite | Not acted on, above |
| History Graphs test creates histories without the new-history guard | Confirmed: `requires_new_history` is the convention | Decorator added. Tests that register users are already skipped through `register()` |
| Logo test assumes the default `logo_url` | Confirmed, config-dependent | Declined, above |
| More panel search test captures the list before the user-defined-tools row can arrive | Confirmed: `ActivitySettings.vue` adds the row when an asynchronous permission check resolves | After clearing, the test waits for the captured ids to be listed again in order and tolerates additions |
| Home helpers can return before user state loads | Plausible, not reproduced | Declined, above; the duplicate helper is gone |
| `hide_panels` and `hide_masthead` are only tested together | Confirmed | The test loads each parameter alone as well; each was shown to fail under its own mutation |
| History Graphs test misses a highlighted current history | Confirmed | The test asserts no card at all is marked before one is picked; shown to fail under a mutation |
