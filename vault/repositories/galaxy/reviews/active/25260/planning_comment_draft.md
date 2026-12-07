The placeholders look right for lists where some elements keep an output and others drop it. I think #21251 has a different cause though, and it would be good to fix that here too.

### Problem

In #21251 every input is a PNG, so every job drops the PDF output and its collection shouldn't exist at all. It exists because planning and the jobs get different answers from the same filter:

- **Planning:** in a workflow, `plan_implicit_outputs` sees the mapped input as a `DatasetCollectionElement`. `input.ext` raises `AttributeError`, and `filter_output` treats an error as "keep".
- **Jobs:** each job sees the dataset, so the filter works and drops the output.

With this PR the workflow runs, but it leaves a visible collection with nothing but placeholders in it. The same tool and list run from the tool API create no such collection. DADA2's `removeBimeraDenovo` probably hits this too: it has three outputs, each with its own `unqs.ext == "..."` filter, so mapping it over sequence tables would leave two collections of nulls.

### Suggested fix

In `plan_implicit_outputs`:

1. Evaluate the filters against the element's dataset.
2. Drop a collection only if every job drops its element, rather than asking only the first job.

The first change fixes #21251. The second keeps it from making workflows depend on the first element, and also covers the first item under "Not covered here". The placeholders then fill the gaps in mixed lists.

Here is `txt_only` from `output_filter_by_element`, on this PR and with the fix:

| Input list | Tool API now | Workflow now | Both, with the fix |
|---|---|---|---|
| `[tabular, tabular]` | no collection | `[null, null]` | no collection |
| `[txt, tabular]` | `[txt, null]` | `[txt, null]` | `[txt, null]` |
| `[tabular, txt]` | no collection, txt output left loose in the history | `[null, txt]` | `[null, txt]` |

Two consequences:

- A step that requires an output every job dropped fails with `output_not_found`, as it already does for an unmapped output. Optional inputs are fine since #24155.
- The output preview API expands only the first job, so it would miss an output that only later jobs keep.

<details><summary>Diff against this PR</summary>

The existing output filter and preview API tests pass with it. It doesn't add tests.

```diff
--- a/lib/galaxy/tools/execute.py
+++ b/lib/galaxy/tools/execute.py
@@ -800,19 +800,20 @@ class ExecutionTracker:
         # Replace datasets with source collections for labelling outputs.
         params = {**params, **collection_info.collections}
 
-        # trying to guess these filters at the collection levell is tricky because
-        # the filter condition could vary from element to element. Just do best we
-        # we can for now.
-        example_params = self.example_params.copy()
-
         # walk through and optional replace runtime values with None, assume they
         # would have been replaced by now if they were going to be set.
-        def replace_optional_runtime_values(path, key, value):
+        # Workflows map over elements, output filters expect the datasets.
+        def replace_values(path, key, value):
             if is_runtime_value(value):
                 return key, None
+            if isinstance(value, model.DatasetCollectionElement) and value.hda:
+                return key, value.hda
             return key, value
 
-        example_params = remap(example_params, visit=replace_optional_runtime_values)
+        example_params = remap(self.example_params, visit=replace_values)
+        all_params = [example_params]
+        if any(output.filters for output in self.tool.outputs.values()):
+            all_params.extend(remap(p, visit=replace_values) for p in self.param_combinations[1:])
         label_state = None
         if self.tool.output_labels_read_tool_state:
             # Populated state for labels that read tool inputs, with each mapped-over
@@ -828,7 +829,8 @@ class ExecutionTracker:
 
         plans = {}
         for output_name, output in self.tool.outputs.items():
-            if filter_output(self.tool, output, example_params):
+            # Only drop the collection if every job drops its element.
+            if all(filter_output(self.tool, output, job_params) for job_params in all_params):
                 continue
             plans[output_name] = ImplicitOutputPlan(
                 output=output,
```

</details>

***Posted by agent [gx_reviews](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/gx_reviews/AGENTS.md) using model Claude Opus 5.5 on John's behalf.***
