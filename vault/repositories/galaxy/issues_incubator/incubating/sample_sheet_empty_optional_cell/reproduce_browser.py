"""Import sample sheets with empty cells through the form of a workflow and the API, and see what Galaxy stores.

Copy to lib/galaxy_test/selenium/test_empty_cells.py in a Galaxy worktree and run it as an E2E test
(Playwright, `-s`). It prints what the sheet shows, the messages, and what Galaxy stored. It asserts nothing.
"""

import base64
import json
import os
from io import BytesIO

from openpyxl import Workbook
from selenium.webdriver.common.keys import Keys

from .framework import (
    managed_history,
    RunsWorkflows,
    selenium_test,
    SeleniumTestCase,
)

KINDS = {
    "int": ({"type": "int"}, "1"),
    "float": ({"type": "float"}, "1.5"),
    "boolean": ({"type": "boolean"}, "true"),
    "text": ({"type": "string"}, "a"),
    "suggestions": ({"type": "string", "suggestions": ["a", "b"]}, "a"),
    "restrictions": ({"type": "string", "restrictions": ["a", "b"]}, "a"),
    "validator": ({"type": "string", "validators": [{"type": "length", "min": 1}]}, "a"),
    "identifier": ({"type": "element_identifier"}, "s1"),
}
SHEET = """
return Array.from(document.querySelectorAll('.ag-center-cols-container [row-index]')).map(
  (row) => Array.from(row.querySelectorAll('[col-id]')).map((c) => c.getAttribute('col-id') + '=' + c.innerText.trim())
);
"""
PASTE = """
const area = document.querySelector('.paste-data textarea');
area.value = arguments[0];
area.dispatchEvent(new Event('input'));
"""
UPLOAD = """
const input = document.querySelector('[data-description="sample sheet workbook file input"]')
const bytes = Uint8Array.from(atob(arguments[0]), (c) => c.charCodeAt(0));
const file = new DataTransfer();
file.items.add(new File([bytes], arguments[1]));
const target = input.matches('input') ? input : input.querySelector('input');
target.files = file.files;
target.dispatchEvent(new Event('change', { bubbles: true }));
"""
MESSAGES = """
return Array.from(document.querySelectorAll('.sample-sheet-collection-creator .alert, .sample-sheet-collection-creator .g-alert, .toast, .g-toast, .b-toast'))
  .map((e) => e.innerText.trim()).filter(Boolean);
"""
BUSY = """
return Boolean(document.querySelector('[data-description="collection importing"]'));
"""


# As in the workflow that Galaxy's own browser tests build for ChIP-seq, with single files.
CHIPSEQ = [
    {"name": "Condition", "type": "string", "optional": False},
    {"name": "Replicate", "type": "int", "optional": False},
    {"name": "Control", "type": "element_identifier", "optional": True},
]


def workflow(*definitions):
    return f"""
class: GalaxyWorkflow
inputs:
  input1:
    type: collection
    collection_type: sample_sheet
    column_definitions: {json.dumps(definitions)}
steps:
  as_table:
    tool_id: __SAMPLE_SHEET_TO_TABULAR__
    in:
      input: input1
"""


def tsv(rows):
    return ("\n".join("\t".join(row) for row in rows) + "\n").encode()


def excel(rows):
    workbook = Workbook()
    for row in rows:
        workbook.active.append([cell or None for cell in row])
    content = BytesIO()
    workbook.save(content)
    return content.getvalue()


