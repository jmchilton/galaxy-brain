Run via claude-opus-5-6 at high effort.

- [x] What does the user see when it fails? The developer sees the failing assertion, console messages or axe violations in the terminal and the CI log; unmocked API requests are logged even when the play itself fails.
- [x] Is the diff free of unrelated or stale generated changes? Yes!
- [x] Are unit tests not just testing the literal implementation? Yes.
- [x] Are baseline tests in their own leading commits (if applicable)? Yes, the ten commits before Storybook only change existing tests, their support code and the README.
- [x] Are the comments free of excess archeology? Yes.
- [x] If comments contain some description of previous implementation, bugs, etc.. - what purpose do they serve? One README line mentions ids left over from Jest, because several tests still have a `vi.mock("app")` that mocks nothing.
