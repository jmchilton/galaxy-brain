# Review after the rescope

Run via Opus at medium effort.

Nothing blocking. Three points led to changes:

- **Comments with empty cells behind them** (`## Report⇥⇥⇥`), and comments with Windows line ends under "Whitespace", were cut although they have one column. The script now counts the columns after the split, as the scope evaluation had it.
- **Workflows with Cut 1.0.1** would have been refused through the API. The safe update now starts at 1.0.1.
- **The help** now says that a comment with the delimiter in it is cut too.

Not acted on:

- **Two words for one thing,** "left out" in the setting and "skipped" in the message. The message follows Filter's, and both are clear.
- **The docstring of `version_updates.py`** says that the settings of the listed tools didn't change. That was already untrue for other tools, and belongs in a change of its own.

<details><summary>What the review checked</summary>

- **Default output.** Old and new script give the same output on the test files with all seven delimiters, except for the last line of files without a final line break.
- **Column names with odd input:** `# A`, `##⇥A`, empty names, a single `#`, Windows line ends, no final line break and every delimiter.
- **Interval columns.** The output actions read only the delimiter, the input and the columns, so the setting doesn't affect them (read, not run).
- **Version 1.0.2.** The new XML accepts saved settings without the new one, for workflow steps and API requests. Reruns show the default and the usual note about the version (read, not run).
- **Nothing else in the repository** pins version 1.0.2 of Cut.
- **Tests.** Each new test fails without its change. The upload of the API test does leave the line break off.

</details>
