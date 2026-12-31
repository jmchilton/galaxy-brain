Run via Claude Fable 5.2 at default effort.

Screenshots successfully obtained.

The branch's client changes are inert test attributes, so no existing test's screenshot changes because of it. The relevant screenshots are the six that the branch's new tests record, found with `git diff bdcf3575aba...HEAD | grep "^+.*screenshot("`. All six were recorded fresh in this round with the Playwright backend against the worktree's running Galaxy and Vite, after touching the three client files the rebase changed. I opened every image listed below with the Read tool, and also the first take of `workflow_editor_parameter_set_at_runtime` that was replaced.

## Index

The images are in `screenshots/`, which is gitignored.

| File | Test | What it shows | Judgement |
|------|------|---------------|-----------|
| `workflow_sharing_published.png` | `test_workflow_sharing.py::TestWorkflowSharing::test_publish_workflow` | The Share or Publish Workflow page with both switches fully on, the text "accessible via link and published", and the public URL. | Good. No toasts cover the page and the switches are not caught in motion. |
| `workflow_list_published_tab.png` | the same test | The workflow list on the Public workflows tab, with the newly published workflow first, its owner badge showing and its owner-only buttons. | Good. The other cards are workflows published by earlier test runs on this long-lived server, so the list is busier than it would be in CI. |
| `invocation_report_tab.png` | `test_workflow_invocation_details.py::TestWorkflowInvocationDetails::test_report_tab` | The invocation's Report tab with the default report: the heading, the `input1` row with its dataset, the `wf_output_1` row with its dataset, and the workflow's two steps including `first_cat`. | Good. The image shows the top of the report, with the tab bar, the Runtime Report heading and the inputs table all visible. |
| `invocation_report_tab_collections.png` | `test_workflow_invocation_details.py::TestWorkflowInvocationDetails::test_report_tab_with_collections` | The same tab for a workflow with a list input and a mapped output: both rows hold collection cards that read "a list with 2 txt datasets". | Good. This image also shows the top of the report and not a scrolled-down pane. |
| `workflow_editor_output_hidden.png` | `test_workflow_editor.py::TestWorkflowEditor::test_hide_output` | The editor with the `cat` step's `out_file1` output showing the crossed-out eye, and the Unsaved indicator. | Good. The hidden output is a small icon on the node, but it is clearly different from the open eye on the `constructs` step. |
| `workflow_editor_parameter_set_at_runtime.png` | `test_workflow_editor.py::TestWorkflowEditor::test_set_parameter_at_runtime` | The editor with the `constructs` step's form open and the `inttest` parameter collapsed to its name with no input field, which is how the form shows a value set at runtime. | Good after a test change, described below. |

## The report images and scrolling

The two report tests now scroll a table row into view before they take the screenshot. In both images the whole report fits in the pane at the test window's size, so the scroll does not move anything: the tab bar, the heading and the inputs table are at the top of the image. No change was needed.

## Problems and changes

The first take of `workflow_editor_parameter_set_at_runtime` was correct but hard to read. The `inttest` parameter sat on the last visible line of the step form, and the `floattest` parameter below it was cut off at the same place, so nothing in the image set the collapsed parameter apart from an ordinary one. I added one line to the test, before the screenshot, that scrolls the parameter's caret to the centre of the form with the existing `scroll_into_view` helper. The retake shows `inttest` with no field between `booltest` and `floattest`, which both have their fields.

The change is test-side only. It was folded into the commit that adds the test with a fixup commit and an autosquash rebase, so the branch is still 17 commits. The test was run again after the fold, and the final image comes from that run.

In this image the two steps that are not selected are drawn faded. That is the editor's own styling for steps that are not connected to the selected one (the `node-not-in-focus` class in `Node.vue`), and not a loading state.

## Test runs

Each run was a single browser process under `timeout`, with memory and other test processes checked first.

1. `test_workflow_invocation_details.py -k report_tab`: 2 passed.
2. `test_workflow_sharing.py::TestWorkflowSharing::test_publish_workflow`: 1 passed.
3. `test_workflow_editor.py -k "test_hide_output or test_set_parameter_at_runtime"`: 2 passed.
4. `test_set_parameter_at_runtime` with the new scroll: 1 passed.
5. `test_set_parameter_at_runtime` again after folding the fixup: 1 passed.

`ruff`, `black` and `isort` pass on the changed test file, and `git status` in the worktree is clean.
