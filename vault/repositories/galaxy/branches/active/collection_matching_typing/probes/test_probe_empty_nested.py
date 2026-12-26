import json

import pytest

from galaxy_test.base.populators import DatasetCollectionPopulator, DatasetPopulator, WorkflowPopulator
from ._framework import ApiTestCase

WF = """
class: GalaxyWorkflow
inputs:
  outer_input:
    type: collection
    collection_type: {ctype}
steps:
  nested:
    in:
      inner_input: outer_input
    run:
      class: GalaxyWorkflow
      inputs:
        inner_input:
          type: collection
          collection_type: {inner}
      outputs:
        inner_out:
          outputSource: tool_step/out1
      steps:
        tool_step:
          tool_id: {tool}
          in:
            f1: inner_input
"""


class TestProbeApi(ApiTestCase):
    @pytest.mark.parametrize("empty", [True, False])
    @pytest.mark.parametrize("ctype,inner,tool", [
        ("list:list:paired", "paired", "collection_paired_test"),
        ("list:list", "paired_or_unpaired", "collection_paired_or_unpaired"),
    ])
    def test_probe(self, ctype, inner, tool, empty):
        dp = DatasetPopulator(self.galaxy_interactor)
        cp = DatasetCollectionPopulator(self.galaxy_interactor)
        wp = WorkflowPopulator(self.galaxy_interactor)
        with dp.test_history() as history_id:
            resp = cp.create_nested_collection(history_id, ctype, element_identifiers=[] if empty else None)
            hdca = resp.json()
            wf_id = wp.upload_yaml_workflow(WF.format(ctype=ctype, inner=inner, tool=tool))
            r = wp.invoke_workflow(wf_id, history_id=history_id, inputs={"outer_input": {"src": "hdca", "id": hdca["id"]}}, inputs_by="name")
            inv_id = r.json()["id"]
            wp.wait_for_invocation(wf_id, inv_id, assert_ok=False)
            import time
            for _ in range(60):
                inv = wp.get_invocation(inv_id)
                if inv["state"] in ("scheduled", "failed", "completed", "cancelled"):
                    break
                time.sleep(1)
            print("PROBE", ctype, "->", inner, "empty" if empty else "nonempty", inv["state"], json.dumps(inv["messages"]))
