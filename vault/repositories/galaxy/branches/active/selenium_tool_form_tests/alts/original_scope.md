# Alt: original scope

Branch `selenium_tool_form_tests_alt_original_scope` on the `jmchilton` remote, at `6188a630c55`.

This is the extraction as asked for, before any expansion: five commits on upstream `dev` at `e5a2d71a4f2`. Three helper commits (`tool_form_select_version`, the favorite helpers and selectors, list support in `tool_form_fill`) are followed by the two tests from `galaxy_ui_driver`: favoriting a tool from its form and running a tool over multiple datasets.

The working branch adds to it:

- three more tests: removing a favorite from the form, the anonymous form having no star, and a list fill of a `multiple="true"` data parameter;
- populator helpers for favorites, used by the new tests and by the tool panel's favorites reorder test;
- two fixes to the test framework found while running on both backends: Selenium's `assert_disabled` counts `aria-disabled`, and Playwright's `clear()` leaves an empty input alone;
- inert `data-source`, `data-multiple` and `data-favorite` attributes with selectors that match them, and a `ValueError` when a list is given to a field that takes one dataset.
