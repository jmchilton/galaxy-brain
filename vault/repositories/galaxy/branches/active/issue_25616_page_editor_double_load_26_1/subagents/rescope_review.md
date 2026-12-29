The review of `8c4d25ac01a` found no regression in the restructure. Fixed: late answers to a revision restore, which could replace text typed in another page; late answers in the notebook list; the report text a new report starts from; two test gaps; and a redundant guard and watcher in `PageEditorView`.

Not acted on:

- **`content: ""` with `invocation_id` now gives an empty page, where it used to give the report (3).** Deliberate: only a missing or null `content` asks for the report. An API client that sends `""` explicitly will notice.
- **`content` with `invocation_id` but no `content_format` is stored as HTML (4).** That is the documented default, and other history pages already work that way.
- **A copy made from a URL without `invocation_id` isn't linked to the page's invocation (9).** It was so before, and the URL says which context the page is shown in.

<details><summary>Findings and what was done</summary>

1. **A late `restoreRevision` answer replaced typed text in the page opened since.** Fixed, with a test that also covers `savePage`. `loadRevisions` and `loadRevision` got the same check, without tests of their own.
2. **New reports started from the display text**, with embedded directives such as `${galaxy generate_galaxy_version()}` already replaced by their values. The server now uses the editable text, with an API test. The reviewer also expects reports with a visualization of an invocation to fail to be created with the old text; that wasn't tried through the API.
3. See above.
4. See above.
5. **The unmount test passed without the unmount code.** Fixed.
6. **Overlapping guards.** The prop watcher and the page id check are gone: the app rebuilds the view on every URL change. Clearing in setup stays, and the test for it now switches views the way the app does.
7. **`savePage`'s same-page check had no test.** Added.
8. **`loadPages` applied late answers**, so one history's notebooks could be listed under another. Fixed, with a test.
9. **Nits.** Removed the redundant delegation test, and corrected the claim that edits in the create form were lost: the form has no text field.

Checked and fine: display-only layout and targets against the old view, route guards, hook order, E2E selectors (read, not run), server access checks.

</details>
