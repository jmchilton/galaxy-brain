# Screenshot debrief

**Screenshots successfully obtained.** They come from a script, not from a test, on a server running `a65a59f3dad`. The branch changes no client code, so it has no browser test.

The table is `#KEY⇥a⇥b`, `G1⇥1⇥2`, `G2⇥3⇥4`, cut to `c1,c3`.

| File | Shows |
| --- | --- |
| `screenshots/message.png` | The expanded output with the default: two lines, and "Skipped 1 line(s) starting with #" |
| `screenshots/names_kept.png` | The output with "Cut them, and keep the # at the start of the line": `#KEY⇥b` is there, and no message |
| `screenshots/setting.png` | The setting with its three choices |

- **All three look right.** Each choice fits on one line, and the new sentences of the help are shown as a list, as intended.
- **The message is also on the page after the run,** with the output and under "Tool Standard Output", so users needn't open the history to see it.
- **The client was built from another branch,** on 2026-12-27. Cut has no client code of its own.
- **An older workflow was run too,** saved with Cut 1.0.2 and without the setting. It ran with 1.0.3 and no warning, and left the line out.
