Run via Fable 5.2 (claude-fable-5-2) at unspecified effort.

Polished with no change to the branch: head `1ba08185f4a`, 25 commits on `dev` `f7bed96c7b2`, the same commit that was hardened. The [description](pr_description.md), [titles](pr_titles.md), [tags](pr_tags.md) and [checklist](pr_checklist.md) are new.

```
created /home/ubuntu/projects/repositories/galaxy-brain/vault/repositories/galaxy/branches/active/selenium_activity_bar_tests/differential-review/snapshots/20270101T123000Z-polishing-1ba08185f4a7.json
  polishing @ 1ba08185f4a7 vs origin/dev (merge-base f7bed96c7b2a)
  since 20270101T112626Z-hardening-1ba08185f4a7:
    commits: 25 same, 0 rebased, 0 changed, 0 new, 0 dropped
    hunks:   26 carried, 0 changed, 0 new, 0 dropped
```

## Questions for John

- **The description says what `dev` does in two places the tests step around**: the workflow editor's Options panel closes when an activity is hidden or shown, and a second Reset in one page load does not bring back an activity hidden in between. Both are under "What the tests leave alone", stated as current behavior with no issue link, and the description says twice that no bug is fixed. The dropped-dataset bug is only "dropping something onto the bar" in the list of drags not tested. Is that the right amount to say while the three issues are unfiled, or should the two sentences go?
- **Masthead cases that need server configuration** (a custom `logo_url`, registration off, `single_user`) are left out. The scope evaluation suggests one integration class for them. Worth a branch later?

## Steps

1. **CI** (Sonnet, low effort, `CHECK_CI.md`): unrelated only. Selenium [53131774023](https://github.com/jmchilton/galaxy/actions/runs/53131774023), Playwright [53131777537](https://github.com/jmchilton/galaxy/actions/runs/53131777537) and Integration Selenium 53131777587 are green on the head. The two macOS startup jobs never got a runner, and Build docs was still running.
2. **Checklist** (Opus 5.6, high effort): `GENERAL.md` only; all six items pass. The workflow checklist was not used: one test opens the workflow editor, but only to look at its Activity Bar.
3. **Description** written, with three screenshots. None shows a local path; the ones of the start page were avoided because its stock text names `static/welcome.html`.
4. **Strengthening** (Opus 5.6, high effort): "nothing to add" for the branch. It found 16 wording errors or overstatements in my first draft, all corrected: a count that read as twenty tests, a wrong test name, "three existing tests" where four change, `masthead.username` described as unused when `test_logout` used it, and several table rows that claimed more than the test asserts. It also found four bold-italic sentences; there are now three.
5. **Static checks**: ruff, black and isort clean on the changed Python; mypy reports only untyped test functions on lines the branch adds.
6. **Titles and tags** written. Nothing was pushed, so no new CI run was needed.

## Inert attributes, confirmed

The client diff is six uses of two attributes on three components, and one template comment:

- `ActivitySettings.vue`: `data-activity-id` on each row, `data-description` on the hide button, the show button and the no-matches message.
- `ActivityBarHeader.vue`: `data-description` on the header badge while a panel is open.
- `ActivityBar.vue`: `data-activity-id` on `FlexPanel`, which has one root element and does not turn off attribute inheritance, so it lands on the panel's root.

Nothing under `client/src` reads either value except `navigation.yml`; no style, script or stock tour selects on them. The only Python reader is `activity_bar_more_listed_ids`. The record said two components; it is three, and `index.md` is corrected.

## Left as it is

- **A possible race, not reproduced.** The checklist reviewer noted that `sync()` in `activityStore.ts` does not count the More panel as a known side panel, so a sync that lands just after More opens would swap it for Upload. Commit `02edcd39822` removed a wait for the Tools activity from the upload collection tests, saying `activity_bar_open_more` retries the click. I read both: the removed wait was on an item that the default bar renders before the sync as well, so it did not close the window either, and the More button the helper waits for is only rendered once the user is known. So the branch is no weaker than `dev` here, and the tests pass on both backends. The commit message claims a little more than the helper guarantees. Closing the window properly needs the readiness marker the hardening reviews already declined as a product change.
- **Three waits don't say what the page had instead** (`wait_for_path` and the current URL, the width waits, the More panel search waits). The checklist passes them; improving the messages would cost a CI round on both backends for no change in what is tested.
- `test_upload_activity_collection.py:41` has an older comment that says the Upload activity is clicked "in settings". Not from this branch.
