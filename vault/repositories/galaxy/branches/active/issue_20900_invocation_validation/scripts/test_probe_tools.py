"""Throwaway probe: what happens on dev after a bad value is accepted and reaches a tool."""
import json
import os
import time

from galaxy_test.api._framework import ApiTestCase
from galaxy_test.base.populators import DatasetCollectionPopulator, DatasetPopulator, WorkflowPopulator

OUT = os.environ["PROBE_OUT"]
RESULTS = []


class TestProbe(ApiTestCase):
    def setUp(self):
        super().setUp()
        self.dp = DatasetPopulator(self.galaxy_interactor)
        self.wp = WorkflowPopulator(self.galaxy_interactor)
        self.dcp = DatasetCollectionPopulator(self.galaxy_interactor)

    def _case(self, name, yaml, inputs):
        try:
            workflow_id = self.wp.upload_yaml_workflow(yaml, client_convert=False)
            history_id = self.dp.new_history(name)
            response = self.wp.invoke_workflow(workflow_id, inputs=inputs, history_id=history_id, inputs_by="name")
            body = response.json()
            r = dict(case=name, status=response.status_code)
            if response.status_code != 200:
                r["err_msg"] = body.get("err_msg")
            else:
                for _ in range(60):
                    inv = self.wp.get_invocation(body["id"])
                    if inv["state"] in ("failed", "cancelled", "completed"):
                        break
                    time.sleep(1)
                r["invocation"] = inv["state"]
                r["messages"] = inv.get("messages")
                jobs = self._get(f"jobs?invocation_id={body['id']}").json()
                r["jobs"] = [(j["tool_id"], j["state"]) for j in jobs]
                r["contents"] = [(d["name"], d.get("state") or d.get("populated_state")) for d in self._get(f"histories/{history_id}/contents").json()]
        except Exception as e:
            r = dict(case=name, error=repr(e)[:500])
        RESULTS.append(r)
        with open(OUT, "w") as f:
            json.dump(RESULTS, f, indent=1)

    def test_tools(self):
        def param(ptype, tool, name, extra=""):
            return f"class: GalaxyWorkflow\ninputs:\n  p:\n    type: {ptype}\n{extra}steps:\n  s:\n    tool_id: {tool}\n    in:\n      {name}: p\n"

        with self.dp.test_history() as history_id:
            hda = self.dp.new_dataset(history_id, wait=True)
            deleted = self.dp.new_dataset(history_id, wait=True)
            self.dp.delete_dataset(history_id, deleted["id"])
            pair = self.dcp.wait_for_fetched_collection(self.dcp.create_pair_in_history(history_id, wait=True).json())
            self._case("text<-5, text tool param", param("text", "param_text_option", "text_param"), {"p": 5})
            rx = '    validators:\n      - type: regex\n        expression: "^[A-Z]+$"\n        message: Upper case letters only\n'
            self._case("text+regex<-5", param("text", "param_text_option", "text_param", rx), {"p": 5})
            ln = '    validators:\n      - type: length\n        min: 1\n        max: 10\n'
            self._case("text+length<-5", param("text", "param_text_option", "text_param", ln), {"p": 5})
            self._case("integer<-abc, gx_int", param("integer", "gx_int", "parameter"), {"p": "abc"})
            self._case("integer<-5.5, gx_int", param("integer", "gx_int", "parameter"), {"p": 5.5})
            self._case("float<-abc, gx_float", param("float", "gx_float", "parameter"), {"p": "abc"})
            self._case("boolean<-maybe, gx_boolean", param("boolean", "gx_boolean", "parameter"), {"p": "maybe"})
            self._case("restricted<-c, gx_select", param("text", "gx_select", "parameter", '    restrictions: ["--ex1", "ex2"]\n'), {"p": "c"})
            self._case("color<-bad, gx_color", param("color", "gx_color", "parameter"), {"p": "#12345"})
            data = "class: GalaxyWorkflow\ninputs:\n  p: data\nsteps:\n  s:\n    tool_id: cat1\n    in:\n      input1: p\n"
            self._case("deleted dataset, cat1", data, {"p": {"src": "hda", "id": deleted["id"]}})
            coll = "class: GalaxyWorkflow\ninputs:\n  p:\n    type: collection\n    collection_type: %s\nsteps:\n  s:\n    tool_id: %s\n    in:\n      f1: p\n"
            self._case("dataset for paired, collection_paired_test", coll % ("paired", "collection_paired_test"), {"p": {"src": "hda", "id": hda["id"]}})
            self._case("dataset url for paired", coll % ("paired", "collection_paired_test"), {"p": {"src": "url", "url": "base64://MSAyIDM=", "ext": "txt"}})
            el = self.dcp.wait_for_fetched_collection(self.dcp.create_list_in_history(history_id, wait=True).json())
            self._case("list for paired, collection_paired_test", coll % ("paired", "collection_paired_test"), {"p": {"src": "hdca", "id": el["id"]}})
            self._case("pair for list, cat1", "class: GalaxyWorkflow\ninputs:\n  p:\n    type: collection\n    collection_type: list\nsteps:\n  s:\n    tool_id: cat1\n    in:\n      input1: p\n", {"p": {"src": "hdca", "id": pair["id"]}})
