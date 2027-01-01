# Performance challenges debrief

Run via Opus 5.6 at low effort.

**The new queries are fast on a large PostgreSQL database.** I changed one thing: the number of updates no longer grows with the number of outputs of the job. They run only when a rerun of a plain workflow step is submitted with "Resume dependencies from this job?", never on page loads or polling.

## Changed

`WorkflowInvocation.replace_datasets` ran three updates for each output of the job. Now it runs one for each of the three tables, whatever the number of outputs. It does nothing for a job without output datasets, such as one that only discovers collection elements.

| Outputs of the job | Statements before | after | Time before | after |
| --- | --- | --- | --- | --- |
| 1 | 6 | 6 | 10 ms | 10 ms |
| 10 | 33 | 6 | 43 ms | 12 ms |
| 20 | 63 | 6 | 76 ms | 11 ms |

The step is two subworkflows deep, so the three other statements look up the invocations around it. The database was on the same machine; with a network in between, each statement saved counts for more.

This is a small gain: most tools have a few outputs. It's worth it because the code isn't longer.

## Measured

PostgreSQL 16 in a container, with made-up data and everything in memory: 300,000 invocations (a fifth of them subworkflow invocations), 6 million steps, 6 million step outputs, 3 million run outputs and 1.5 million run inputs. `EXPLAIN ANALYZE` of each statement, with 1 output before the change and 20 after it:

- **No scan of a whole table.** Every table is read through an index that already exists, so no migration is needed.
- **Each update takes less than 1 ms,** also with 20 outputs.
- **A dataset used as input by many runs** (250,000 rows) isn't a problem: PostgreSQL then starts from the invocations of the run. 0.2 to 0.4 ms.
- **The recursive query** starts from one invocation and only follows its own subworkflows.

Not measured: a cold cache, and real data from a large server.

## Tests

- **New unit test:** `test_replace_datasets_of_invocation` checks that each output gets its own replacement, that an output that isn't replaced stays, and that there are three updates. It fails before the change, with 6 updates instead of 3. It passes on SQLite and PostgreSQL.
- **API tests:** the 6 of this branch pass.

Commit: 427afdabadf, "Replace the datasets of a workflow run with one update per table". To fold into "Link a workflow run to the rerun of a failed job".

## Looked at and left

From reading the code, not measured:

- **Large collections:** a rerun loads all elements of each output collection, and for a mapped-over step all its jobs. That's older than this branch. The branch only does it for every output collection instead of every second one, which is the fix.
- **Mapped-over steps** don't reach the new queries, because their jobs aren't linked to the step directly.
- **Client:** no changes, so no new requests.
