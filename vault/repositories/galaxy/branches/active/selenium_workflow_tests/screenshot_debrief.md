Run via Claude Fable 5.2 at default effort.

Screenshots successfully obtained.

The branch's client changes are inert test attributes, so no existing test's screenshot changes because of it. The relevant screenshots are the five that the branch's new tests record, found with `git diff bdcf3575aba...HEAD | grep screenshot`. All five were recorded with the Playwright backend against the worktree's running Galaxy and Vite, after touching the three client files the rebase changed. I opened every image listed below with the Read tool, including the first takes that were replaced.

## Index

The images are in `screenshots/`, which is gitignored.

| File | Test | What it shows | Judgement |
|------|------|---------------|-----------|
| `workflow_sharing_published.png` | `test_workflow_sharing.py::TestWorkflowSharing::test_publish_workflow` | The Share or Publish Workflow page with both switches on, the text "accessible via link and published", and the public URL. | Good after a test fix, described below. |
| `workflow_list_published_tab.png` | the same test | The workflow list on the Public workflows tab, with the newly published workflow first and its owner badge showing. | Good. The other cards are workflows published by earlier test runs on this long-lived server, so the list is busier than it would be in CI. |
| `invocation_report_tab.png` | `test_workflow_invocation_details.py::TestWorkflowInvocationDetails::test_report_tab` | The invocation's Report tab with the default report: the `input1` input, the `wf_output_1` output, and the workflow's two steps including `first_cat`. | Good. Everything is rendered and nothing is still loading. |
| `workflow_editor_output_hidden.png` | `test_workflow_editor.py::TestWorkflowEditor::test_hide_output` | The editor with the `cat` step's `out_file1` output showing the crossed-out eye, and the Unsaved indicator. | Good. The hidden output is a small icon on the node, but it is clearly different from the open eye on the `constructs` step. |
| `workflow_editor_parameter_set_at_runtime.png` | `test_workflow_editor.py::TestWorkflowEditor::test_set_parameter_at_runtime` | The editor with the `constructs` step's form open and the `inttest` parameter collapsed to its name, with no input field, which is how the form shows a value set at runtime. | Good after a test fix, described below. The two steps that are not selected are drawn faded in this image; that is how the editor looked at that moment in every take and I did not chase it. |

## Problems and changes

The first take of `workflow_sharing_published` still had the problem seen in the earlier round. The publish switch was caught part of the way through its slide, and two success toasts, one of them fading out, covered the Save button and the end of the user email field. The API wait for the published state returns before the page has settled. I added `self.wait_for_overlays_cleared()` before the screenshot, which waits for the toasts to go; by then the switch has finished moving too. The retake shows both switches fully on and no toasts.

The first take of `workflow_editor_parameter_set_at_runtime` had the "Enable" tooltip of the caret that the test had just clicked sitting over the `booltest` switch above it. I added `self.clear_tooltips()` before the screenshot. The retake has no tooltip.

Both changes are test-side only and each is one line that calls an existing helper. They were folded into the commits that add those tests with fixup commits and an autosquash rebase, so the branch is still 16 commits. The two tests were run again after the fold and the final images of those two tests come from that run.

## Test runs

Each run was a single browser process under `timeout`, with memory and other test processes checked first.

1. `test_publish_workflow` and `test_report_tab`: 2 passed.
2. `test_hide_output` and `test_set_parameter_at_runtime`: 2 passed.
3. `test_publish_workflow` and `test_set_parameter_at_runtime` with the two new waits: 2 passed.
4. The same two tests again after folding the fixups: 2 passed.

`ruff`, `black` and `isort` pass on the two changed test files, and `git status` in the worktree is clean.
