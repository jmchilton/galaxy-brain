"""Probes of pause and nested pass-through lineage. Not committed."""
import time
from collections import Counter

import pytest

from galaxy_test.base.populators import DatasetCollectionPopulator, DatasetPopulator, WorkflowPopulator
from ._framework import ApiTestCase

PAUSE = """
class: GalaxyWorkflow
inputs:
  mapped: {type: collection, collection_type: list}
outputs:
  result: {outputSource: sub/out}
steps:
  sub:
    in: {d: mapped}
    run:
      class: GalaxyWorkflow
      inputs:
        d: data
      outputs:
        out: {outputSource: after/out_file1}
      steps:
        before: {tool_id: cat1, in: {input1: d}}
        review: {type: pause, in: {input: before/out_file1}}
        after: {tool_id: cat1, in: {input1: review/output}}
"""
NESTED = """
class: GalaxyWorkflow
inputs:
  mapped: {type: collection, collection_type: list}
outputs:
  result: {outputSource: sub/out}
steps:
  sub:
    in: {d: mapped}
    run:
      class: GalaxyWorkflow
      inputs:
        d: data
      outputs:
        out: {outputSource: after/out_file1}
      steps:
        nested:
          in: {x: d}
          run:
            class: GalaxyWorkflow
            inputs: {x: data}
            outputs:
              passed: {outputSource: x}
              slow: {outputSource: split/split_output}
            steps:
              split: {tool_id: collection_split_on_column, in: {input1: x}}
              each: {tool_id: cat1, in: {input1: split/split_output}}
              collapse: {tool_id: multi_data_param, in: {f1: each/out_file1, f2: each/out_file1}}
        hold: {tool_id: multi_data_param, in: {f1: nested/slow, f2: nested/slow}}
        after:
          tool_id: cat1
          in: {input1: nested/passed, queries_0|input2: hold/out1}
"""
MULTI = """
class: GalaxyWorkflow
inputs:
  mapped: {type: collection, collection_type: list}
outputs:
  result: {outputSource: sub/out}
steps:
  sub:
    in: {d: mapped}
    run:
      class: GalaxyWorkflow
      inputs:
        d: data
      outputs:
        out: {outputSource: multi/out1}
      steps:
        a: {tool_id: cat1, in: {input1: d}}
        b: {tool_id: cat1, in: {input1: d}}
        multi:
          tool_id: multi_data_param
          in:
            f1: {source: [a/out_file1, b/out_file1]}
            f2: {source: [a/out_file1, b/out_file1]}
"""


class TestProbeLineage(ApiTestCase):
    @pytest.mark.parametrize("name", ["pause", "nested", "multi"])
    def test_probe(self, name):
        dp = DatasetPopulator(self.galaxy_interactor)
        cp = DatasetCollectionPopulator(self.galaxy_interactor)
        wp = WorkflowPopulator(self.galaxy_interactor)
        with dp.test_history() as history_id:
            r = cp.create_list_in_history(history_id, contents=[("X", "p\t1\nq\t2\n"), ("Y", "p\t4\n")], direct_upload=True, wait=True).json()
            inputs = {"mapped": {"src": "hdca", "id": r["output_collections"][0]["id"]}}
            wf_id = wp.upload_yaml_workflow({"pause": PAUSE, "nested": NESTED, "multi": MULTI}[name])
            inv_id = wp.invoke_workflow(wf_id, history_id=history_id, inputs=inputs, inputs_by="name").json()["id"]
            approved = False
            for _ in range(200):
                inv = wp.get_invocation(inv_id)
                if inv["state"] in ("failed", "completed", "cancelled"):
                    break
                if name == "pause" and not approved:
                    sub = next((s["subworkflow_invocation_id"] for s in inv["steps"] if s.get("subworkflow_invocation_id")), None)
                    if sub:
                        for s in wp.get_invocation(sub)["steps"]:
                            if s["workflow_step_label"] == "review" and s["action"] is None:
                                print("approve", self._put(f"invocations/{sub}/steps/{s['id']}", data={"action": True}, json=True).status_code)
                                approved = True
                time.sleep(1)
            dp.wait_for_history(history_id, assert_ok=False)
            jobs = Counter((j["tool_id"], j["state"]) for j in self._get(f"jobs?history_id={history_id}").json())
            shape = None
            if out := (inv.get("output_collections") or {}).get("result"):
                d = self._get(f"histories/{history_id}/contents/dataset_collections/{out['id']}").json()
                shape = (d["collection_type"], [(e["element_identifier"], dp.get_history_dataset_content(history_id, dataset_id=e["object"]["id"])) for e in d["elements"]])
            print("PROBE", name, inv["state"], inv["messages"], "jobs", dict(jobs), "out", shape, inv.get("outputs"))
