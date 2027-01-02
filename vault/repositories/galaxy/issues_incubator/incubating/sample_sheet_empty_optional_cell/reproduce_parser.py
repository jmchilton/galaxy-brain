"""Give the parser of uploaded and pasted sample sheets a table with empty cells in every kind of column.

Run with PYTHONPATH=<Galaxy>/lib and the Python of a Galaxy virtual environment. For each kind of column it
prints what the parser makes of an empty cell, and whether the server's check of a row accepts that value.
It starts no server.
"""

import base64
from io import BytesIO

from openpyxl import Workbook

from galaxy.model.dataset_collections.types.sample_sheet_util import validate_column_value
from galaxy.model.dataset_collections.types.sample_sheet_workbook import (
    parse_workbook,
    ParseWorkbook,
)

NOT_EMPTY = [{"type": "length", "min": 1}]
KINDS = {
    "whole number": ({"type": "int"}, "1"),
    "number": ({"type": "float"}, "1.5"),
    "yes or no": ({"type": "boolean"}, "true"),
    "text": ({"type": "string"}, "a"),
    "text, suggestions": ({"type": "string", "suggestions": ["a", "b"]}, "a"),
    "text, allowed values": ({"type": "string", "restrictions": ["a", "b"]}, "a"),
    "text, validator": ({"type": "string", "validators": NOT_EMPTY}, "a"),
    "sample": ({"type": "element_identifier"}, "s1"),
}


def as_tsv(table):
    return "\n".join("\t".join(row) for row in table).encode()


def as_excel(table):
    workbook = Workbook()
    for row in table:
        workbook.active.append([cell or None for cell in row])
    content = BytesIO()
    workbook.save(content)
    return content.getvalue()


def outcome(definition, encode, filled, cell):
    header = ["URI", "Element identifier", "Value", "Last"]
    rows = [["https://example.org/1.txt", "s1", filled, "x"], ["https://example.org/2.txt", "s2", cell, "x"]]
    last = {"name": "Last", "type": "string", "optional": True}
    try:
        parsed = parse_workbook(
            ParseWorkbook(
                collection_type="sample_sheet",
                column_definitions=[definition, last],
                prefix_columns_type="URI",
                content=base64.b64encode(encode([header, *rows])).decode(),
            )
        )
    except Exception as e:
        return f"parser refuses: {e}"
    value = parsed.rows[1]["Value"]
    try:
        validate_column_value(value, definition, ["s1", "s2"])
    except Exception as e:
        return f"{value!r:6} refused: {e}"
    return f"{value!r:6} accepted"


for optional in (True, False):
    for kind, (definition, filled) in KINDS.items():
        definition = {"name": "Value", "optional": optional, **definition}
        print("optional" if optional else "required", kind)
        for label, encode, cell in (("text", as_tsv, ""), ("excel", as_excel, ""), ("text, a space", as_tsv, " ")):
            print(f"   {label:14}", outcome(definition, encode, filled, cell))
