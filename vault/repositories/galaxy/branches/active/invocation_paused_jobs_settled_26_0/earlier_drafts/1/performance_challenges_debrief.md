Run via Opus 5.6 at low effort.

# Performance challenges

Nothing to fix, and no code changed. An open page with only paused jobs left now sends about a third as many requests for job states. The **Debug** tab's new refreshes are small, and the larger one only happens when job states change.

**Changed after this review:** the Debug tab now stays open while resumed jobs run, so its subworkflow requests can come every 3 seconds instead of every 10, if job states change that often. To limit them, it leaves out subworkflows whose jobs are all done. I didn't measure that version.

## Requests while only paused jobs are left

I left the **Overview** tab open for a minute on a run with one failed and one paused job:

| | `jobs_summary` | `step_jobs_summary` | Together |
| --- | --- | --- | --- |
| Parent branch | 14 | 14 | 28 |
| This branch | 5 | 5 | 10 |

The most either version can send is 40 and 12 a minute. The parent's run was further below its limit, probably because the machine was busy. Each response is 110 to 170 bytes here. The history panel's own polling, about 20 requests a minute, is separate and hasn't changed.

Before this branch, the page sent these requests every 3 seconds for as long as it was open, because paused jobs don't finish by themselves.

## Debug tab: requests when job states change

The tab sends one `jobs_summary` request per subworkflow step when it opens, as on the parent branch. Now it also does so when a poll finds that the run's job states have changed.

I tried it with 20 subworkflow steps, each with a failed and a paused job:

- **Nothing changes:** each poll sends its usual 2 requests, and none for the subworkflows.
- **One paused job is deleted:** the next poll sends 20 more requests, all done within about a second. The job wasn't in a subworkflow, so none of the 20 was needed, but the page can't tell.

This can happen at most once per poll, so every 10 seconds, and only if the jobs changed. If jobs are running again when the page polls, or the run is being cancelled, the tab closes and sends nothing until it opens again. The [parent branch's debrief](../invocation_failed_jobs_text_26_0/performance_challenges_debrief.md) measured about 90 bytes and 4 database queries per request.

## Debug tab: reloading the steps on each poll

The tab now works out its steps' states again on every poll, even when nothing changed. This sends no requests for tool steps. Processor time per poll, with 10 failed steps listed:

| Steps | Without the reload | With it |
| --- | --- | --- |
| 100 | 9 ms | 13 ms |
| 300 | 43 ms | 62 ms |

That is about 20 ms more every 10 seconds on a 300-step workflow. Most of the time goes to finding the failed steps, which the parent's code does too when it gets new job states.

These are medians of 31 polls in a throwaway unit test (removed), with Vue's development build in Node and the listed steps stubbed out. An earlier round that included 1,000 steps took 0.6 to 1 second per poll with either version. The machine was busy and the numbers varied too much to compare the two.

## Possible, not recommended

- **One request for all subworkflows:** the server has no endpoint for that. Adding one is too much for a release branch, to save a few small requests.
- **Skipping the reload when nothing changed:** it would save the 20 ms, but needs another comparison of the job states.
- **Order of the states:** the tab compares the job states as JSON text, so the same states in another order would count as a change. I didn't see that happen. The development server uses SQLite, and I didn't test PostgreSQL. At worst it would add one request per subworkflow step to a poll.

## Not measured

- The browser's time to draw a large **Debug** tab. My try with 100 failed and paused steps timed out while the machine was overloaded, and I didn't repeat it.
- Database queries. This branch changes no server code.