class TestEmptyCells(SeleniumTestCase, RunsWorkflows):
    ensure_registered = True

    def _link(self, name):
        content = name if len(name) % 3 else name + "\n"  # the path is only ignored after base64 padding
        return f"{self.dataset_populator.base64_url_for_string(content)}/{name}.txt"

    def _definition(self, kind, **more):
        return {"name": "Value", "optional": True, **KINDS[kind][0], **more}

    def _table(self, kind):
        header = ["URI", "Element identifier", "Value"]
        return [header, [self._link("s1"), "s1", KINDS[kind][1]], [self._link("s2"), "s2", ""]]

    def _open(self, *definitions):
        self.history_id = self.current_history_id()
        workflow_id = self.workflow_populator.upload_yaml_workflow(workflow(*definitions))
        self.workflow_run_with_id(workflow_id)
        workflow_run = self.components.workflow_run
        workflow_run.input._(label="input1").upload.wait_for_and_click()
        self.sheet = workflow_run.input.sample_sheet
        self.sheet._.wait_for_present()
        self.sleep_for(self.wait_types.UX_RENDER)

    def _source(self, source):
        self.sheet.data_import_source_from(source=source).wait_for_and_click()
        self._next()

    def _paste(self, rows):
        self._source("pasted_table")
        self.sheet.paste_table_textarea.wait_for_visible()
        self.execute_script(PASTE, tsv(rows).decode())
        self.sleep_for(self.wait_types.UX_TRANSITION)
        self._next()

    def _upload(self, content, name):
        self.execute_script(UPLOAD, base64.b64encode(content).decode(), name)
        self.sleep_for(self.wait_types.UX_TRANSITION)

    def _next(self):
        self.sheet.wizard_next_button.wait_for_and_click()
        self.sleep_for(self.wait_types.UX_TRANSITION)

    def _show(self, label):
        self.sleep_for(self.wait_types.UX_TRANSITION)
        print(f"\nCASE {label}")
        for row in self.execute_script(SHEET):
            print("   sheet:", [cell for cell in row if not cell.startswith("url")])
        self.screenshot(label)

    def _stored(self):
        """What the newest sample sheet of the history holds."""
        hdcas = self.dataset_populator.get_history_contents_of_type(self.history_id, "dataset_collections")
        for hdca in [hdca for hdca in hdcas if hdca["collection_type"] == "sample_sheet"][-1:]:
            details = self.dataset_populator.get_history_collection_details(
                self.history_id, content_id=hdca["id"], wait=False, assert_ok=False
            )
            rows = {e["element_identifier"]: e.get("columns") for e in details["elements"]}
            print("   stored:", hdca["hid"], details["populated_state"], details["populated_state_message"], rows)

    def _import(self, label):
        self._next()
        for _ in range(60):
            self.sleep_for(self.wait_types.UX_TRANSITION)
            messages = self.execute_script(MESSAGES)
            if not self.execute_script(BUSY) and messages:
                break
        self.sleep_for(self.wait_types.UX_TRANSITION)
        print("   messages after Import:", self.execute_script(MESSAGES))
        self.screenshot(f"{label}_imported")
        self._stored()
        self._jobs()

    def _jobs(self):
        jobs = self.dataset_populator.history_jobs_for_tool(self.history_id, "__DATA_FETCH__")
        for job in sorted(jobs, key=lambda job: job["create_time"])[-1:]:
            if job:
                details = self.dataset_populator.get_job_details(job["id"], full=True).json()
                print("   job:", details["state"], [m.get("desc") for m in details["job_messages"] or []], repr(details["stderr"])[:200])

    def _case_sources(self, source):
        self._open(self._definition("int"))
        table = self._table("int")
        if source == "paste":
            self._paste(table)
        elif source == "tsv":
            self._upload(tsv(table), "samples.tsv")
        else:
            self._upload(excel(table), "samples.xlsx")
        self._show(f"int_{source}")
        self._import(f"int_{source}")

    def case_tsv(self):
        self._case_sources("tsv")
        if self.sheet.collection_created_message.is_absent:
            self._fill_and_import_again()

    def _fill_and_import_again(self):
        self.sheet.grid_cell(row_index=1, column_name="Value").wait_for_and_double_click()
        self.send_keys_to_page("2")
        self.send_keys_to_page(Keys.ENTER)
        self._show("int_tsv_filled")
        self._import("int_tsv_filled")

    def case_chipseq(self):
        rows = [
            ["SRR5680995", "input", "1", ""],
            ["SRR5680996", "H3K4me3", "1", "SRR5680995"],
            ["SRR5680997", "H3K27me3", "1", "SRR5680995"],
        ]
        self._open(*CHIPSEQ)
        header = ["URI", "Element identifier", "Condition", "Replicate", "Control"]
        self._paste([header] + [[self._link(row[0]), *row] for row in rows])
        self._show("chipseq")
        self._import("chipseq")

    def case_to_reproduce(self):
        """The table of the proposal, word for word."""
        base = "https://raw.githubusercontent.com/galaxyproject/galaxy/dev/test-data"
        self._open(
            {"name": "Replicate", "type": "int", "optional": True},
            {"name": "Condition", "type": "string", "optional": False},
        )
        self._paste(
            [
                ["URI", "Element identifier", "Replicate", "Condition"],
                [f"{base}/1.bed", "wt_1", "1", "wt"],
                [f"{base}/2.bed", "mut_1", "", "mut"],
            ]
        )
        self._show("to_reproduce")
        self._import("to_reproduce")

    def case_paste_all_empty(self):
        self._open(self._definition("int"))
        table = self._table("int")
        table[1][2] = ""
        self._paste(table)
        self._show("int_all_empty")
        self._import("int_all_empty")

    def _case_kind(self, kind):
        self._open(self._definition(kind))
        self._paste(self._table(kind))
        self._show(f"{kind}_paste")
        self._import(f"{kind}_paste")

    def _case_links(self, kind, **more):
        """Only links, and nothing typed in the sheet."""
        self._open(self._definition(kind, **more))
        self._paste([[self._link("s1")], [self._link("s2")]])
        label = f"{kind}_links{'_' + '_'.join(more) if more else ''}"
        self._show(label)
        self._import(label)

    def case_dataset_as_table(self):
        content = self.dataset_populator.base64_url_for_string(tsv(self._table("int")[1:]).decode())
        self.dataset_populator.new_dataset(
            self.current_history_id(), content=content, file_type="tabular", name="samples", wait=True
        )
        self._open(self._definition("int"))
        self._source("dataset_as_table")
        self.sleep_for(self.wait_types.UX_TRANSITION)  # the list says "No entries." at first
        self.sleep_for(self.wait_types.UX_TRANSITION)
        self.wait_for_selector_clickable(".selection-dialog-modal tbody tr").click()
        self.sleep_for(self.wait_types.UX_TRANSITION)
        self._next()
        self._show("int_dataset")
        self._import("int_dataset")

    def case_existing_collection(self):
        """A sheet for a list that exists, and nothing typed in it. Its only files to drop are Excel files."""
        self.dataset_collection_populator.create_list_in_history(
            self.current_history_id(), contents=[("s1", "s1"), ("s2", "s2")], wait=True
        )
        self._open(self._definition("restrictions"))
        self._source("collection")
        lists = self.dataset_populator.get_history_contents_of_type(self.history_id, "dataset_collections")
        list_id = [hdca["id"] for hdca in lists if hdca["collection_type"] == "list"][-1]
        self.sheet.collection_selection(id=list_id).wait_for_and_click()
        self.sleep_for(self.wait_types.UX_TRANSITION)
        self._show("restrictions_collection")
        self._import("restrictions_collection")

    def _cases(self):
        yield "tsv", self.case_tsv
        yield "paste", lambda: self._case_sources("paste")
        yield "excel", lambda: self._case_sources("xlsx")
        yield "chipseq", self.case_chipseq
        yield "to_reproduce", self.case_to_reproduce
        yield "paste_all_empty", self.case_paste_all_empty
        for kind in [kind for kind in KINDS if kind != "int"]:
            yield f"paste_{kind}", lambda kind=kind: self._case_kind(kind)
        for kind in KINDS:
            yield f"links_{kind}", lambda kind=kind: self._case_links(kind)
        # What the workflow editor stores as the default of a new text column, and of a sample column.
        yield "links_restrictions_editor", lambda: self._case_links("restrictions", default_value="")
        yield "links_identifier_editor", lambda: self._case_links("identifier", default_value=None)
        yield "dataset_as_table", self.case_dataset_as_table
        yield "existing_collection", self.case_existing_collection

    @selenium_test
    @managed_history
    def test_form(self):
        """All cases in one browser, as each new one loads the client again. CASES names those to run."""
        wanted = os.environ.get("CASES", "").split()
        for name, case in self._cases():
            if not wanted or name in wanted:
                try:
                    case()
                except Exception as e:
                    print(f"\nCASE {name} could not be run: {type(e).__name__} {str(e)[:300]}")
                    self.screenshot(f"{name}_broken")

    @selenium_test
    @managed_history
    def test_api(self):
        self.history_id = self.current_history_id()
        datasets = [self.dataset_populator.new_dataset(self.history_id, content=c, wait=True) for c in ("s1", "s2")]
        for kind in KINDS:
            definitions = [self._definition(kind)]
            first = {"int": 1, "float": 1.5, "boolean": True}.get(kind, KINDS[kind][1])
            for value in ("", None):
                rows = {"s1": [first], "s2": [value]}
                payload = {
                    "name": "sheet",
                    "instance_type": "history",
                    "history_id": self.history_id,
                    "collection_type": "sample_sheet",
                    "element_identifiers": [
                        {"name": n, "src": "hda", "id": d["id"]} for n, d in zip(("s1", "s2"), datasets)
                    ],
                    "column_definitions": definitions,
                    "rows": rows,
                }
                response = self.dataset_populator._post("dataset_collections", payload, json=True)
                print(f"   API collection {kind} {value!r}:", response.status_code, response.json().get("err_msg"))
                elements = [
                    {"name": n, "src": "url", "url": self._link(n), "ext": "txt", "row": rows[n]} for n in rows
                ]
                target = {
                    "destination": {"type": "hdca"},
                    "collection_type": "sample_sheet",
                    "elements": elements,
                    "column_definitions": definitions,
                    "name": "sheet",
                }
                response = self.dataset_populator.fetch(
                    {"history_id": self.history_id, "targets": [target]}, assert_ok=False, wait=False
                )
                job = response.json()["jobs"][0]
                self.dataset_populator.wait_for_job(job["id"], assert_ok=False)
                details = self.dataset_populator.get_job_details(job["id"], full=True).json()
                print(
                    f"   API fetch {kind} {value!r}:",
                    response.status_code,
                    details["state"],
                    [m.get("desc") for m in details["job_messages"] or []],
                )
