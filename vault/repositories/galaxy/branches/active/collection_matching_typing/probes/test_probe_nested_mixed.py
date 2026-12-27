"""Subworkflow mapped over a list; inside it a nested subworkflow maps a dataset input over a
produced list and takes a produced pair whole. Compare an empty and a non-empty outer list."""
import time
from collections import Counter

import pytest

from galaxy_test.base.populators import DatasetCollectionPopulator, DatasetPopulator, WorkflowPopulator
from ._framework import ApiTestCase

WF = """
class: GalaxyWorkflow
inputs:
  outer_input:
    type: collection
    collection_type: list
steps:
  middle:
    in:
      d: outer_input
    run:
      class: GalaxyWorkflow
      inputs:
        d: data
      steps:
        split:
          tool_id: collection_split_on_column
          in:
            input1: d
        pair:
          tool_id: collection_creates_pair
          in:
            input1: d
        nested:
          in:
            a: split/split_output
            b: pair/paired_output
          run:
            class: GalaxyWorkflow
            inputs:
              a: data
              b:
                type: collection
                collection_type: paired
            steps:
              on_a:
                tool_id: cat1
                in:
                  input1: a
{on_b}
"""
# One pair, used both ways: mapped over by a dataset input and taken whole.
WF_PAIR = """
class: GalaxyWorkflow
inputs:
  outer_input:
    type: collection
    collection_type: list:paired
steps:
  middle:
    in:
      p: outer_input
    run:
      class: GalaxyWorkflow
      inputs:
        p:
          type: collection
          collection_type: paired
      steps:
        nested:
          in:
            a: p
            b: p
          run:
            class: GalaxyWorkflow
            inputs:
              a: data
              b:
                type: collection
                collection_type: paired
            steps:
              on_a:
                tool_id: cat1
                in:
                  input1: a
{on_b}
"""
ON_B = """              on_b:
                tool_id: collection_paired_test
                in:
                  f1: b
"""


class TestProbeApi(ApiTestCase):
    @pytest.mark.parametrize("empty", [True, False])
    @pytest.mark.parametrize("use_b", [True, False])
    @pytest.mark.parametrize("shape", ["list", "list:paired"])
    def test_probe(self, shape, use_b, empty):
        dp = DatasetPopulator(self.galaxy_interactor)
        cp = DatasetCollectionPopulator(self.galaxy_interactor)
        wp = WorkflowPopulator(self.galaxy_interactor)
        with dp.test_history() as history_id:
            if empty:
                hdca = cp.create_nested_collection(history_id, shape, element_identifiers=[]).json()
            elif shape == "list":
                hdca = cp.create_list_in_history(
                    history_id, contents=["x\t1\ny\t2\n", "x\t3\ny\t4\n"], direct_upload=False, wait=True
                ).json()
            else:
                hdca = cp.create_list_of_pairs_in_history(history_id, wait=True).json()
                hdca = hdca["outputs"][0] if "outputs" in hdca and hdca["outputs"] else hdca.get("output_collections", [hdca])[0]
            wf = (WF if shape == "list" else WF_PAIR).format(on_b=ON_B if use_b else "")
            wf_id = wp.upload_yaml_workflow(wf)
            r = wp.invoke_workflow(
                wf_id, history_id=history_id, inputs={"outer_input": {"src": "hdca", "id": hdca["id"]}}, inputs_by="name"
            )
            inv_id = r.json()["id"]
            for _ in range(180):
                inv = wp.get_invocation(inv_id)
                if inv["state"] in ("failed", "completed", "cancelled"):
                    break
                time.sleep(1)
            dp.wait_for_history(history_id, assert_ok=False)
            nested, todo = [], [inv]
            while todo:
                for step in todo.pop()["steps"]:
                    if step.get("subworkflow_invocation_id"):
                        sub = wp.get_invocation(step["subworkflow_invocation_id"])
                        nested.append((sub["state"], [m.get("details") for m in sub["messages"]]))
                        todo.append(sub)
            jobs = Counter(
                (j["tool_id"], j["state"])
                for j in self._get(f"jobs?history_id={history_id}").json()
                if j["tool_id"] in ("cat1", "collection_paired_test")
            )
            print(
                "PROBE", shape, "use_b", use_b, "empty" if empty else "nonempty", inv["state"],
                [m.get("details") for m in inv["messages"]], "nested", nested, "jobs", dict(jobs),
            )
