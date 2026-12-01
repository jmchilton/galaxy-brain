Profile: generic_risk_assessment · Model: Claude Opus 5.5 · Effort: low · Reviewed commit: `4f8cfa0c5f001683deaccf9ed5577b2a93f19c6f`

Mostly a two-way door; the only lasting commitment is the new public `output_collection_retries` app.yml option (name, 2-second fixed wait, and "0 disables" semantics), which deployers may start setting and which shares a name with Galaxy's destination parameter while meaning something different.

<details><summary>Risk Details</summary>

- Behavior change: a missing output in server-side postprocess no longer goes through the `postprocess_action_*` backoff retries; it fails after at most `output_collection_retries` short NFS re-checks. Sites that relied (knowingly or not) on the long backoff to ride out slow NFS attribute caches could now see outputs marked not produced.
- After one miss in a directory, later misses in the same directory fail immediately (`_revalidated_directories`). If NFS visibility is per-file rather than per-directory on some setups, a second late output gets no wait.
- Waits are skipped when the tool's recorded return code is a non-zero `int`; `return_code` is typed `int | bytes | str`, so a non-int code just falls back to waiting (safe, but slower).
- Client side (`staging/down.py`): an exact output name missing from the working-directory listing is now attempted instead of skipped. That turns a former silent skip into a collection attempt that can raise after its retries; globs keep the old exactly-one-match rule.
- `retry_missing_source` moved from `JobClient` into `pulsar.client.util`; any external code calling the private method breaks (unlikely).
- Config naming overlap with Galaxy's destination param of the same name is documented but is an easy source of operator confusion and hard to rename later.
- All changes are code/config only; no data migrations or destructive operations. Rollback is a revert.

</details>

<details><summary>Risk Review Advice</summary>

Reviewers should confirm the maintainers accept dropping backoff retries for missing outputs, and that the default 3 x 2s wait (once per directory) is enough for the NFS setups Pulsar supports, since that is the main user-visible behavior change. Settle the option name now if the overlap with Galaxy's parameter is a concern.

Also check the `down.py` change: confirm that attempting an exact name absent from the listing can't fail jobs that previously succeeded by falling back to the tool's regular output path.

</details>
