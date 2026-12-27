"""Probes of whole collections inside mapped-over subworkflows. Not committed."""
import time
from collections import Counter

import pytest

from galaxy_test.base.populators import DatasetCollectionPopulator, DatasetPopulator, WorkflowPopulator
from ._framework import ApiTestCase

REDUCE = """
class: GalaxyWorkflow
inputs:
  mapped: {type: collection, collection_type: list}
  whole: {type: collection, collection_type: list}
outputs:
  result: {outputSource: sub/out}
steps:
  sub:
    in: {d: mapped, l: whole}
    run:
      class: GalaxyWorkflow
      inputs:
        d: data
        l: {type: collection, collection_type: list}
      outputs:
        out: {outputSource: multi/out1}
      steps:
        multi:
          tool_id: multi_data_param
          in: {f1: l, f2: l}
"""
COLLAPSE = """
class: GalaxyWorkflow
inputs:
  mapped: {type: collection, collection_type: list}
  whole: {type: collection, collection_type: list}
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
        split:
          tool_id: collection_split_on_column
          in: {input1: d}
        copy_each:
          tool_id: cat1
          in: {input1: split/split_output}
        multi:
          tool_id: multi_data_param
          in: {f1: copy_each/out_file1, f2: copy_each/out_file1}
"""
PAIRS = """
class: GalaxyWorkflow
inputs:
  pairs: {type: collection, collection_type: 'list:paired'}
outputs:
  result: {outputSource: middle/out}
steps:
  middle:
    in: {p: pairs}
    run:
      class: GalaxyWorkflow
      inputs:
        p: {type: collection, collection_type: paired}
      outputs:
        out: {outputSource: nested/out}
      steps:
        nested:
          in: {a: p, b: p}
          run:
            class: GalaxyWorkflow
            inputs:
              a: data
              b: {type: collection, collection_type: paired}
            outputs:
              out: {outputSource: on_b/out1}
            steps:
              on_a: {tool_id: cat1, in: {input1: a}}
              on_b: {tool_id: collection_paired_test, in: {f1: b}}
"""
PAIRS_ONLY = """
class: GalaxyWorkflow
inputs:
  pairs: {type: collection, collection_type: 'list:paired'}
outputs:
  result: {outputSource: middle/out}
steps:
  middle:
    in: {p: pairs}
    run:
      class: GalaxyWorkflow
      inputs:
        p: {type: collection, collection_type: paired}
      outputs:
        out: {outputSource: nested/out}
      steps:
        nested:
          in: {b: p}
          run:
            class: GalaxyWorkflow
            inputs:
              b: {type: collection, collection_type: paired}
            outputs:
              out: {outputSource: on_b/out1}
            steps:
              on_b: {tool_id: collection_paired_test, in: {f1: b}}
"""


class TestProbeWhole(ApiTestCase):
    @pytest.mark.parametrize("name", ["collapse", "reduce", "pairs", "pairs_only"])
    def test_probe(self, name):
        dp = DatasetPopulator(self.galaxy_interactor)
        cp = DatasetCollectionPopulator(self.galaxy_interactor)
        wp = WorkflowPopulator(self.galaxy_interactor)
        with dp.test_history() as history_id:
            def lst(contents):
                r = cp.create_list_in_history(history_id, contents=contents, direct_upload=True, wait=True).json()
                return {"src": "hdca", "id": r["output_collections"][0]["id"]}
            if name in ("reduce", "collapse"):
                inputs = {"mapped": lst([("X", "p\t1\nq\t2\nr\t3\n"), ("Y", "p\t4\ns\t5\n")]), "whole": lst([("P", "p"), ("Q", "q"), ("R", "r")])}
                wf = REDUCE if name == "reduce" else COLLAPSE
            else:
                h = [dp.new_dataset(history_id, content=c, wait=True)["id"] for c in "abcdef"]
                els = [{"name": f"s{i}", "src": "new_collection", "collection_type": "paired", "element_identifiers": [
                    {"name": "forward", "src": "hda", "id": h[2*i]}, {"name": "reverse", "src": "hda", "id": h[2*i+1]}]} for i in range(3)]
                c = cp.create_nested_collection(history_id, "list:paired", element_identifiers=els).json()
                inputs = {"pairs": {"src": "hdca", "id": c["id"]}}
                wf = PAIRS if name == "pairs" else PAIRS_ONLY
            wf_id = wp.upload_yaml_workflow(wf)
            inv_id = wp.invoke_workflow(wf_id, history_id=history_id, inputs=inputs, inputs_by="name").json()["id"]
            for _ in range(240):
                inv = wp.get_invocation(inv_id)
                if inv["state"] in ("failed", "completed", "cancelled"):
                    break
                time.sleep(1)
            dp.wait_for_history(history_id, assert_ok=False)
            jobs = Counter((j["tool_id"], j["state"]) for j in self._get(f"jobs?history_id={history_id}").json() if j["tool_id"] in ("cat1", "multi_data_param", "collection_paired_test"))
            shape = None
            if out := (inv.get("output_collections") or {}).get("result"):
                d = self._get(f"histories/{history_id}/contents/dataset_collections/{out['id']}").json()
                def walk(els):
                    return {e["element_identifier"]: (walk(e["object"]["elements"]) if e["element_type"] == "dataset_collection" else dp.get_history_dataset_content(history_id, dataset_id=e["object"]["id"])) for e in els}
                shape = (d["collection_type"], walk(d["elements"]))
            print("PROBE", name, inv["state"], [m.get("details") or m for m in inv["messages"]], "jobs", dict(jobs), "out", shape)
