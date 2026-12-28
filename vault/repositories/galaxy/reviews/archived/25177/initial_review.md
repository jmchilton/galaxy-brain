# Initial review: galaxyproject/galaxy#25177

- Profile: default (`_shared/reviewers/default.md`)
- Model: Claude Opus 5.5, effort: low (subagent default; coordinator did not pass one)
- Reviewed commit: `915d7ef6265e40a8a0d21d2eba16093f519b6e0c`
- PR: "Leave URL userinfo out of the fetch errors Galaxy writes" (itisAliRH, base `dev`)

## Verdict

Small, focused, well tested; the new helper is correct for the cases it targets and the PR's own tests pass (99 passed across the touched unit modules, run with another worktree's venv against this worktree's `lib`). One sibling path inside the PR's stated scope still writes the full URL, userinfo included, into the dataset's error message (reproduced). Deferred-dataset materialization is a second sibling fetch site that is not covered. The rest is cleanup.

Scope respected: stored `source_uri`, `request_json`, exports, and redirected or normalized URL forms in third-party text are excluded on purpose in the PR body and are not raised here.

## Findings

### P2 1: "Could not find handler for URI" still writes the URL with userinfo into the fetch error

In `_has_src_to_path` (`lib/galaxy/tools/data_fetch.py:687`), `file_sources.get_file_source_path(url)` runs **before** the new `try`/`except` that formats `Failed to fetch url: ...`. `ConfiguredFileSources.get_file_source_path` (`lib/galaxy/files/__init__.py:238-241`) raises `RequestParameterInvalidException(f"Could not find handler for URI [{uri}]")` with the raw URI. `_resolve_item_capture_error` writes `str(e)` as the element's `error_message`, which ends up in the dataset info: the leak the PR sets out to close.

This is reachable through the API: `_fetch_util.validate_and_normalize_targets` accepts `ftps://`, but no stock file source matches it (the stock `http` source's `url_regex` is `^https?://|^ftp://`). Reproduced on the PR head with the `test_data_fetch.py` harness:

```
request: {"src": "url", "url": "ftps://user:secret@example.org/a.bed"}
error_message: Could not find handler for URI [ftps://user:secret@example.org/a.bed]
```

Suggested fix: apply `url_without_userinfo` in the two Galaxy-formatted messages in `get_file_source_path`, and in `uris.stream_url_to_file`'s `Could not find a matching handler for: {url}` (`lib/galaxy/files/uris.py:109`). That fixes the message at its source for every caller, including P2 2. Moving the `get_file_source_path` call inside the existing `try` would also work, but only for this one call site. Add a `test_data_fetch.py` case next to the new `test_hdas_url_error_shows_url_without_userinfo`, using an `ftps://user:secret@...` URL.

### P2 2: deferred-dataset materialization writes the same fetch error, userinfo included, into HDA info

`DatasetInstanceMaterializer.ensure_materialized` (`lib/galaxy/model/deferred.py:293-297`) sets `materialized_dataset_instance.info = f"Failed to materialize deferred dataset with exception: {exception_materializing}"` and calls `log.error` on it. The exception comes from `stream_url_to_file(source_uri, ...)` (`deferred.py:378`), the same call and the same requests `HTTPError` text (`... for url: <url with userinfo>`) that the PR now cleans in `data_fetch` and `upload.py`. Deferred datasets come from the same fetch API (`deferred: true`), so a user who defers the URL instead of fetching it right away still gets the credentials written into the dataset info.

This leaves `source_uri` stored as is, which the PR keeps on purpose. Only the message changes. Apply the same `str(e).replace(url, url_without_userinfo(url))` treatment (see P3 1 for a shared helper) when formatting `error_msg`. Optional if the author considers deferred materialization out of scope, but it is the third call site of the same fetch and writes to the same `info` field.

### P3 1: the "clean the reason, show the clean URL" logic is duplicated, so share one helper

`data_fetch._has_src_to_path` and `upload.fetch_problem` each repeat the same three steps: `shown_url = url_without_userinfo(url)`, `reason = str(e).replace(url, shown_url)`, and the same comment. P2 2 would add a third copy. The legacy upload tool already imports from `galaxy.util`, so a second small helper there, e.g. `text_without_url_userinfo(text: str, url: str) -> str` (or a single function returning `(shown_url, reason)`), would give one place that owns the "requests quotes the URL" comment and keep the call sites at one line each.

### P3 2: new `url_without_userinfo` sits right under the existing `mask_password_from_url` without relating to it

`galaxy.util.mask_password_from_url` (used by `queue_worker` for the AMQP URL) already handles credentials in URLs: it masks the password to `********` and keeps the username. The new helper drops all userinfo, including token-only `token@` userinfo, which `mask_password_from_url` leaves alone. It also works on malformed URLs where `urlsplit` would be fragile. A new function is justified, but reviewers and future callers will wonder which one to use. Either say in the docstring when to prefer each (connection strings vs. user-supplied fetch URLs), or consider whether `mask_password_from_url` should be built on the new regex. Optional.

### P3 3: the legacy upload tool test fakes the requests error instead of using the real HTTP fixture

`test_legacy_upload_tool.py` monkeypatches `sniff.stream_url_to_file` to raise a hand-written `OSError("404 Client Error: Not Found for url: {path}")`. So it only shows that `fetch_problem` replaces a string the test itself put there. It doesn't show that the real requests `HTTPError` text gets cleaned. `test_data_fetch.py` already does this against the `test_http_server` fixture. Using the same fixture here (a real 404 from a `user:secret@` URL) would test real behavior at no extra cost and drop the `get_file_sources` monkeypatch. Optional.

## Notes (not findings)

- Imports: all at module top. Typing on the new helper and `fetch_problem` is fine.
- The `url_without_userinfo` change in `validate_non_local`'s first `Could not verify url` (empty `netloc`, `uris.py:269`) is a no-op: a URL with no netloc cannot carry userinfo there. It's harmless and kept for consistency.
- The regex (`^([^:/?#]*://)[^/?#]*@`) matches urllib's last-`@`-in-authority rule. It correctly leaves `@` in paths and queries alone. A password containing an unencoded `/` won't be stripped, but such a URL is malformed anyway.
- The new parametrized `test_url_without_userinfo` duplicates the helper's doctests. That matches the doctest style already in `galaxy/util/__init__.py`, so it isn't flagged.
