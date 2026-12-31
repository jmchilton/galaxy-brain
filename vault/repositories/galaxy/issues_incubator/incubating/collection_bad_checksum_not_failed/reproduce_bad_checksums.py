import hashlib
import json
from base64 import b64encode

from galaxy_test.base.populators import DatasetPopulator, DatasetCollectionPopulator
from galaxy_test.api._framework import ApiTestCase

FWD, REV = b"forward\n", b"reverse\n"
MD5 = hashlib.md5(FWD).hexdigest()


def u(b):
    return "base64://" + b64encode(b).decode()


def el(name, content, md5=True):
    e = {"src": "url", "url": u(content), "name": name, "ext": "txt"}
    if md5:
        e["MD5"] = MD5
    return e


class TestF32(ApiTestCase):
    def setUp(self):
        super().setUp()
        self.dataset_populator = DatasetPopulator(self.galaxy_interactor)

    def _go(self, label, target, downstream=False, **extra):
        with self.dataset_populator.test_history() as h:
            r = self.dataset_populator.fetch({"history_id": h, "targets": [target], **extra}, assert_ok=False, wait=True)
            out = {"label": label, "status": r.status_code}
            job = r.json()["jobs"][0]["id"]
            j = self.dataset_populator.get_job_details(job, full=True).json()
            out["job"] = j["state"]
            contents = self._get(f"histories/{h}/contents", {"v": "dev", "view": "summary"}).json()
            for c in contents:
                if c["history_content_type"] == "dataset_collection":
                    d = self._get(f"histories/{h}/contents/dataset_collections/{c['id']}").json()
                    out["hdca"] = {k: d.get(k) for k in ("populated", "populated_state", "populated_state_message", "element_count")}
                    if downstream:
                        inputs = {"input1": {"batch": True, "values": [{"src": "hdca", "id": d["id"]}]}}
                        resp = self.dataset_populator.run_tool_raw("cat1", inputs, h)
                        self.dataset_populator.wait_for_history_jobs(h, assert_ok=False)
                        out["cat1"] = [self.dataset_populator.get_job_details(x["id"]).json()["state"] for x in resp.json().get("jobs", [])]
            out["datasets"] = []
            for c in self._get(f"histories/{h}/contents", {"v": "dev", "types": "dataset"}).json():
                if c["history_content_type"] == "dataset":
                    d = self._get(f"histories/{h}/contents/{c['id']}").json()
                    out["datasets"].append({k: d.get(k) for k in ("name", "state", "file_size", "extension", "misc_info", "hashes")})
            print("F32 " + json.dumps(out))

    def test_all(self):
        lst = {"destination": {"type": "hdca"}, "collection_type": "list", "name": "c"}
        pair = {"name": "s1", "elements": [el("forward", FWD), el("reverse", REV)]}
        self._go("list:paired one md5", {**lst, "collection_type": "list:paired", "elements": [pair]}, downstream=True)
        self._go("list bad md5", {**lst, "elements": [el("good", FWD), el("bad", REV)]}, downstream=True)
        self._go("list bad md5 allow_failed", {**lst, "elements": [el("good", FWD), el("bad", REV)]}, allow_failed_collections=True)
        self._go("list bad download", {**lst, "elements": [el("good", FWD), {"src": "url", "url": "http://127.0.0.1:9/x", "name": "bad", "ext": "txt"}]})
        self._go("single bad md5", {"destination": {"type": "hdas"}, "elements": [el("bad", REV)]})
