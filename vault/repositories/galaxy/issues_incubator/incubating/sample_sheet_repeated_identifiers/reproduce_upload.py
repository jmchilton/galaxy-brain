"""Upload two files with the same name straight into a list, from the Upload form (26.1 and later).

Copy to lib/galaxy_test/selenium/test_repeated_upload_names.py and run it like reproduce_browser.py.
"""

import os
import tempfile

from .framework import (
    managed_history,
    selenium_test,
    SeleniumTestCase,
)


class TestRepeatedUploadNames(SeleniumTestCase):
    ensure_registered = True

    def _report(self, label):
        history_id = self.current_history_id()
        self.history_panel_wait_for_hid_ok(1)
        self.screenshot(f"{label}_uploaded")
        hdca = self.dataset_populator.get_history_collection_details(history_id, hid=1)
        stored = [
            (
                e["element_identifier"],
                self.dataset_populator.get_history_dataset_content(history_id, dataset_id=e["object"]["id"]).strip(),
            )
            for e in hdca["elements"]
        ]
        contents = self.api_get(f"histories/{history_id}/contents?v=dev&limit=100")
        datasets = [(c["hid"], c["name"], c["visible"]) for c in contents if c["history_content_type"] == "dataset"]
        print(f"\nCASE {label}\n   stored: {hdca['populated_state']} {stored}\n   datasets: {datasets}")

    @selenium_test
    @managed_history
    def test_local_files(self):
        uploader = self.upload_context("local-file")
        directory = tempfile.mkdtemp()
        for sample in ("s1", "s2"):
            path = os.path.join(directory, sample, "quant.sf")
            os.mkdir(os.path.dirname(path))
            with open(path, "w") as f:
                f.write(f"{sample}\n")
            uploader.stage_local_file(path)
        uploader.to_list("Same name")
        self.screenshot("local_files_staged")
        uploader.start()
        self._report("local_files")

    @selenium_test
    @managed_history
    def test_links(self):
        links = [
            f"{self.dataset_populator.base64_url_for_string(sample)}/{sample}/quant.sf" for sample in ("s1", "s2")
        ]
        uploader = self.upload_context("paste-links").stage_paste_links([(link, None) for link in links])
        uploader.to_list("Same name")
        self.screenshot("links_staged")
        uploader.start()
        self._report("links")
