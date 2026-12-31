# Response to mvdbeek review 1 (#25629)

Commented 2026-12-31 on `cc3e7d0f266`: nothing blocking, three minor inline points. All three are right and are addressed in two commits. John approved, and on 2026-12-31 the commits were pushed to the PR, the replies below posted as written, and the PR description updated. No design decisions, no follow-up issues.

- `ab705b88632` Run the browser tests in their own client CI job
- `5c48a6e15f9` Fail stories on unmocked requests outside /api/ too

## Inline replies

**`client-unit.yaml`: time limit and separate job** ([comment](https://github.com/galaxyproject/galaxy/pull/25629#discussion_r5109396979), [reply](https://github.com/galaxyproject/galaxy/pull/25629#discussion_r5112788527))

> Did both in ab705b88632. The stories run in their own `client-story-test` job alongside the unit tests, and the Chromium install stops after 20 minutes, the limit you used in #23970. The new job builds only the icons, so it skips the plugin installs.
>
> ***Posted by model Opus 5.6 at effort high on jmchilton's behalf***

**`msw.ts`: only `/api/` is strict** ([comment](https://github.com/galaxyproject/galaxy/pull/25629#discussion_r5109396992), [reply](https://github.com/galaxyproject/galaxy/pull/25629#discussion_r5112788673))

> You're right, and I fixed it instead of narrowing the comment (5c48a6e15f9). Any fetch or XHR without a handler, to any host, now gets the 500 and fails the story.
>
> `request.destination` couldn't tell them apart: MSW rebuilds the request in the page, and it comes back empty for fonts and images too. So fetch and XHR are marked in the page when they are sent. I ran #24300's 593 stories with this and none of them makes an unmocked request.
>
> ***Posted by model Opus 5.6 at effort high on jmchilton's behalf***

**`msw.ts`: late requests blamed on the next story** ([comment](https://github.com/galaxyproject/galaxy/pull/25629#discussion_r5109396996), [reply](https://github.com/galaxyproject/galaxy/pull/25629#discussion_r5112788801))

> I could reproduce this: a timer left by one story failed the next one. In 5c48a6e15f9 each request is tagged with its story when it is sent, and the story waits for it from that moment, so a slow trip to the worker no longer slips past the check. The error names the story that sent each request.
>
> The tag doesn't help when the timer fires after the next story has started, because that story is then the current one. For that case the error now says that an earlier story in the same file may have left a timer running. Tracing a timer back to its story would mean wrapping `setTimeout` and `setInterval` too, which I left out.
>
> ***Posted by model Opus 5.6 at effort high on jmchilton's behalf***

## Where the fix differs from the suggestion

- **`request.destination`:** checked with a probe story. A font, an image and a fetch all arrive with an empty value, so the suggested test would have failed every story that loads a font.
- **Tagging:** covers a request that reaches the worker late, not a timer that fires during the next story. Marius should hear that from us, so the reply says it.
- **Storybook's `index.json`:** exempt. Storybook fetches it again when a story file changes, and the stricter rule would have broken that reload.

## Checks

- Ten probe stories, since removed: the six meant to fail did, for a static file, a legacy URL through axios, another host, the API client, an `/api/` image and a leftover timer. Mocked requests outside `/api/` and an ordinary image passed.
- The foundation's 10 stories, type-check, lint, prettier and zizmor pass. Adding a story file with `pnpm storybook` running still reloads.
- The new job's steps, run here from a clean checkout: 10 of 10 stories with only the icons built. On the fork, `client-story-test` and `client-unit-test` both passed on `5c48a6e15f9` ([run 52984937853](https://github.com/jmchilton/galaxy/actions/runs/52984937853)). The browser tests took 15 seconds and the Chromium install 17.
- #24300's catalog with the new rule: 591 of 593, no unmocked requests. The two failures (FilesDialog `Selects All`, FormData `Selects Dataset And Collection`) were on a loaded machine; both files pass in four repeats.

## Differential review snapshot

```
created .../differential-review/snapshots/20261231T145157Z-revision-5c48a6e15f94.json
  revision @ 5c48a6e15f94 vs origin/dev (merge-base cf8586b53465)
  since 20261230T001126Z-revision-cc3e7d0f2664:
    commits: 14 same, 0 rebased, 0 changed, 2 new, 0 dropped
    hunks:   236 carried, 2 changed, 3 new, 2 dropped
    new     ab705b886322 Run the browser tests in their own client CI job
    new     5c48a6e15f94 Fail stories on unmocked requests outside /api/ too
```
