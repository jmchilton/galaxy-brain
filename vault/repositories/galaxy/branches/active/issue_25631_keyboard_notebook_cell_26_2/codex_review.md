Run via gpt-6-sol at medium effort.

# Codex review

One finding on the expanded branch, before the last history rewrite. It is fixed.

- **The custom tool editor test chose its shortcut from the machine running it, not the browser:** it now uses the existing `platform_modifier_key()`, and so does `paste_tool` in the same file, in a commit of its own.

<details>
<summary>Full review</summary>

**P2, test coverage, `lib/galaxy_test/selenium/test_custom_tools.py:47`: The Monaco test chooses its shortcut from the test host instead of the browser** (confidence: certain)

The UI chooses its hint from the browser's user agent, and Monaco binds the Mac shortcut according to the browser platform. This test instead uses platform.system() to choose both the expected hint and keys. The existing platform_modifier_key() helper already reads the browser platform.

Failure scenario: Run the test on a Linux host against a browser reporting a Mac user agent. The page shows Ctrl+Shift+M, but the test expects Ctrl+M and fails before testing whether Tab can leave the editor.

</details>
