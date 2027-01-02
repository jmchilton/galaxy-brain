# Polish E2E tests

The three browser tests need no changes, and nothing in the code suggests that they behave differently with Selenium.

Run via opus. Recommendations only, on `589f02d874a`; nothing was changed or run. The earlier pass is in [`earlier_drafts/1`](earlier_drafts/1/polish_e2e_tests_debrief.md).

## The new parts

- **`left_empty` is right as a sibling selector.** It resolves to `[data-label="results"] ~ .ui-form-left-empty`, plain CSS that both drivers support. The note and the element with `data-label` have the same parent in both forms, so the DOM needs no new attribute.
- **The checks that the note is gone can fail.** The simple form test first waits until both tables show the note, so a wrong selector wouldn't pass. The check on `reads` doesn't wait, but it runs after the input shows its dataset, and the note can't be there then.
- **The reads work like the genome did.** They are uploaded last, so a form that offers them offers both tables too.

## Selenium

| Possible difference | Why it is fine |
| --- | --- |
| The expanded form scrolls smoothly to the error after **Run**, and Selenium doesn't wait for that | The helper that chooses a dataset first jumps to the input, which should end the smooth scroll |
| Inputs move up when the note disappears | Selenium works out the position when it clicks |
| The form reloads when the history changes | The reload updates the options and keeps what was chosen |
| Text of an input | Both drivers return the visible text without outer spaces |

If the Selenium run does fail, look first at the first choice after **Run** in the expanded form test. It is the only click that can meet a moving page.

## Checked

No CSS selectors and no fixed sleeps in the tests, shared checks are in helpers, and each test takes screenshots.
