# run_form_keeps_chosen_dataset_26_1_alt_original_scope

`2d3a965fc26`: the branch as hardened before the scope was expanded, squashed to four commits. The run form keeps a chosen item when its history changes, in both forms, in tool steps, and for landing requests and reruns.

It differs from the parent in what it leaves out:

- **Switching forms.** Going from the simple to the expanded form, or back, starts the other form on its first options or on the requested items, not on what the user has chosen (#11136).
- **Search and scrolling.** They also offer collections of the wrong type and with failed elements. The lookup then refuses them at the next change of the history.

Choose it if the fix should be as small as possible for the release branch.
