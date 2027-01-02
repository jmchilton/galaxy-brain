Run via gpt-6.2-sol (Codex CLI), effort high. Checked and summarized by Claude Opus 5.6.

# Codex review after the scope was expanded

Codex read the diff of `e7f2b6a8c00` and the files around it. It ran no tests, because its shell doesn't work on this machine. It had six findings. Five were acted on.

| Finding | Result |
| --- | --- |
| Rename a starred output, then star its copy: the typed label is lost | **Fixed.** The label goes along with the star. Tested. |
| From a notebook: if the original is deleted and its copy is used, the star is on the deleted one, where it can't be removed | **Fixed.** A copy that isn't deleted comes first. Tested. |
| From a notebook: an output can be starred while its step is unchecked. Checking the step then gave two equal labels and blocked the form | **Fixed.** The label is numbered when the step is checked. Tested. |
| A label cut just after a space isn't seen as equal to another | **Fixed** by normalizing once. Tested in `labels.test.ts`. |
| The browser test repeats `rename_modal_rename` | **Fixed.** It uses it now. |
| Python counts the control character U+0085 as a space, JavaScript doesn't | **Not changed.** The server already cleans the labels it suggests, so a user would have to type this character. The check is older than this branch. |

The first two are about the rule that an output and its copy have one star. The expansion had added it, so they were new on this branch.
