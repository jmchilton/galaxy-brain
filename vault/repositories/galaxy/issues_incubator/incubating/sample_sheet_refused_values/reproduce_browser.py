"""Fill in sample sheets with values that their columns don't accept, and see what the form and Galaxy do.

Copy to lib/galaxy_test/selenium/test_sheet_values.py in a Galaxy worktree and run it as an E2E test
(Playwright, `-s`). It prints what the sheet shows, the messages, and what Galaxy stored. It asserts nothing.
"""

import json
import os

from selenium.webdriver.common.keys import Keys

from galaxy.selenium.navigates_galaxy import ColumnDefinition
from .framework import (
    managed_history,
    RunsWorkflows,
    selenium_test,
    SeleniumTestCase,
)

SHEET = """
return Array.from(document.querySelectorAll('.ag-center-cols-container [row-index]')).map(
  (row) => Array.from(row.querySelectorAll('[col-id]')).map(
    (c) => c.getAttribute('col-id') + '=' + (c.querySelector('input[type=checkbox]') ? '[checkbox]' : c.innerText.trim()))
);
"""
PASTE = """
const area = document.querySelector('.paste-data textarea');
area.value = arguments[0];
area.dispatchEvent(new Event('input'));
"""
MESSAGES = """
return Array.from(document.querySelectorAll('.sample-sheet-collection-creator .alert, .sample-sheet-collection-creator .g-alert, .toast, .g-toast, .b-toast'))
  .map((e) => e.innerText.trim()).filter(Boolean);
"""
BUSY = "return Boolean(document.querySelector('[data-description=\"collection importing\"]'));"

BATCH = {
    "name": "Batch",
    "type": "string",
    "optional": False,
    "validators": [{"type": "regex", "expression": "^batch_[0-9]+$", "message": "Write the batch as batch_1."}],
}
DOSE = {
    "name": "Dose",
    "type": "int",
    "optional": False,
    "validators": [{"type": "in_range", "min": 1, "max": 10}],
}
NOTE = {"name": "Note", "type": "string", "optional": False, "validators": [{"type": "length", "min": 1, "max": 5}]}


def column(name, type, **more):
    return {"name": name, "type": type, "optional": False, **more}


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


TO_REPRODUCE = """
class: GalaxyWorkflow
inputs:
  samples:
    type: collection
    collection_type: sample_sheet
    column_definitions:
    - name: Batch
      type: string
      optional: false
      validators:
      - type: regex
        expression: ^batch_[0-9]+$
        message: Write the batch as batch_1.
steps: {}
"""


