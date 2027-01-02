Screenshots successfully obtained.

They were made at the final code. Only the two "before" pictures are older, as they show the problem. The first four rows come from Playwright, the last two from Selenium.

| File | Shows |
| --- | --- |
| `before_r1_first.png` | Without the branch: wrong pairs, no warning |
| `upload_list_paired_doubtful.png` | With the branch: "2 of 2 may be wrong", and both pairs are marked |
| `upload_list_paired_sorted.png` | After a click on **Name**: right pairs, no warning |
| `pair_builder_swapped.png`, `pair_builder_right.png` | The builder for a single pair in a workflow's run form, before and after **Swap**. From a script that isn't in the branch |
| `low_window_before.png` | In a window 800 pixels high, the warning left no room for the table that it tells people to sort. Selenium couldn't click **Name** |
| `low_window_after.png` | The table keeps its header and two rows, and the whole list scrolls |

The low window was a real problem, so the branch fixes it.
