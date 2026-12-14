---
upstream_base_branch: release_25.1
pr: 25112
---
# harden_url_abstractions_25.1

- [Open PR](https://github.com/galaxyproject/galaxy/compare/release_25.1...jmchilton:galaxy:harden_url_abstractions_25.1?expand=1)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/harden_url_abstractions_25.1)

## Status

Status: mvdbeek review 1 applied 2026-11-09 ([response](review_mvdbeek_response.md)), P3-3 deferred to dev. Rebased 2026-11-21 cleanly. Base: `release_25.1` (`4316066dea0`), head `2901959623f`. Worktree: `~/projects/worktrees/galaxy/branch/harden_url_abstractions_25.1`. Alt: `harden_url_abstractions_25.1_alt_original_scope` ([alts/original_scope.md](alts/original_scope.md)).

PR #25112 ("[25.1] Check every redirect hop of server-side URL fetches") opened 2026-11-25 and closed unmerged by John the same day, to avoid conflicting with others' security patch backports. Fork CI green on `2901959623f` (CWL conformance skipped), checked 2026-11-22.

## Scope

Part of [URL Abstraction Hardening](../../../../../projects/url_abstraction_hardening/index.md). `validate_non_local` reads the scheme and host the way Galaxy's HTTP clients do, and the http file source, TRS proxy, remote ZIP source and DRS lookups check each redirect hop with it before following it.

## Rebase 2026-11-06

Onto `release_25.1` `7650883076c`, which added the TRS bounded timeout and error handling (`e93f3b56572`, `272d9957804`). `TrsServer._get` keeps them inside the session factory. `test_slow_server_reported_as_timeout` now allowlists `127.0.0.1` because `ValidatingSession` blocks local user URLs. `test_trs_proxy.py` + `test/unit/files`: 185 passed, 17 skipped.

DRS servers on non-public addresses now need a `fetch_url_allowlist` entry; include this in the release note.

## Overlap check 2026-12-14

Still needed: nothing on `release_25.1` (tip as of 2026-12-12) checks redirect hops or adds `ValidatingSession`. Since this branch's base, the only upstream changes to its `lib/` files are unrelated: the Nov 25 patch backports (#25318 and its forward merges: display apps, request-time file source options, emailed links, PDF export), a `validate_non_local` error-message typo fix. A test merge conflicts only on the `galaxy.files.models` import in `test/unit/files/test_http.py`. `dev` has its own per-hop helper (`get_checking_every_redirect` in `uris.py`, from the DSpace source), but `http`, `remotezip` and TRS still don't use it there.
