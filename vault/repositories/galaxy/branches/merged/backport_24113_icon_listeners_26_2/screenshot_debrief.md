# Screenshot debrief

Taken by the coordinator with headless Chromium against this worktree's own Galaxy and Vite, not by a subagent: the browser run was already set up for the swap check. The first round's screenshots are in `earlier_drafts/1/screenshots/`.

| File | Shows |
|---|---|
| `swapfix_after_swap.png` | The pair row after Swap, at `9f094a12b7c` |
| `swapfix_after_swap_then_unpair.png` | Two unpaired rows after Swap then Unpair |
| `swapfix_after_swap_then_remove.png` | Empty grid after Swap then Remove |
| `collection_builder_paired_list_swapped.png` | The screenshot `test_build_paired_list_swapped` takes after Swap, at `7865c5175d8` |

At the test's window size the dataset names in the pair cell are cut off, so the pictures show the row and its buttons but not which dataset is forward. The row text was read from the page instead:

- Before Swap: `FORWARD 1: thisdoesnotmatch.fasta REVERSE 2: becausethenamesarentalike.fasta`
- After Swap: `FORWARD 2: becausethenamesarentalike.fasta REVERSE 1: thisdoesnotmatch.fasta`
- After Swap then Unpair: two `UNPAIRED` rows, hid 2 then hid 1
- After Swap then Remove: no rows
