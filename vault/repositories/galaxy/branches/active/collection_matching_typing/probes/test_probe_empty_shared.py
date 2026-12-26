import json
import time

import pytest

from galaxy_test.base.populators import DatasetCollectionPopulator, DatasetPopulator, WorkflowPopulator
from ._framework import ApiTestCase

WF = """
class: GalaxyWorkflow
inputs:
  mapped:
    type: collection
    collection_type: list
  shared:
    type: collection
    collection_type: list
steps:
  nested:
    in:
      item: mapped
      shared: shared
    run:
      class: GalaxyWorkflow
      inputs:
        item: data
        shared:
          type: collection
          collection_type: list
      outputs:
        inner_out:
          outputSource: tool_step/out1
      steps:
        tool_step:
          tool_id: multi_data_param
          in:
            f1: shared
            f2: {f2}
"""


class TestProbe2Api(ApiTestCase):
    @pytest.mark.parametrize("empty", [True, False])
    @pytest.mark.parametrize("f2", ["shared", "item"])
    def test_wf(self, f2, empty):
        dp = DatasetPopulator(self.galaxy_interactor)
        cp = DatasetCollectionPopulator(self.galaxy_interactor)
        wp = WorkflowPopulator(self.galaxy_interactor)
        with dp.test_history() as h:
            mapped = cp.create_nested_collection(h, "list", element_identifiers=[] if empty else None).json()
            shared = cp.create_nested_collection(h, "list").json()
            wf_id = wp.upload_yaml_workflow(WF.format(f2=f2))
            r = wp.invoke_workflow(wf_id, history_id=h, inputs={"mapped": {"src": "hdca", "id": mapped["id"]}, "shared": {"src": "hdca", "id": shared["id"]}}, inputs_by="name")
            inv_id = r.json()["id"]
            for _ in range(90):
                inv = wp.get_invocation(inv_id)
                if inv["state"] in ("scheduled", "failed", "completed", "cancelled"):
                    break
                time.sleep(1)
            jobs = dp.history_jobs_for_tool(h, "multi_data_param")
            print("\nPROBE f2=", f2, "empty" if empty else "nonempty", inv["state"], "jobs", len(jobs), "shared elements", shared["element_count"], json.dumps([m["details"] for m in inv["messages"]]))

    @pytest.mark.parametrize("other", ["list:paired", "list:list", "list"])
    def test_tool(self, other):
        dp = DatasetPopulator(self.galaxy_interactor)
        cp = DatasetCollectionPopulator(self.galaxy_interactor)
        with dp.test_history() as h:
            a = cp.create_nested_collection(h, "list", element_identifiers=[]).json()
            b = cp.create_nested_collection(h, other, element_identifiers=[]).json()
            v = lambda c: {"batch": True, "values": [{"src": "hdca", "id": c["id"]}]}
            r = dp.run_tool_raw("identifier_source", {"inputA": v(a), "inputB": v(b)}, h)
            body = r.json()
            print("\nPROBE tool empty list +empty", other, r.status_code, body.get("err_msg"), [c["collection_type"] for c in body.get("implicit_collections", [])])
