"""What becomes of an empty list identifier, from the workbook to the finished collection.

Run with Galaxy's virtualenv, from the root of a Galaxy checkout (25.1 or later):

    PYTHONPATH=lib:test/unit/data/model python reproduce_empty_identifier.py
"""

import base64
import io
import os
from tempfile import mkdtemp

import openpyxl
from test_model_discovery import (
    _import_directory_to_history,
    _mock_app,
)

from galaxy.model import store
from galaxy.model.store.discover import persist_target_to_export_store
from galaxy.schema.fetch_data import TargetsAdapter
from galaxy.tools.fetch.workbooks import (
    parse,
    ParseFetchWorkbook,
)


def parse_sheet_with_merged_groups():
    workbook = openpyxl.Workbook()
    sheet = workbook.active
    sheet.append(["Outer List Identifier", "Inner List Identifier", "URI", "File type"])
    for group, sample in [("treated", "s1"), (None, "s2"), ("control", "s3"), (None, "s4")]:
        sheet.append([group, sample, f"https://example.org/{sample}.txt", "txt"])
    sheet.merge_cells("A2:A3")
    sheet.merge_cells("A4:A5")
    content = io.BytesIO()
    workbook.save(content)
    return parse(ParseFetchWorkbook(content=base64.b64encode(content.getvalue()).decode())).rows


def finished_collection(collection_type, elements):
    """The identifiers a collection has after the fetch job's results are stored."""
    work_directory = mkdtemp()
    with open(os.path.join(work_directory, "file"), "w") as f:
        f.write("x\n")
    target = {"destination": {"type": "hdca"}, "name": "c", "collection_type": collection_type, "elements": elements}
    app = _mock_app()
    export_directory = mkdtemp()
    with store.DirectoryModelExportStore(export_directory, serialize_dataset_objects=True) as export_store:
        persist_target_to_export_store(target, export_store, app.object_store, work_directory)
    history = _import_directory_to_history(app, export_directory, work_directory)
    return [
        (e.element_identifier, [c.element_identifier for c in e.child_collection.elements])
        if e.child_collection
        else e.element_identifier
        for e in history.active_dataset_collections[0].collection.elements
    ]


rows = parse_sheet_with_merged_groups()
print("parsed:", [(row["list_identifiers"], row["list_identifiers_1"]) for row in rows])

# The rule builder turns the empty cell into "" and nests the rows by group, see reproduce_rule_builder.test.js.
groups: dict[str, list[str]] = {}
for row in rows:
    groups.setdefault(row["list_identifiers"] or "", []).append(row["list_identifiers_1"])

request = [
    {
        "destination": {"type": "hdca"},
        "name": "c",
        "collection_type": "list:list",
        "elements": [
            {"name": group, "elements": [{"src": "url", "url": "https://example.org/a", "name": s} for s in samples]}
            for group, samples in groups.items()
        ],
    }
]
print("fetch request accepted:", [e.name for e in TargetsAdapter.validate_python(request)[0].elements])


def file(name):
    return {"filename": "file", "ext": "txt", "name": name}


print("list:list:", finished_collection("list:list", [{"name": g, "elements": [file(s) for s in ss]} for g, ss in groups.items()]))
print("list:", finished_collection("list", [file("s1"), file("")]))