class TestSheetValues(SeleniumTestCase, RunsWorkflows):
    ensure_registered = True

    def _link(self, name):
        content = name if len(name) % 3 else name + "\n"
        return f"{self.dataset_populator.base64_url_for_string(content)}/{name}.txt"

    def _open(self, *definitions):
        self._open_id(self.workflow_populator.upload_yaml_workflow(workflow(*definitions)))

    def _open_id(self, workflow_id, label="input1"):
        self.history_id = self.current_history_id()
        self.workflow_run_with_id(workflow_id)
        workflow_run = self.components.workflow_run
        workflow_run.input._(label=label).upload.wait_for_and_click()
        self.sheet = workflow_run.input.sample_sheet
        self.sheet._.wait_for_present()
        self.sleep_for(self.wait_types.UX_RENDER)

    def _next(self):
        self.sheet.wizard_next_button.wait_for_and_click()
        self.sleep_for(self.wait_types.UX_TRANSITION)

    def _source(self, source):
        self.sheet.data_import_source_from(source=source).wait_for_and_click()
        self._next()

    def _paste(self, rows):
        self._source("pasted_table")
        self.sheet.paste_table_textarea.wait_for_visible()
        self.execute_script(PASTE, "\n".join("\t".join(row) for row in rows) + "\n")
        self.sleep_for(self.wait_types.UX_TRANSITION)
        self._next()

    def _links(self):
        self._paste([[self._link("s1")], [self._link("s2")]])

    def _table(self, *rows):
        self._paste([["URI", "Element identifier", *rows[0]]] + [[self._link(r[0]), *r] for r in rows[1:]])

    def _type(self, row_index, name, text):
        cells = self.sheet.selectors
        parameter = "column_name" if "grid_cell" in cells else "column_identifier"
        cell = self.sheet.grid_cell if "grid_cell" in cells else self.sheet.cell
        cell(row_index=row_index, **{parameter: name}).wait_for_and_double_click()
        self.sleep_for(self.wait_types.UX_RENDER)
        self.send_keys_to_page(text)
        self.send_keys_to_page(Keys.ENTER)
        self.sleep_for(self.wait_types.UX_RENDER)
        print(f"   typed {text!r} in {name}; messages:", self.execute_script(MESSAGES))

    def _show(self, label):
        self.sleep_for(self.wait_types.UX_TRANSITION)
        for row in self.execute_script(SHEET):
            print("   sheet:", [cell for cell in row if not cell.startswith("url")])
        self.screenshot(label)

    def _import(self, label):
        self._next()
        for _ in range(60):
            self.sleep_for(self.wait_types.UX_TRANSITION)
            if not self.execute_script(BUSY) and self.execute_script(MESSAGES):
                break
        self.sleep_for(self.wait_types.UX_TRANSITION)
        print("   messages after Import:", self.execute_script(MESSAGES))
        self.screenshot(f"{label}_imported")
        for row in self.execute_script(SHEET):
            print("   sheet after Import:", [cell for cell in row if not cell.startswith("url")])
        self._stored()

    def _stored(self):
        hdcas = self.dataset_populator.get_history_contents_of_type(self.history_id, "dataset_collections")
        for hdca in [hdca for hdca in hdcas if hdca["collection_type"] == "sample_sheet"][-1:]:
            details = self.dataset_populator.get_history_collection_details(
                self.history_id, content_id=hdca["id"], wait=False, assert_ok=False
            )
            rows = {e["element_identifier"]: e.get("columns") for e in details["elements"]}
            print("   stored:", hdca["hid"], details["populated_state"], details["populated_state_message"], rows)
        jobs = self.dataset_populator.history_jobs_for_tool(self.history_id, "__DATA_FETCH__")
        for job in sorted(jobs, key=lambda job: job["create_time"])[-1:]:
            details = self.dataset_populator.get_job_details(job["id"], full=True).json()
            print("   job:", details["state"], [m.get("desc") for m in details["job_messages"] or []], repr(details["stderr"])[:200])

    # Values that a validator refuses

    def case_to_reproduce(self):
        """The workflow and the links of the proposal, word for word."""
        self._open_id(self.workflow_populator.upload_yaml_workflow(TO_REPRODUCE), label="samples")
        base = "https://raw.githubusercontent.com/galaxyproject/galaxy/dev/test-data"
        self._paste([[f"{base}/1.bed"], [f"{base}/2.bed"]])
        self._type(1, "Batch", "monday")
        self._show("to_reproduce")
        self._import("to_reproduce")

    def case_validators_typed(self):
        self._open(BATCH, DOSE, NOTE)
        self._links()
        for row in (0, 1):
            self._type(row, "Batch", "batch_1" if row == 0 else "monday")
            self._type(row, "Dose", "1" if row == 0 else "50")
            self._type(row, "Note", "ok" if row == 0 else "too long")
        self._show("validators_typed")
        self._import("validators_typed")

    def case_validators_table(self):
        self._open(BATCH)
        self._table(["Batch"], ["s1", "batch_1"], ["s2", "monday"])
        self._show("validators_table")
        self._import("validators_table")

    def case_validators_untouched(self):
        self._open(BATCH)
        self._links()
        self._show("validators_untouched")
        self._import("validators_untouched")

    def case_validators_existing(self):
        self.dataset_collection_populator.create_list_in_history(
            self.current_history_id(), contents=[("s1", "s1"), ("s2", "s2")], wait=True
        )
        self._open(BATCH)
        self._source("collection")
        lists = self.dataset_populator.get_history_contents_of_type(self.history_id, "dataset_collections")
        list_id = [hdca["id"] for hdca in lists if hdca["collection_type"] == "list"][-1]
        self.sheet.collection_selection(id=list_id).wait_for_and_click()
        self.sleep_for(self.wait_types.UX_TRANSITION)
        self._type(0, "Batch", "batch_1")
        self._type(1, "Batch", "monday")
        self._show("validators_existing")
        self._import("validators_existing")

    # Wrong values that come with a table

    def case_wrong_type_table(self):
        self._open(column("Replicate", "int"), column("Condition", "string", restrictions=["wt", "mut"]))
        self._table(["Replicate", "Condition"], ["s1", "1", "wt"], ["s2", "two", "control"])
        self._show("wrong_type_table")
        self._import("wrong_type_table")

    def case_restrictions_table(self):
        self._open(column("Condition", "string", restrictions=["wt", "mut"]))
        self._table(["Condition"], ["s1", "wt"], ["s2", "control"])
        self._show("restrictions_table")
        self._import("restrictions_table")

    # Required cells that are left alone

    def case_required_text_number(self):
        self._open(
            column("Condition", "string"), column("Replicate", "int"), column("Weight", "float"), column("Treated", "boolean")
        )
        self._links()
        self._show("required_text_number")
        self._import("required_text_number")

    def case_required_text_table(self):
        self._open(column("Condition", "string"))
        self._table(["Condition"], ["s1", "wt"], ["s2", ""])
        self._show("required_text_table")
        self._import("required_text_table")

    def case_required_restrictions(self):
        self._open(column("Condition", "string", restrictions=["wt", "mut"]))
        self._links()
        self._show("required_restrictions")
        self._import("required_restrictions")

    def case_required_identifier(self):
        self._open(column("Control", "element_identifier"))
        self._links()
        self._show("required_identifier")
        self._import("required_identifier")

    def case_required_editor(self):
        """Required columns made in the workflow editor, where only the name and the type are set."""
        name = self.workflow_create_new()
        editor = self.components.workflow_editor
        self.workflow_editor_add_input(item_name="data_collection_input")
        self.sleep_for(self.wait_types.UX_RENDER)
        editor.label_input.wait_for_and_send_keys("input1")
        editor.collection_type_input.wait_for_and_clear_and_send_keys("sample_sheet")
        self.workflow_editor_enter_column_definitions(
            [
                ColumnDefinition("Condition", "Condition of the sample", "Text"),
                ColumnDefinition("Replicate", "Number of the replicate", "Integer"),
                ColumnDefinition("Weight", "Weight of the sample", "Float"),
                ColumnDefinition("Treated", "Whether it was treated", "Boolean"),
            ]
        )
        self.screenshot("required_editor_columns")
        self.workflow_editor_click_save()
        self.sleep_for(self.wait_types.UX_TRANSITION)
        workflows = self.dataset_populator._get("workflows").json()
        workflow_id = [workflow["id"] for workflow in workflows if workflow["name"].endswith(name)][0]
        downloaded = self.workflow_populator.download_workflow(workflow_id)
        for definition in json.loads(downloaded["steps"]["0"]["tool_state"])["column_definitions"]:
            print("   editor:", {k: v for k, v in definition.items() if k != "description"})
        self._open_id(workflow_id)
        self._links()
        self._show("required_editor")
        self._import("required_editor")

    # Optional yes or no

    def case_optional_boolean_links(self):
        self._open(column("Treated", "boolean", optional=True))
        self._links()
        self._show("optional_boolean_links")
        self._import("optional_boolean_links")

    def case_optional_boolean_first_empty(self):
        self._open(column("Treated", "boolean", optional=True))
        self._table(["Treated"], ["s1", ""], ["s2", "true"])
        self._show("optional_boolean_first_empty")
        self._import("optional_boolean_first_empty")

    def case_optional_boolean_all_empty(self):
        self._open(column("Treated", "boolean", optional=True))
        self._table(["Treated"], ["s1", ""], ["s2", ""])
        self._show("optional_boolean_all_empty")
        self._type(0, "Treated", "true")
        self._show("optional_boolean_all_empty_typed")
        self._import("optional_boolean_all_empty")

    @selenium_test
    @managed_history
    def test_form(self):
        """All cases in one browser. CASES names those to run."""
        wanted = os.environ.get("CASES", "").split()
        for name in [name for name in dir(self) if name.startswith("case_")]:
            if not wanted or name[5:] in wanted:
                print(f"\nCASE {name[5:]}")
                try:
                    getattr(self, name)()
                except Exception as e:
                    print(f"   could not be run: {type(e).__name__} {str(e)[:400]}")
                    self.screenshot(f"{name}_broken")

    @selenium_test
    @managed_history
    def test_api(self):
        """POST /api/tools/fetch with a refused value: what is left, and when the reason is known."""
        self.history_id = self.current_history_id()
        for definition, value in [(BATCH, "monday"), (DOSE, 50), (column("Replicate", "int"), None), (column("A", "string"), "")]:
            target = {
                "destination": {"type": "hdca"},
                "collection_type": "sample_sheet",
                "name": "sheet",
                "column_definitions": [definition],
                "elements": [
                    {"name": "s1", "src": "url", "url": self._link("s1"), "ext": "txt", "row": [value]},
                ],
            }
            response = self.dataset_populator.fetch(
                {"history_id": self.history_id, "targets": [target]}, assert_ok=False, wait=False
            )
            print(f"\nAPI {definition['name']} {value!r}: {response.status_code} {response.json().get('err_msg')}")
            if response.status_code == 200:
                self.dataset_populator.wait_for_job(response.json()["jobs"][0]["id"], assert_ok=False)
            self._stored()
