# Review of the step lookup change

Run on `3549e0f2271`. No findings worth acting on.

Not acted on:

- **One lookup by position is left on this base**, `WorkflowInvocationStep.vue:213`. It labels the inputs of a subworkflow step that hasn't started, so after a missing step a label can be wrong. Changing it would conflict with 26.1 and 26.2.
- **The step search on 26.1 and 26.2** (`WorkflowInvocationSteps.vue:53`) also stays by position. 26.0 doesn't have it, and `dev` is already fixed.

<details><summary>Checked</summary>

- All seven lookups match `b56b84bbbd3` and `9ff065438d4`. `dev` uses a `Map` in two of the files, with the same result.
- The new test targets the real bug and has no realistic race.
- Merges cleanly into 26.1, and into 26.2 with only the accepted conflict.

</details>
