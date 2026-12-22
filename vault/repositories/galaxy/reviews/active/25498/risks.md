The main one-way risk is the new `<meta name="viewport" content="width=device-width">` tag in `js-app.mako`. Every phone and tablet user will now get the device-width layout on every page, not just the screens this PR adapts. Every desktop window narrower than 768px will also switch to a new compact shell with different navigation (overlay panels, a bottom activity bar, a floating History toggle), so users have to learn it and later UI work has to keep it working.

<details><summary>Risk Details</summary>

- The viewport meta tag applies to the whole app. Phones used to render a zoomed-out ~980px desktop page. Now every route, including ones the PR doesn't adapt (admin pages, visualizations, iframe-based tool forms, data displays), renders at about 400px and may overflow or be unusable.
- The compact layout is chosen only by viewport width (`max-width: 767.98px`), not by device type. A desktop user who narrows the browser or splits the screen gets the phone shell: the history panel starts hidden (`initially-shown` is false), only one panel can be open at a time, and the activity bar moves.
- Several global stylesheet rules change shared components at compact widths: every `table.info_data_table` is rearranged so values sit under their labels unless it has the `info_data_columns` class, every justified `.nav-pills` row scrolls sideways, and `compactShell.scss` and `compactTouch.scss` are imported globally. Existing and future pages pick these up implicitly. Tables with several value columns are wrong unless authors know to opt out.
- The workflow editor gains a separate touch interaction path (a step action bar, a connection menu, a row-tap composable, terminal drop, and a node inspector sheet) next to the mouse-drag path. Editor changes now have to keep both paths working, and the touch path has little coverage outside the new Selenium phone tests.
- The PR adds a new Python test-framework option: `mobile=True` in `ConfiguredDriver`/`get_local_driver`/`get_playwright_driver`, plus constants for a Pixel 7 profile. It works only with Chromium (Firefox raises `NotImplementedError`), and it adds a phone-layout test suite that adds to maintenance. The Selenium path still calls `set_window_size(1280, 1000)` after it sets up mobile emulation. Check that this doesn't conflict with the emulated device metrics.
- `navigation.yml` gains the `compact_toggle` and `search_toggle` selectors that the new tests depend on. Other selector files are unaffected.
- No backend API, database, or tool/workflow-format changes. Reverting the client and template changes rolls the PR back fully.

</details>

<details><summary>Risk Review Advice</summary>

The main thing to decide is whether Galaxy wants to commit now to the viewport meta tag across the whole app and a width-triggered compact shell. Once phone users and narrow-window desktop users get used to it, removing or restyling it is a visible regression, and every later client PR inherits the duty to keep compact widths working. Reviewers should load a sample of pages the PR doesn't touch (admin, dataset details, visualizations, tool forms with wide inputs) at about 400px. They should also check that a desktop window just under 768px wide is acceptable and not jarring.

Second, check the global SCSS overrides (the `info_data_table` reflow, nav pills) for collateral damage on existing tables. Also look at whether the separate touch path in the workflow editor is maintainable or should be split out and reviewed on its own.

</details>
