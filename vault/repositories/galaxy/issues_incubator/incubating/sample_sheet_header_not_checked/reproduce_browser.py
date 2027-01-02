"""Give the sample sheet form of a workflow tables with and without a header line, and see what Galaxy stores.

Copy to lib/galaxy_test/selenium/test_sheet_headers.py in a Galaxy worktree and run it as an E2E test
(Playwright, `-s`). It prints what the sheet shows, the messages, and what Galaxy stored. It asserts nothing.
"""

from selenium.webdriver.common.keys import Keys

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
      name: Condition
      optional: false
    - type: string
      name: Batch
      optional: false
    - type: int
      name: Replicate
      optional: false
steps:
  as_table:
    tool_id: __SAMPLE_SHEET_TO_TABULAR__
    in:
      input: input1
"""
HEADER = ["URI", "Element identifier", "Condition", "Batch", "Replicate"]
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
const file = new DataTransfer();
file.items.add(new File([arguments[0]], arguments[1], { type: 'text/plain' }));
const target = input.matches('input') ? input : input.querySelector('input');
target.files = file.files;
target.dispatchEvent(new Event('change', { bubbles: true }));
"""
MESSAGES = """
return Array.from(document.querySelectorAll('.sample-sheet-collection-creator .alert, .sample-sheet-collection-creator .g-alert, .toast, .g-toast, .b-toast'))
  .map((e) => e.innerText.trim()).filter(Boolean);
"""
FOCUS = """
const e = document.activeElement;
const cell = e.closest('[col-id]');
return cell ? cell.closest('[row-index]').getAttribute('row-index') + '/' + cell.getAttribute('col-id') : e.tagName;
"""


