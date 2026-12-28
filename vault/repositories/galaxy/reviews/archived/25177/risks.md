Profile gx_risk_assessment, Claude Opus 5.5, effort low, reviewed commit 915d7ef6265e40a8a0d21d2eba16093f519b6e0c.

Risks are minimal. This change doesn't lock Galaxy into choices that are hard to change (a two-way door). It only rewrites error and log message text, and stored `source_uri`, `request_json` and exports stay unchanged.

<details><summary>Risk Details</summary>

- Adds `url_without_userinfo` as a new public `galaxy.util` helper next to the existing `mask_password_from_url`. Two similar helpers make a small API surface that is cheap to consolidate later.
- `tools/data_source/upload.py` runs in the job environment. It already imports `is_url`, `unicodify` and others from `galaxy.util`, so the new import adds no new dependency. Jobs whose environment has an older `galaxy.util` without the helper would fail on import, but that is the usual case for any upload.py change.
- Redaction in the reason string uses exact `str.replace(url, ...)`. If the exception quotes a normalized or percent-encoded form of the URL, the userinfo stays in the message. The result is no worse than today.
- Error message text changes for anything that matches on the old messages, such as tests or admin log scraping. This is low impact.

</details>

<details><summary>Risk Review Advice</summary>

Check that the regex keeps the authority from spanning into the path, query or fragment, and that it removes userinfo up to the last `@`. The unit tests cover both cases. Also confirm that the 255-character HDA info truncation still keeps the reason first.

</details>
