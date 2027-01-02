Run via Claude Opus 5.6.

No refactoring of the base branch was performed, because part of the branch is pushed and its history isn't rewritten. If it is ever squashed, it should be 4 commits instead of 8 (counting `23ce13063ee`, added after the one I was given): two refactorings that change no behavior, then the fix, then its browser test.

# Baseline refactor

## The history it should have

| | Commit | Made from | Form, without tests |
| --- | --- | --- | --- |
| 1 | Collect the checked inputs of the extraction form in one place | `97bb327d3ee`, unchanged | +14 -14 |
| 2 | Name extracted inputs in one place | The part of `cc3a40efb59` that fits the base, with `ownName` from `4fda7069bf6` | +19 -40 |
| 3 | Number extracted inputs only when two checked ones share a name | The rest of both, with all the new Vitest tests | +13 -7 |
| 4 | Test extracting an input named like a deleted dataset | `aa6b703a28e` and `23ce13063ee` | none |

Three commits disappear. `1e491ee42cf` adds a test that `a9f40c57a29` removes again, and `bfc87153475` only edits it.

## What can stand on the base

Most of `cc3a40efb59` can. In commit 2, `nameInput` replaces `uniqueInputLabel` and the two loops around it, `renameInput` gets shorter, and a test helper is pulled out. It compares an input with **all** other inputs, as `release_26.2` does.

What is left for the fix is easy to review:

- compare with the checked inputs only
- count the labels of checked steps as taken
- name an input again when it is checked

Two things in commit 2 differ from the base, and neither changes a name. Three error messages in `renameInput` become one, but the rename window only opens for an input, so none of them can show. Opening the form compares each input with all those above it, which [the review](thermo_nuclear_review.md) measured and accepted.

## How it was checked

The split was made in a temporary worktree, which is removed.

- **Commit 2 behaves like the base:** the 48 tests of `release_26.2` pass. In a random comparison with the form of `release_26.2` (60 forms, half from a notebook, 1500 actions), names, boxes and the state of **Create Workflow** were always the same. The same comparison does fail with the fix in.
- **Commit 3 is the fix:** its 4 new tests fail on commit 2, each at its own assertion. All 52 pass with it.
- **Nothing is lost:** after commit 4 the files are identical to `23ce13063ee`, the branch's latest commit at the time.
- **Lint and types:** prettier and eslint report nothing for commit 2. `vue-tsc`, run on this form only, reports nothing in the form or `types.ts`. It gave 9 errors in lines commit 2 doesn't touch, probably from the limited setup, so run the full type check after a squash.
- The browser test wasn't run.

## How to squash it

Start in a clean worktree, on a **new** branch at `origin/release_26.2`, and set `TIP` to the last commit of the old branch. Then paste this in bash. The last command must print nothing.

If the form changed after `23ce13063ee`, the first patch may need a fix by hand. Commit 3 takes the files from `TIP`, so the result is right in any case.

<details><summary>Commands</summary>

