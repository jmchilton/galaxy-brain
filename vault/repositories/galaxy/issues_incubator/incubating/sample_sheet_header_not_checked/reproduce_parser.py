"""Give the parser of uploaded sample sheets tables without a header line, and with one that doesn't fit.

Run with PYTHONPATH=<Galaxy>/lib and the Python of a Galaxy virtual environment. It prints what the parser
returns. It starts no server.
"""

import base64
from io import BytesIO

from openpyxl import Workbook

from galaxy.model.dataset_collections.types.sample_sheet_workbook import (
    parse_workbook,
    ParseWorkbook,
)

HEADER = ["URI", "Element identifier", "Condition", "Batch", "Replicate"]
ROWS = [
    ["https://example.org/wt_1.txt", "wt_1", "wt", "monday", "1"],
    ["https://example.org/wt_2.txt", "wt_2", "wt", "friday", "2"],
    ["https://example.org/mut_1.txt", "mut_1", "mut", "monday", "1"],
]
COLUMNS = [
    {"name": "Condition", "type": "string", "optional": False},
    {"name": "Batch", "type": "string", "optional": False},
    {"name": "Replicate", "type": "int", "optional": False},
]


def swapped(row):
    return [row[0], row[1], row[3], row[2], row[4]]


TABLES = {
    "no header line": ROWS,
    "Batch before Condition": [swapped(row) for row in [HEADER, *ROWS]],
    "Group instead of Condition": [[c.replace("Condition", "Group") for c in HEADER], *ROWS],
    "Condition missing": [row[:2] + row[3:] for row in [HEADER, *ROWS]],
}


def as_tsv(table):
    return "\n".join("\t".join(row) for row in table).encode()


def as_excel(table):
    workbook = Workbook()
    for row in table:
        workbook.active.append(row)
    content = BytesIO()
    workbook.save(content)
    return content.getvalue()


for label, table in TABLES.items():
    for kind, encode in (("tsv", as_tsv), ("xlsx", as_excel)):
        content = base64.b64encode(encode(table)).decode()
        print(f"{label}, {kind}")
        try:
            parsed = parse_workbook(
                ParseWorkbook(
                    collection_type="sample_sheet",
                    column_definitions=COLUMNS,
                    prefix_columns_type="URI",
                    content=content,
                )
            )
        except Exception as e:
            print("   refused:", type(e).__name__, e)
            continue
        for row in parsed.rows:
            print("  ", {key: value for key, value in row.items() if key != "url"})
        print("   log:", [entry.message for entry in parsed.parse_log if "workbook" not in entry.message.lower()])
