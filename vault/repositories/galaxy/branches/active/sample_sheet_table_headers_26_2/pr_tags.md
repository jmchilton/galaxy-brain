- `kind/bug`: Galaxy stored swapped or incomplete values without a message.
- `area/dataset-collections`: sample sheets are collections, and the change is in how they are made from a table.
- `area/UI-UX`: the form has new messages and a new help text.

`area/rules` would also be possible, because the rule-based import reads some text files differently. That isn't the aim of the change, so I left it out. Galaxy's bot would also add `area/database`, because the parser is in `lib/galaxy/model`, and two labels for the tests. None of them is what the change is about.
