`selenium_workflow_preview_import_26.2_alt_original_scope` is the working branch as first re-hardened, at `2e6ca8aac06`, before John asked on 2026-12-27 to expand the scope.

It has the public workflow test that imports from the run form, the two TRS `run_form=true` launch-link tests and the `workflow_preview_open` helper. It does not have `test_import_from_preview`, which clicks the preview's own Import button, or the `_assert_one_new_copy` helper the two import tests now share.

Take it only if the Import button test turns out to be unwanted; nothing else differs.
