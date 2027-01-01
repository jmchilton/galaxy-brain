"""Paste links into the sample sheet form of a workflow and import them without touching the sheet.

Copy to lib/galaxy_test/selenium/test_repeated_identifiers.py in a Galaxy worktree with a client build and run with
    GALAXY_TEST_DRIVER_BACKEND=playwright pytest -p no:asyncio -s lib/galaxy_test/selenium/test_repeated_identifiers.py
It prints what the sheet shows, the message after Import, and what Galaxy stored. It asserts nothing about them.
"""

from .framework import (
    managed_history,
    RunsWorkflows,
    selenium_test,
    SeleniumTestCase,
)

WORKFLOW = """
class: GalaxyWorkflow
inputs:
  input1:
    type: collection
    collection_type: %s
    column_definitions:
    - type: string
      name: condition
      default_value: none
      optional: false
steps:
  as_table:
    tool_id: __SAMPLE_SHEET_TO_TABULAR__
    in:
      input: input1
"""
TEXTAREA = ".paste-data textarea"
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


class TestRepeatedIdentifiers(SeleniumTestCase, RunsWorkflows):
    ensure_registered = True

    def _js(self, script, *args):
        run = getattr(self, "execute_script", None) or self.driver.execute_script  # 25.1 only has the driver's
        return run(script, *args)

    def _link(self, content, path):
        if len(content) % 3 == 0:
            content += "\n"  # the path is only ignored after base64 padding
        return f"{self.dataset_populator.base64_url_for_string(content)}/{path}"

    def _describe(self, history_id, collection):
        rval = []
        for element in collection["elements"]:
            if element["element_type"] == "dataset_collection":
                value = self._describe(history_id, element["object"])
            else:
                value = self.dataset_populator.get_history_dataset_content(
                    history_id, dataset_id=element["object"]["id"]
                ).strip()
            rval.append(f"{element['element_identifier']!r} {element.get('columns') or ''} = {value}")
        return rval

    def _import(self, label, collection_type, rows, conditions=()):
        history_id = self.current_history_id()
        workflow_id = self.workflow_populator.upload_yaml_workflow(WORKFLOW % collection_type)
        self.workflow_run_with_id(workflow_id)
        workflow_run = self.components.workflow_run
        workflow_run.input._(label="input1").upload.wait_for_and_click()
        sheet = workflow_run.input.sample_sheet
        sheet._.wait_for_present()
        sheet.data_import_source_from(source="pasted_table").wait_for_and_click()
        sheet.wizard_next_button.wait_for_and_click()
        sheet.paste_table_textarea.wait_for_visible()
        self._js(PASTE, "\n".join("\t".join(row) for row in rows))
        self.sleep_for(self.wait_types.UX_RENDER)
        sheet.wizard_next_button.wait_for_and_click()
        self.sleep_for(self.wait_types.UX_TRANSITION)
        for index, condition in enumerate(conditions):
            cell = sheet.grid_cell(row_index=index, column_name="condition")
            cell.wait_for_and_double_click()
            editor = sheet.grid_cell_input(row_index=index, column_name="condition")
            editor.wait_for_and_clear_and_send_keys(condition)
            self.send_enter(editor.wait_for_visible())
            self.sleep_for(self.wait_types.UX_RENDER)
        print(f"\nCASE {label}")
        for row in self._js(SHEET):
            print("   sheet:", row)
        self.screenshot(f"{label}_sheet")
        sheet.wizard_next_button.wait_for_and_click()
        print("   message:", sheet.collection_created_message.wait_for_visible().text)
        self.sleep_for(self.wait_types.UX_TRANSITION)
        self.screenshot(f"{label}_imported")
        self.dataset_populator.wait_for_history(history_id, assert_ok=False)
        hdca = self.dataset_populator.get_history_collection_details(history_id, hid=1, wait=False)
        print("   stored:", hdca["populated_state"], self._describe(history_id, hdca))
        contents = self.api_get(f"histories/{history_id}/contents?v=dev&limit=100")
        print(
            "   datasets:",
            [(c["hid"], c["name"], c["visible"]) for c in contents if c["history_content_type"] == "dataset"],
        )

    @selenium_test
    @managed_history
    def test_same_file_name(self):
        rows = [[self._link(s, f"{s}/quant.sf")] for s in ("s1", "s2")]
        self._import("same_file_name", "sample_sheet", rows, ["control", "treated"])

    @selenium_test
    @managed_history
    def test_same_file_name_gz(self):
        rows = [[self._link(s, f"{s}/reads.fq.gz")] for s in ("s1", "s2", "s4")]
        self._import("same_file_name_gz", "sample_sheet", rows, ["c1", "c2", "c3"])

    @selenium_test
    @managed_history
    def test_two_columns(self):
        rows = [[self._link(f"{s}F", f"{s}_1.fq"), self._link(f"{s}R", f"{s}_2.fq")] for s in ("s1", "s2", "s4")]
        self._import("two_columns", "sample_sheet:paired", rows, ["c1", "c2", "c3"])

    @selenium_test
    @managed_history
    def test_pairs_same_file_names(self):
        rows = [[self._link(f"{s}{d}", f"{s}/reads_{d}.fq")] for s in ("s1", "s2") for d in "12"]
        self._import("pairs_same_file_names", "sample_sheet:paired", rows, ["c1", "c2"])
