"""Run the branch's input checks over the inputs in IWC's workflow test files.

Usage, from a Galaxy worktree on the branch: PYTHONPATH=lib .venv/bin/python iwc_input_check.py <iwc>/workflows
"""

import collections
import glob
import json
import os
import sys

import yaml

from galaxy.model.dataset_collections.query import HistoryQuery
from galaxy.model.dataset_collections.type_description import COLLECTION_TYPE_DESCRIPTION_FACTORY
from galaxy.workflow.workflow_parameter_input_definitions import WORKFLOW_PARAMETER_VALUE_TYPE_CHECKS

counts: collections.Counter = collections.Counter()
rejected = []


def check_parameter(state, value):
    values = value if isinstance(value, list) else [value]
    is_type, _ = WORKFLOW_PARAMETER_VALUE_TYPE_CHECKS[state.get("parameter_type", "text")]
    counts["parameter values"] += 1
    ok = value == "" or all(is_type(v) for v in values)
    if restrictions := state.get("restrictions"):
        counts["restricted values"] += 1
        allowed = {r["value"] if isinstance(r, dict) else r for r in restrictions}
        allowed |= {r["label"] for r in restrictions if isinstance(r, dict) and "label" in r}
        ok = ok and all(v in allowed for v in values if not (v == "" and state.get("optional")))
    return ok


def check_collection(state, value):
    counts["collections"] += 1
    declared = state.get("collection_type")
    query = HistoryQuery.from_collection_types(
        declared.split(",") if declared else None, COLLECTION_TYPE_DESCRIPTION_FACTORY
    )
    return value.get("class") == "Collection" and query.accepts_collection_type(value.get("collection_type", "list"))


for path in sorted(glob.glob(os.path.join(sys.argv[1], "**", "*.ga"), recursive=True)):
    counts["workflows"] += 1
    inputs = {}
    with open(path) as f:
        steps = json.load(f)["steps"].values()
    for step in steps:
        if step["type"] in ("data_collection_input", "parameter_input"):
            state = json.loads(step["tool_state"])
            inputs[step.get("label")] = (step["type"], state)
            counts[step["type"]] += 1
            if step["type"] == "data_collection_input":
                counts[f"declared {state.get('collection_type')}"] += 1
    for suffix in ("-tests.yml", "-test.yml"):
        test_path = path[: -len(".ga")] + suffix
        if not os.path.exists(test_path):
            continue
        with open(test_path) as f:
            tests = yaml.safe_load(f)
        for test in tests or []:
            for label, value in (test.get("job") or {}).items():
                if label not in inputs or value is None:
                    continue
                step_type, state = inputs[label]
                check = check_parameter if step_type == "parameter_input" else check_collection
                if not check(state, value):
                    rejected.append((os.path.basename(path), label, value))

print(json.dumps(counts, indent=1))
print("rejected:", rejected)
