"""What the server's check says about cells of required columns, and about values that a column doesn't accept.

Run from the root of a Galaxy worktree: PYTHONPATH=lib .venv/bin/python reproduce_server.py
"""

import base64

from galaxy.exceptions import RequestParameterInvalidException
from galaxy.model.dataset_collections.types.sample_sheet_util import validate_column_value
from galaxy.model.dataset_collections.types.sample_sheet_workbook import (
    parse_workbook,
    ParseWorkbook,
)

REGEX = {"type": "regex", "expression": "^batch_[0-9]+$", "message": "Write the batch as batch_1."}
COLUMNS = {
    "text": ({"type": "string"}, ["", None, "a,b"]),
    "restrictions": ({"type": "string", "restrictions": ["wt", "mut"]}, ["", None, "control"]),
    "regex": ({"type": "string", "validators": [REGEX]}, ["", None, "monday"]),
    "length": ({"type": "string", "validators": [{"type": "length", "min": 1, "max": 5}]}, ["", "too long"]),
    "int": ({"type": "int"}, ["", None, 0, "two", 1.5, True]),
    "in_range": ({"type": "int", "validators": [{"type": "in_range", "min": 1, "max": 10}]}, [None, 0, 50]),
    "boolean": ({"type": "boolean"}, ["", None, False]),
    "identifier": ({"type": "element_identifier"}, ["", None, "s9"]),
}


def check(value, definition):
    try:
        validate_column_value(value, definition, ["s1", "s2"])
    except RequestParameterInvalidException as e:
        return f"refused: {e}"
    return "accepted"


for name, (column, values) in COLUMNS.items():
    definition = {"name": "Value", "optional": False, **column}
    for value in values:
        print(f"{name:13} {value!r:12} {check(value, definition)}")

print("\nEmpty and wrong cells of a pasted table, required columns")
for name, (column, _) in COLUMNS.items():
    definition = {"name": "Value", "optional": False, **column}
    for cell in ("", "two"):
        table = f"URI\tElement identifier\tValue\nhttps://example.org/1\ts1\t1\nhttps://example.org/2\ts2\t{cell}\n"
        parsed = parse_workbook(
            ParseWorkbook(
                collection_type="sample_sheet",
                column_definitions=[definition],
                prefix_columns_type="URI",
                content=base64.b64encode(table.encode()).decode(),
            )
        )
        value = parsed.rows[1]["Value"]
        print(f"{name:13} cell {cell!r:6} read as {value!r:6} {check(value, definition)}")
