Run via gpt-6.2-sol at high effort.

**Codex gave eight findings on the whole branch after the re-scope. Four are fixed, four are left.** It ran read-only and got the sources as text, because its sandbox doesn't start on this host.

Fixed:

- **A switch of the form during a reload.** If the form was loaded again during the lookup, and the user then chose another older dataset, the other form didn't know that dataset and emptied the input. The lookup now repeats for the new model.
- **Tool steps kept the old paging state** after their options were loaded again. After scrolling to the end once, the list didn't load further pages any more. That was so before.
- **An optional input that lost its item didn't block the run.** Now it does, until the user chooses again.
- **Late search answers.** The answer of an older search could stop the loading for the newer one. That was so before.

Left:

- **The "Simple Form" button does nothing if the server prefers the expanded form.** True, and so before. The simple form would first need its checks, which only run if it's preferred.
- **The lookup ignores the input's tag, and the datatype of a hidden dataset in a tool step.** The tag only narrows the list (decided). The other case needs a dataset that is hidden and gets another datatype while the form is open. The server checks it again when the tool runs.
- **A deleted dataset stays in the list until the next reload after another one was chosen.** Choosing it again shows the message and blocks the run.
- **A text option could have the same key as a dataset option.** No select has both.

## Second run, on the landing request formats

Three findings on the [second re-scope](implementation_rescope_debrief_2.md). Two are fixed:

- **An empty list** in a landing request stopped the form from opening.
- **A library dataset for a collection input** could be submitted without a message.

One is wrong: data from a URL given as `url` instead of `location` would break the field. The server turns `url` into `location` before the form gets it.
