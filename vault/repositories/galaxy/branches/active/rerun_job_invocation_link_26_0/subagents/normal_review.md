# Normal review

Run via Opus at high effort, read-only, on `c4300498a9e`.

It found no bug in the new production code, but it pointed at two gaps that runs confirmed. Both are fixed, along with a test that could fail at random.

**Acted on**

- **Output collections didn't follow the rerun fully.** If a plain step discovers its collection elements when the job ends, the step turned "ok" while the collection still held the failed elements. The run's collection now gets the contents of the rerun, and belongs to the rerun's job, so its job states are right. A new API test covers it, also run with extended metadata.
- **Found while fixing that:** with more than one output collection, every second one kept its failed elements. That bug is older than the branch. It has its own commit and test.
- **Random test failure:** the baseline test compared the whole run, whose state could change to `completed` in between. It now waits for that first.

**Not acted on**

- **Jobs waiting for discovered elements aren't resumed.** Nothing can take the place of those elements when the rerun is submitted, so the remap stops with a logged `KeyError`, and the run stays linked to the failed job. It's the same without the branch. For the scope evaluation.
- **Completed runs keep the job counts stored at completion,** and their on-complete actions don't run again. The same as for mapped-over steps.
- **Runs that failed stay failed,** if a later step needed a value from the failed step. Older behavior, and a new feature to change.
- **Errors in the remap are only logged,** for example when changed settings of the rerun add an output. Older behavior. For the scope evaluation.
- **A small race with the scheduler:** a step scheduled at the moment of the rerun can still get the failed dataset. Before the branch, it always did.
- **Two reruns of the same job at the same moment** could leave the job of one and the outputs of the other. Very rare.
- **A rerun in another history** makes the run point there. That's already so for mapped-over steps.

<details><summary>What the review checked and found fine</summary>

- **Ownership:** the remap has one caller, and refuses jobs of other users before it changes anything. The replacement stays within the run, its parent runs and its subworkflows.
- **SQLAlchemy:** loaded associations get the new dataset id at once and the new dataset after the commit that follows. Nothing reads it in between.
- **While the rerun is running:** the step shows the running job, and a run that isn't completed yet waits for it.
- **Pause steps, subworkflow inputs, the choice of object store, metrics and the WES API** read the updated links.

</details>
