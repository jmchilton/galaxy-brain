"""What POST /api/tools/fetch and its job say when a download fails. Run from lib/galaxy_test/api/."""

import json
import threading
from http.server import (
    BaseHTTPRequestHandler,
    HTTPServer,
)

from galaxy_test.base.populators import DatasetPopulator
from ._framework import ApiTestCase

LIST = {"destination": {"type": "hdca"}, "collection_type": "list"}


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(504 if "bad" in self.path else 200)
        self.end_headers()
        self.wfile.write(b"1\t2\n")

    do_HEAD = do_GET

    def log_message(self, *args):
        pass


class TestFetchJobStates(ApiTestCase):
    def setUp(self):
        super().setUp()
        self.dataset_populator = DatasetPopulator(self.galaxy_interactor)
        self.server = HTTPServer(("127.0.0.1", 0), Handler)
        threading.Thread(target=self.server.serve_forever, daemon=True).start()

    def tearDown(self):
        self.server.shutdown()
        super().tearDown()

    def _item(self, name):
        return {"src": "url", "url": f"http://127.0.0.1:{self.server.server_port}/{name}", "name": name, "ext": "txt"}

    def _report(self, label, *targets):
        with self.dataset_populator.test_history() as history_id:
            response = self.dataset_populator.fetch(
                {"history_id": history_id, "targets": list(targets)}, assert_ok=False, wait=True
            )
            fetch = response.json()
            job = self.dataset_populator.get_job_details(fetch["jobs"][0]["id"], full=True).json()
            out = {
                "case": label,
                "response": {k: [o["name"] for o in fetch[k]] for k in ("outputs", "output_collections")},
                "job": {k: job.get(k) for k in ("state", "exit_code", "stderr", "job_messages")},
                "job_outputs": sorted(job["outputs"]) + sorted(job["output_collections"]),
                "contents": [],
            }
            for item in self._get(f"histories/{history_id}/contents", {"v": "dev"}).json():
                if item["history_content_type"] == "dataset":
                    d = self._get(f"histories/{history_id}/contents/{item['id']}").json()
                    out["contents"].append([d["name"], d["state"], d["misc_info"]])
                else:
                    c = self._get(f"dataset_collections/{item['id']}", {"instance_type": "history"}).json()
                    out["contents"].append(
                        [c["name"], c["populated_state"], c["populated_state_message"], c["element_count"]]
                    )
            print("RESULT " + json.dumps(out, indent=1))

    def test_states(self):
        good, bad = self._item("good"), self._item("bad")
        datasets = {"destination": {"type": "hdas"}}
        self._report("collection", {**LIST, "name": "c", "elements": [good, bad]})
        self._report("collection without a name", {**LIST, "elements": [good, bad]})
        self._report("datasets", {**datasets, "elements": [good, bad]})
        self._report(
            "two collections",
            {**LIST, "name": "good list", "elements": [good]},
            {**LIST, "name": "bad list", "elements": [bad]},
        )

    def test_archive_as_datasets(self):
        archive = {**self._item("bad.zip"), "elements_from": "archive"}
        self._report("archive as datasets", {"destination": {"type": "hdas"}, **archive})
