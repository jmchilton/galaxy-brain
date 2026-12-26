Run via claude-opus-5-6 at high effort.

## General

- [x] What does the user see when it fails? A 400 naming the input, such as `parameter: an integer is required, got 'abc'`, which the run form shows as "Workflow submission failed: …"; no history or invocation is created.
  <details>

  `err_msg` starts with the input's label, or its position if it has none:

  - Wrong type: `parameter: a string is required, got 5` (or `an integer`, `a float`, `a boolean`)
  - Color: `parameter: a color in the format #RRGGBB or a color name is required`
  - Restrictions: `parameter: an invalid option ('c') was selected (valid options: …)`
  - Dataset for a collection input: `input1: a dataset collection is required but a dataset was supplied`
  - Collection type: `input1: collection type 'paired' cannot be used for an input of collection type 'list'`
  - Deleted input: `input1: the selected dataset has been deleted` or `input2: the selected dataset collection has been deleted`

  A bad `landing_uuid`:

  - Unknown (404): `Workflow landing request … not found`
  - Unclaimed (409): `Private request must be claimed before use`
  - Claimed by someone else (403): `You don't have proper permissions to perform the requested operation`

  Not every rejection names the input. An invalid step parameter still says only `Error computing workflow step runtime state`, as on `dev`.

  The same requests, each asking for a new history, were sent to servers running `dev` and this branch. Every request this branch rejected left no history and no invocation. On `dev`, each left a history, or two for a batch of two.

  </details>
- [x] Is the diff free of unrelated or stale generated changes? Yes!
- [x] Are unit tests not just testing the literal implementation? Yes, they check behavior.
  <details>

  The API tests assert the status, usually the message, and in most rejection cases that no invocation or no history exists. The Python unit tests check the saved, exported and output collection type of an untyped input, and the outputs the editor is given for a step mapped over one.

  No test checks that a collection input newly inserted in the editor still starts as `list`.

  </details>
- [x] Are baseline tests in their own leading commits (if applicable)? Yes.
  <details>

  The first commit only adds tests: 5 tests, 8 cases. No later commit changes them. They cover convertible values (`"5"`, `5.0`, `"0.5"`, `"true"`), free text with suggestions, an empty optional integer, per-value validation of multiple text, and `list:list` given to a `list` input. `dev` accepts or rejects each one the way the tests expect.

  </details>
- [x] Are the comments free of excess archeology? Yes.
- [x] If comments contain some description of previous implementation, bugs, etc.. - what purpose do they serve? N/A

## Workflow-related

- [x] Which existing workflows change behavior (if any)? Saved workflows still run with valid inputs, but some requests `dev` accepted now get an error, including some that ran successfully, and a restriction's label is now recorded as its value.
  <details>

  **Could run successfully on `dev`, now rejected (400 unless noted)**

  - A number or boolean for a text input. A list for a text input that takes one value.
  - `"yes"`, `"on"` or `1` for a boolean input. Only `true`/`false`, as booleans or strings, are accepted.
  - A value outside a text input's restrictions.
  - A dataset, by id or URL, for a collection input. Two existing tests did this and passed, so their input is now declared as `data`: `test_run_workflow_from_url_with_implicit_conversion_on_collection` and `test_metadata_copied_to_copied_outputs`.
  - A collection that neither matches the declared type nor can be mapped over it, such as `paired` for `list`. `list:list` for `list` still works.
  - A `landing_uuid` for a private request that is unclaimed (409), or one claimed by another user (403).

  **Accepted on `dev`, but wrong or likely to fail later, now a 400**

  - Text that isn't a number, `"5.0"`, `5.5`, `true` or an empty string for a required integer. The same for a float, except that decimals are fine.
  - `[5.5]` for a multiple integer input, which was recorded as `[5]`.
  - An unrecognized value for a boolean, such as `"maybe"`, or an empty one for a required boolean. Both were read as false.
  - A malformed color, such as `#12345`. Any plain word or hex digits still pass.
  - A deleted dataset or collection. Jobs that use a deleted dataset are paused or failed. A deleted collection whose datasets still exist may have worked.

  **Still accepted, but recorded differently**

  - The label of a text input's restriction, such as `Option A` for the value `a`. `dev` recorded the label and passed that on; it is now recorded as `a`.

  **Collection inputs with no type**

  - `dev` saved these as `list`. New imports keep them untyped, so they accept any collection.
  - Workflows already saved that way stay `list`, and that is now enforced: a `paired` collection sent through the API worked and now gets a 400. Choosing "Any collection type" in the editor or importing the original file again fixes it.
  - The saved `list` can't be told apart from one the author chose.

  Inputs inside subworkflows and deleted library datasets aren't checked at submission, as on `dev`.

  </details>
- [x] Who hits this in practice and what is the evidence? Anyone invoking through the API or `planemo run`; #20900 links a Sentry event where a text parameter received an integer through `planemo run`.
  <details>

  That is the only reported case. The collection, deleted-input, color and landing checks have no user report behind them.

  To look for false rejections, the type, restriction and collection checks were run over the test inputs of the 136 IWC workflows (at `dd51e500`): 157 collections, 615 parameter values and 60 restricted values. None would be rejected. All 126 collection inputs there have an explicit type, so this says nothing about inputs saved as `list` by default.

  </details>
- [x] Were simpler or existing approaches considered? If yes, describe which and why they weren't pursued. If no, why not? Yes: checking values without reordering the request handling, converting values instead of rejecting them, and relying on the existing parameter classes alone.
  <details>

  - **Only add the value checks.** Smaller, but a rejected request, or a bad later entry in a batch, would still leave a history behind.
  - **Convert an integer given to a text input.** Friendlier to `planemo` job files, but it hides the client's mistake, and the issue asks to catch these early.
  - **Use only the existing parameter classes.** They are too lenient: the integer parameter turns `5.5` into `5` and `true` into `1`, and the boolean one reads any unknown string as false. They are still used for restrictions, colors and validators. The new number check shares `numeric_default_changes_when_parsed` with the check on saved defaults.
  - **Skip the collection check for `list`**, since a saved `list` may be a default. That would leave most typed inputs unchecked, so missing types are now kept as missing.

  Collection matching reuses the run form's `HistoryQuery`.

  </details>