```bash
TIP=23ce13063ee
FORM=client/src/components/History
CO="Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01S9mD3nNY1EtZPF317X5Cgg"

# 1
git cherry-pick 97bb327d3ee

# 2: the final form, with the fix taken out (-R), and the test helper
git checkout $TIP -- $FORM/WorkflowExtractionForm.vue $FORM/WorkflowExtraction/types.ts
git apply -R --index <<'PATCH'
diff --git a/client/src/components/History/WorkflowExtractionForm.vue b/client/src/components/History/WorkflowExtractionForm.vue
index cf0fe566371..5a9340665a6 100644
--- a/client/src/components/History/WorkflowExtractionForm.vue
+++ b/client/src/components/History/WorkflowExtractionForm.vue
@@ -304,10 +304,14 @@ function getSelectedInputs(type: "dataset" | "dataset_collection"): { ids: strin
     };
 }
 
-/** Give an input its own name, with a number if one of `others` has that name, because the server
- *  rejects equal names. */
-function nameInput(input: InputStep, others = jobsList.value.filter(isInputStep).filter((other) => other !== input)) {
-    const taken = new Set(others.map((other) => other.newName));
+/** Give an input its own name, with a number if one of `others` or a checked step's label has that
+ *  name, because the server rejects equal names. The result is stored: computed from the checked
+ *  inputs, it could change when another input is checked or unchecked. */
+function nameInput(input: InputStep, others = selectedInputSteps.value.filter((other) => other !== input)) {
+    const taken = new Set([
+        ...others.map((other) => other.newName),
+        ...selectedStepLabels.value.map((hint) => hint.label),
+    ]);
     let name = input.ownName;
     for (let number = 2; taken.has(name); number++) {
         name = `${input.ownName} (${number})`;
@@ -329,9 +333,7 @@ async function extractWorkflow() {
                 });
             }
             // Number each input against the ones above it.
-            jobsList.value
-                .filter(isInputStep)
-                .forEach((input, index, inputs) => nameInput(input, inputs.slice(0, index)));
+            selectedInputSteps.value.forEach((input, index, inputs) => nameInput(input, inputs.slice(0, index)));
         }
 
         warnings.value = result.warnings || [];
@@ -362,6 +364,10 @@ function onJobSelect(index: number) {
                 output.exposed = false;
             });
         }
+        if (job.checked && isInputStep(job)) {
+            // Its name may have been taken while it was unchecked.
+            nameInput(job);
+        }
     }
 }
 
PATCH
git apply --index <<'PATCH'
diff --git a/client/src/components/History/WorkflowExtractionForm.test.ts b/client/src/components/History/WorkflowExtractionForm.test.ts
index 6cc10bda964..7d344392014 100644
--- a/client/src/components/History/WorkflowExtractionForm.test.ts
+++ b/client/src/components/History/WorkflowExtractionForm.test.ts
@@ -532,6 +532,13 @@ describe("WorkflowExtractionForm", () => {
             return nth(wrapper.findAllComponents(WorkflowExtractionCard), index);
         }
 
+        async function renameInputVia(wrapper: ReturnType<typeof shallowMount>, index: number, name: string) {
+            card(wrapper, index).vm.$emit("rename");
+            await flushPromises();
+            (wrapper.findComponent(RenameModal).props("renameAction") as (name: string) => void)(name);
+            await wrapper.vm.$nextTick();
+        }
+
         it("de-duplicates colliding input names so the UI reflects what will be created", async () => {
             vi.mocked(extractWorkflowFromHistory).mockResolvedValue(SUMMARY_WITH_DUPLICATE_INPUT_NAMES);
             const wrapper = await mountForm();
@@ -549,10 +556,7 @@ describe("WorkflowExtractionForm", () => {
             await setWorkflowName(wrapper, "Extracted WF");
 
             // Cards start as ["myfile.txt", "myfile.txt (2)"]; rename the 2nd back onto the 1st.
-            card(wrapper, 1).vm.$emit("rename");
-            await flushPromises();
-            (wrapper.findComponent(RenameModal).props("renameAction") as (name: string) => void)("myfile.txt");
-            await wrapper.vm.$nextTick();
+            await renameInputVia(wrapper, 1, "myfile.txt");
 
             expect(inputJobOf(card(wrapper, 1)).newName).toBe("myfile.txt (2)");
             expect(wrapper.findComponent(GButton).props("disabled")).toBe(false);
PATCH
git commit -m "Name extracted inputs in one place" -m "Every input gets its name from nameInput, when the form opens and when it
is renamed. No change in behavior." -m "$CO"

# 3
git checkout $TIP -- $FORM
git commit -m "Number extracted inputs only when two checked ones share a name" -m "A deleted dataset, or an input that a notebook doesn't use, is listed
but not checked. It kept its name from the input below it, which became
\"Table (2)\" and couldn't be renamed back. Only checked inputs are sent
to the server, so only their names count. Checking an input whose name
is taken numbers that input. Labels of checked steps count as taken too,
because they share the names with the inputs." -m "$CO"

# 4
git checkout $TIP -- client/src/utils/navigation/navigation.yml lib/galaxy_test/selenium/test_workflow_extraction.py
git commit -C aa6b703a28e

git diff $TIP
```

</details>
