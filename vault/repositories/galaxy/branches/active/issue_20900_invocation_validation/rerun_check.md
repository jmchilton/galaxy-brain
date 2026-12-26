# Reruns and landing links

The stricter value checks broke reruns and landing links in the run form. Fixed in `1f94349848d`.

The run form submits a value it was given, untouched, exactly as it got it. On `cc84804f6e8`, rerunning an invocation that recorded the number `5` for a text input showed `5` with a green tick and failed with "a string is required, got 5".

## Method

28 kinds of input value were recorded by a server running dev (`7a37cb6d63d`). They were rerun against the same database on dev, on `cc84804f6e8` and with the fix, through `/api/invocations/{id}/request` and through the real run form in a browser. On `cc84804f6e8` only the first four went through the form. With the fix, 14 did. The browser used a 26.2 client build, whose rerun code matches dev's. Script: [rerun_probe.py](scripts/rerun_probe.py).

## Results

| Recorded value | Form on dev | Before the fix (form or API) | Form with the fix |
| --- | --- | --- | --- |
| Number or boolean for text | runs | 400 | runs, same text to the tool |
| Number for a restricted text input | runs, but shows nothing selected | 400 | runs, and is selected |
| `"yes"`, `"on"`, `1`, `0` or `"maybe"` for a boolean | runs, but always shows No | 400 | runs, and shows what is sent |
| Value outside the restrictions | runs | 400 | 400, lists the valid options |
| Invalid number or color | the job errors | 400 | 400 |
| Deleted dataset or collection, dataset for a collection, wrong collection type | form picks another item, "Changed Input" | not tried in the form | the same as on dev |

The last row still gets a 400 when rerun through the API, where dev accepted it. Stored `list` types are enforced on purpose (decision of 2026-11-05 in the standing record).

First runs from the form were never affected: the server already converts workflow defaults to the declared type. 23 defaults and unset inputs were posted back as the form does, and all were accepted.

Landing requests had the same problem as reruns: a number for a text input got a 400. The form converts those itself, because the server hands it the landing request unchanged.

## Tests at `1f94349848d`

- New: 22 unit cases (`test_invocation_request.py`) and 11 client cases pass.
- API, tests that export or resubmit a request, plus `*_creates_no_history`: all pass except two that need settings the test server lacked: `test_export_reimport_reexport_invocation_with_subworkflow` (celery) and `test_workflow_rerun_with_use_cached_job` (`expose_dataset_path`).
- `test_run_with_int_parameter` failed once while the machine was overloaded, with no traceback kept, and passed alone.

## Not covered

The new browser test in `test_workflow_landing.py` has not run: the page didn't load within its timeout on this machine, which was out of swap. Fork CI has to run it. A component test covers the same conversion.