class TestSheetHeaders(SeleniumTestCase, RunsWorkflows):
    ensure_registered = True

    def _link(self, name):
        content = name if len(name) % 3 else name + "\n"  # the path is only ignored after base64 padding
        return f"{self.dataset_populator.base64_url_for_string(content)}/{name}.txt"

    def _rows(self):
        samples = [("wt_1", "wt", "monday", "1"), ("wt_2", "wt", "friday", "2"), ("mut_1", "mut", "monday", "1")]
        return [[self._link(s[0]), *s] for s in samples]

    @staticmethod
    def _text(rows, separator="\t"):
        return "\n".join(separator.join(row) for row in rows) + "\n"

    def _open(self, collection_type="sample_sheet"):
        self.history_id = self.current_history_id()
        workflow_id = self.workflow_populator.upload_yaml_workflow(WORKFLOW % collection_type)
        self.workflow_run_with_id(workflow_id)
        workflow_run = self.components.workflow_run
        workflow_run.input._(label="input1").upload.wait_for_and_click()
        self.sheet = workflow_run.input.sample_sheet
        self.sheet._.wait_for_present()
        self.sleep_for(self.wait_types.UX_RENDER)

    def _source(self, source):
        self.sheet.data_import_source_from(source=source).wait_for_and_click()
        self.sheet.wizard_next_button.wait_for_and_click()

    def _paste(self, text):
        self._source("pasted_table")
        self.sheet.paste_table_textarea.wait_for_visible()
        self.execute_script(PASTE, text)
        self.sleep_for(self.wait_types.UX_TRANSITION)

    def _upload(self, text, name="samples.tsv"):
        self.execute_script(UPLOAD, text, name)
        self.sleep_for(self.wait_types.UX_TRANSITION)

    def _next(self):
        self.sheet.wizard_next_button.wait_for_and_click()
        self.sleep_for(self.wait_types.UX_TRANSITION)

    def _show(self, label):
        self.sleep_for(self.wait_types.UX_TRANSITION)
        print(f"\nCASE {label}")
        for row in self.execute_script(SHEET):
            print("   sheet:", [cell if len(cell) < 60 else cell[:12] + "..." + cell[-12:] for cell in row])
        print("   messages:", self.execute_script(MESSAGES))
        self.screenshot(label)

    def _describe(self, collection):
        rval = []
        for element in collection["elements"]:
            if element["element_type"] == "dataset_collection":
                value = self._describe(element["object"])
            else:
                value = self.dataset_populator.get_history_dataset_content(
                    self.history_id, dataset_id=element["object"]["id"], assert_ok=False
                ).strip()[:80]
            rval.append(f"{element['element_identifier']!r} {element.get('columns') or ''} = {value}")
        return rval

    def _import(self, label, hid=1):
        self._next()
        self.sheet.collection_created_message.wait_for_visible()
        self.dataset_populator.wait_for_history(self.history_id, assert_ok=False)
        print("   messages after Import:", self.execute_script(MESSAGES))
        self.screenshot(f"{label}_imported")
        hdca = self.dataset_populator.get_history_collection_details(
            self.history_id, hid=hid, wait=False, assert_ok=False
        )
        print("   stored:", hdca["populated_state"])
        for element in self._describe(hdca):
            print("      ", element)

    @selenium_test
    @managed_history
    def test_upload_without_header(self):
        self._open()
        self._upload(self._text(self._rows()))
        self._show("upload_without_header")
        self._import("upload_without_header")

    @selenium_test
    @managed_history
    def test_upload_other_order(self):
        self._open()
        rows = [HEADER] + self._rows()
        self._upload(self._text([[r[0], r[1], r[3], r[2], r[4]] for r in rows]))
        self._show("upload_other_order")
        self._import("upload_other_order")

    @selenium_test
    @managed_history
    def test_upload_other_name(self):
        self._open()
        self._upload(self._text([["URI", "Element identifier", "Group", "Batch", "Replicate"]] + self._rows()))
        self._show("upload_other_name")

    @selenium_test
    @managed_history
    def test_upload_spaces(self):
        self._open()
        self._upload(self._text([["URI", "Name", "Condition", "Batch", "Replicate"]] + self._rows(), " "))
        self._show("upload_spaces")

    @selenium_test
    @managed_history
    def test_paste_without_header(self):
        self._open()
        self._paste(self._text(self._rows()))
        self._show("paste_without_header_pasted")
        self._next()
        self._show("paste_without_header")
        self._import("paste_without_header")

    @selenium_test
    @managed_history
    def test_paste_other_order(self):
        self._open()
        rows = [HEADER] + self._rows()
        self._paste(self._text([[r[0], r[1], r[3], r[2], r[4]] for r in rows]))
        self._show("paste_other_order")

    @selenium_test
    @managed_history
    def test_paste_pairs_without_header(self):
        self._open("sample_sheet:paired")
        names = [("wt_1", "wt"), ("wt_2", "wt"), ("mut_1", "mut")]
        rows = [[self._link(f"{n}_R1"), self._link(f"{n}_R2"), n, c, "monday", "1"] for n, c in names]
        self._paste(self._text(rows))
        self._next()
        self._show("paste_pairs_without_header")
        self._next()
        self._show("paste_pairs_without_header_next")

    def _dataset_as_table(self, rows, label):
        # As a link, because content that starts with a link would be fetched.
        content = self.dataset_populator.base64_url_for_string(self._text(rows))
        self.dataset_populator.new_dataset(
            self.current_history_id(), content=content, file_type="tabular", name="samples", wait=True
        )
        self._open()
        self._source("dataset_as_table")
        self.sleep_for(self.wait_types.UX_TRANSITION)
        self.wait_for_selector_clickable(".selection-dialog-modal tbody tr").click()
        self.sleep_for(self.wait_types.UX_TRANSITION)
        self._next()
        self._show(label)

    @selenium_test
    @managed_history
    def test_dataset_without_header(self):
        self._dataset_as_table(self._rows(), "dataset_without_header")
        self._import("dataset_without_header", hid=2)

    @selenium_test
    @managed_history
    def test_dataset_with_header(self):
        self._dataset_as_table([HEADER] + self._rows(), "dataset_with_header")

    @selenium_test
    @managed_history
    def test_tab_and_back(self):
        self._open()
        self._paste(self._text([[self._link(n)] for n in ("a", "b", "c", "d")]))
        self._next()
        self.sheet.grid_cell(row_index=0, column_name="Condition").wait_for_and_click()
        for text in ("wt", "monday", "1", "mut", "friday", "2"):
            self.send_keys_to_page(text)
            self.send_keys_to_page(Keys.TAB)
            self.sleep_for(self.wait_types.UX_RENDER)
            print("   typed", text, "focus now at", self.execute_script(FOCUS), self.execute_script(MESSAGES))
        self._show("tab_overwrites_name")
        self.wait_for_selector_clickable(".wizard-actions .go-back-btn").click()
        self.sleep_for(self.wait_types.UX_TRANSITION)
        print("   pasted text after Back:", repr(self.execute_script("return document.querySelector('.paste-data textarea').value")))
        self._show("back")
        self._next()
        self._show("back_and_next")

    @selenium_test
    @managed_history
    def test_empty_required_text(self):
        self._open()
        self._paste(self._text([[self._link(n)] for n in ("a", "b")]))
        self._next()
        self._show("empty_required_text")
        self._import("empty_required_text")
