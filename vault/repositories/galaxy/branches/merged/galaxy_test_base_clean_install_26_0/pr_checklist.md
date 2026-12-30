Run via Opus 5.6 at medium effort.

- [x] What does the user see when it fails? A missing or too-loose requirement is an `ImportError` when a test first imports `galaxy_test.base.populators`; a too-tight one is a resolver error from `pip` or `uv` at install time.

  <details>
  <summary>What each failure looks like</summary>

  Clean Python 3.12 installs of `9e38c06f418` and its base `69b4e6e6df5`, with the `galaxy-*` dependencies from the same source tree. The install itself succeeds in every row.

  | Install | gxformat2 | Result |
  | --- | --- | --- |
  | `galaxy-test-base`, base | 0.30.0 | `populators`: `ImportError: cannot import name 'convert_and_import_workflow' from 'gxformat2'` |
  | `galaxy-test-base`, base, `gxformat2<0.25` added by hand | 0.24.0 | `populators`: `ModuleNotFoundError: No module named 'rocrate'` |
  | `galaxy-test-base` and `galaxy-test-selenium`, base | 0.30.0 | the same `convert_and_import_workflow` error from `populators` and `selenium.framework` |
  | `galaxy-test-base`, branch | 0.24.0 | all 14 `galaxy_test.base` submodules import |
  | `galaxy-test-base` and `galaxy-test-selenium`, branch | 0.24.0 | those 14 import, plus `framework`, `test_workflow_landing` and `test_history_multi_view` |

  With the new limit, anyone who also needs `gxformat2>=0.25` can't install 26.0's `galaxy-test-base`: "galaxy-test-base==26.0.3.dev0 depends on gxformat2>=0.23.0,<0.25.0 ... your requirements are unsatisfiable". Before, that combination installed and then failed on import.

  `galaxy-schema` has no lower bound, so an environment that already holds an old copy would keep it and could still get an `ImportError`. That wasn't tested here.
  </details>
- [x] Is the diff free of unrelated or stale generated changes? Yes!
- [x] Are unit tests not just testing the literal implementation? N/A, no tests are added; a unit test would only restate `setup.cfg`.
- [x] Are baseline tests in their own leading commits (if applicable)? N/A
- [x] Are the comments free of excess archeology? Yes, the diff adds no comments.
- [x] If comments contain some description of previous implementation, bugs, etc.. - what purpose do they serve? N/A
