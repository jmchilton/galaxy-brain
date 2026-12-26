"""Throwaway probe: record what an invocation request leaves behind."""
import json
import os
import time
from json import dumps
from uuid import uuid4

from galaxy_test.base.populators import DatasetCollectionPopulator, DatasetPopulator, WorkflowPopulator
from galaxy_test.api._framework import ApiTestCase

OUT = os.environ["PROBE_OUT"]


def wf(inputs, steps="steps: []"):
    return f"class: GalaxyWorkflow\ninputs:\n{inputs}\n{steps}\n"


COLL = "  input1:\n    type: collection\n    collection_type: list"
RESULTS = []


class TestProbe(ApiTestCase):
    def setUp(self):
        super().setUp()
        self.dataset_populator = DatasetPopulator(self.galaxy_interactor)
        self.workflow_populator = WorkflowPopulator(self.galaxy_interactor)
        self.dataset_collection_populator = DatasetCollectionPopulator(self.galaxy_interactor)

    def _up(self, yaml, **kw):
        return self.workflow_populator.upload_yaml_workflow(yaml, **kw)

    def _case(self, name, yaml, inputs, request=None, up=None, raw=None, settle=False):
        workflow_id = self._up(yaml, **(up or {}))
        history_name = f"probe {uuid4()}"
        request = dict(request or {}, new_history_name=history_name)
        if raw:
            response = self.workflow_populator.invoke_workflow_raw(workflow_id, dict(raw, new_history_name=history_name))
        else:
            response = self.workflow_populator.invoke_workflow(workflow_id, inputs=inputs, request=request, inputs_by="name")
        body = response.json()
        histories = [h["name"].replace(history_name, "NAME") for h in self.dataset_populator.get_histories() if h["name"].startswith(history_name)]
        invocations = self.workflow_populator.workflow_invocations(workflow_id)
        r = dict(case=name, status=response.status_code, err_msg=body.get("err_msg") if isinstance(body, dict) else None, histories=histories, invocations=len(invocations))
        if settle and response.status_code == 200:
            body = body[0] if isinstance(body, list) else body
            states = []
            for _ in range(30):
                inv = self.workflow_populator.get_invocation(body["id"])
                if not states or states[-1] != inv["state"]:
                    states.append(inv["state"])
                if inv["state"] in ("failed", "cancelled", "completed"):
                    break
                time.sleep(1)
            r["states"] = states
            r["messages"] = inv.get("messages")
        RESULTS.append(r)
        with open(OUT, "w") as f:
            json.dump(RESULTS, f, indent=1)

    def test_matrix(self):
        dp, dcp = self.dataset_populator, self.dataset_collection_populator
        with dp.test_history() as history_id:
            hda = dp.new_dataset(history_id, wait=True)
            deleted = dp.new_dataset(history_id, wait=True)
            dp.delete_dataset(history_id, deleted["id"])
            pair = dcp.wait_for_fetched_collection(dcp.create_pair_in_history(history_id, wait=True).json())
            text_tool = wf("  parameter: text\n  d: data", "steps:\n  s:\n    tool_id: param_text_option\n    in:\n      text_param: parameter")
            text_only = wf("  parameter: text", "steps:\n  s:\n    tool_id: param_text_option\n    in:\n      text_param: parameter")
            self._case("text<-5 into tool", text_only, {"parameter": 5}, settle=True)
            self._case("text<-5 no steps", wf("  parameter: text"), {"parameter": 5}, settle=True)
            self._case("int<-abc into tool", wf("  parameter: integer", "steps:\n  s:\n    tool_id: param_text_option\n    in:\n      text_param: parameter"), {"parameter": "abc"}, settle=True)
            self._case("int<-abc", wf("  parameter: integer"), {"parameter": "abc"}, settle=True)
            self._case("bool<-maybe", wf("  parameter: boolean"), {"parameter": "maybe"}, settle=True)
            self._case("int<-5.0", wf("  parameter: integer"), {"parameter": 5.0}, settle=True)
            self._case("restrictions", wf('  parameter:\n    type: text\n    restrictions: ["a", "b"]'), {"parameter": "c"}, settle=True)
            self._case("deleted dataset", wf("  input1: data"), {"input1": {"src": "hda", "id": deleted["id"]}}, settle=True)
            self._case("dataset for collection", wf(COLL), {"input1": {"src": "hda", "id": hda["id"]}}, settle=True)
            self._case("url for collection", wf(COLL), {"input1": {"src": "url", "url": "base64://MSAyIDM=", "ext": "txt"}}, settle=True)
            self._case("paired for list", wf(COLL), {"input1": {"src": "hdca", "id": pair["id"]}}, settle=True)
            self._case("paired for untyped", wf("  input1: collection"), {"input1": {"src": "hdca", "id": pair["id"]}}, settle=True)
            self._case("missing dataset", wf("  input1: data"), {"input1": {"src": "hda", "id": dp.galaxy_interactor.api_key and hda["id"][:-2] + "00"}})
            self._case("bad sample sheet", wf(COLL), {"input1": {"class": "Collection", "collection_type": "list", "rows": {"el1": ["a"]}, "elements": [{"class": "File", "identifier": "el1", "url": "base64://MSAyIDM=", "ext": "txt"}]}})
            rx = wf('  parameter:\n    type: text\n    validators:\n      - type: regex\n        expression: "^[A-Z]+$"\n        message: Upper case letters only')
            self._case("batch entry 2 invalid", rx, {"parameter": {"batch": True, "values": ["UPPER", "lower"]}}, {"batch": True}, up=dict(client_convert=False))
            self._case("single regex invalid", rx, {"parameter": "lower"}, up=dict(client_convert=False))
            self._case("batch values, no batch flag", wf("  parameter: text"), {"parameter": {"batch": True, "values": ["a", "b"]}})
            self._case("replacement param not a string", wf("  parameter: text"), {"parameter": "a"}, {"replacement_params": {"x": 5}})
            self._case("invalid step parameter", 'class: GalaxyWorkflow\nsteps:\n  validation:\n    tool_id: validation_repeat\n    state:\n      r2:\n        - text: "abd"\n', None, raw=dict(parameters=dumps(dict(validation_repeat={"r2_0|text": ""}))))
            self._case("unknown landing", wf("  parameter: text"), {"parameter": "a"}, {"landing_uuid": str(uuid4())})
            # stored type of untyped collection inputs
            workflow_id = self._up(wf("  input1: collection"))
            state = json.loads(self.workflow_populator.download_workflow(workflow_id)["steps"]["0"]["tool_state"])
            RESULTS.append(dict(case="stored type of untyped collection", collection_type=state.get("collection_type")))
            with open(OUT, "w") as f:
                json.dump(RESULTS, f, indent=1)
