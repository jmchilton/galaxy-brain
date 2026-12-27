# Component - Galaxy Selenium Package

New note on `lib/galaxy/selenium` as the published `galaxy-selenium` package, used without Galaxy's test framework. Cover the ways to get a context (`GalaxySeleniumContext` / `GalaxySeleniumContextImpl`, `jupyter_context`, `cli.DriverWrapper`, the `galaxy_test` subclasses) and what each provides (URL building, screenshots, timeouts, mixins); the import boundary (which Galaxy packages it may depend on, no `galaxy_test` or `galaxy-app`); how `packages/selenium` symlinks the source and `test/unit/selenium` so package CI runs the suite isolated; where framework-dependent tests go instead; its typing setup; and the consumers outside the tests (`gx-dump-tour`, notebooks, scripts). Leave out the component/`navigation.yml` system (covered by `Component - E2E Tests Smart Components`) and test writing (`Component - E2E Tests - Writing`).

## Why

Work that moves helpers from `galaxy_test.selenium` into `galaxy.selenium` needs the package boundary and the context variants, and the E2E notes describe only the test framework's view. Package CI has gone red more than once from a `galaxy_test` import in the symlinked suite.

## Requested by

- vault/repositories/galaxy/branches/active/selenium_standalone_package/brain_research.md: needs which contexts and dependencies a lifted helper must work with, and how package CI tests it.
