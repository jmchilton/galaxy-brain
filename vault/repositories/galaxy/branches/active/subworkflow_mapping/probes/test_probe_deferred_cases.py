"""Probes of map-over inside mapped-over subworkflows. Not committed."""
import json
import time
from collections import Counter

import pytest

from galaxy_test.base.populators import DatasetCollectionPopulator, DatasetPopulator, WorkflowPopulator
from ._framework import ApiTestCase

HEAD = """
class: GalaxyWorkflow
inputs:
  bools:
    type: collection
    collection_type: {bools_type}
  other:
    type: collection
    collection_type: {other_type}
  plain: data
outputs:
  result:
    outputSource: sub/out
steps:
  read:
    tool_id: param_value_from_file
    in:
      input1: bools
    state:
      param_type: boolean
  sub:
    in:
      d: bools
      l: {l_source}
      p: plain
      should_run: read/boolean_param
    {when}
    run:
      class: GalaxyWorkflow
      inputs:
        d: data
        l:
          type: collection
          collection_type: list
        p: data
        should_run: boolean
      outputs:
        out:
          outputSource: {out}
      steps:
{steps}
"""
COPY_D = """
        copy_d:
          tool_id: cat1
          in:
            input1: d
"""
CASES = {
    # A step takes the whole inner list, connected as a list input of the subworkflow.
    "whole_inner_list_input": dict(nested=True, l="bools", out="multi/out1", steps="""
        multi:
          tool_id: multi_data_param
          in:
            f1: l
            f2: l
"""),
    # The same, but the list is made of the outputs of an earlier step in the subworkflow.
    "whole_inner_list_from_step": dict(nested=True, l="other", out="multi/out1", steps=COPY_D + """
        multi:
          tool_id: multi_data_param
          in:
            f1: copy_d/out_file1
            f2: copy_d/out_file1
"""),
    # A step maps over the inner list that the subworkflow took whole.
    "map_over_inner_list_input": dict(nested=True, l="bools", out="copy_l/out_file1", steps="""
        copy_l:
          tool_id: cat1
          in:
            input1: l
"""),
    # A step maps over an unrelated list.
    "unrelated_list": dict(nested=False, l="other", out="copy_l/out_file1", steps="""
        copy_l:
          tool_id: cat1
          in:
            input1: l
"""),
    "pick_unmapped": dict(nested=False, l="other", out="pick/output", steps="""
        pick:
          type: pick_value
          state:
            mode: first_non_null
            num_inputs: 1
          in:
            input_0: p
"""),
}


class TestProbeStanding(ApiTestCase):
    @pytest.mark.parametrize("conditional", [True, False])
    @pytest.mark.parametrize("name", CASES)
    def test_probe(self, name, conditional):
        case = CASES[name]
        dp = DatasetPopulator(self.galaxy_interactor)
        cp = DatasetCollectionPopulator(self.galaxy_interactor)
        wp = WorkflowPopulator(self.galaxy_interactor)
        with dp.test_history() as history_id:
            def lst(contents):
                return cp.create_list_in_history(history_id, contents=contents, direct_upload=True, wait=True).json()["output_collections"][0]
            if case["nested"]:
                hdas = [dp.new_dataset(history_id, content=c, wait=True) for c in ["true", "false", "true"]]
                ident = lambda i, n: {"name": n, "src": "hda", "id": hdas[i]["id"]}
                bools = cp.create_nested_collection(history_id, "list:list", element_identifiers=[
                    {"name": "a", "src": "new_collection", "collection_type": "list", "element_identifiers": [ident(0, "a0"), ident(1, "a1")]},
                    {"name": "b", "src": "new_collection", "collection_type": "list", "element_identifiers": [ident(2, "b0")]},
                ]).json()
            else:
                bools = lst([("X", "true"), ("Y", "false")])
            other = lst([("P", "p"), ("Q", "q"), ("R", "r")])
            plain = dp.new_dataset(history_id, content="plain", wait=True)
            wf = HEAD.format(
                bools_type="list:list" if case["nested"] else "list", other_type="list", l_source=case["l"],
                when="when: $(inputs.should_run)" if conditional else "", out=case["out"], steps=case["steps"],
            )
            wf_id = wp.upload_yaml_workflow(wf)
            r = wp.invoke_workflow(wf_id, history_id=history_id, inputs={
                "bools": {"src": "hdca", "id": bools["id"]},
                "other": {"src": "hdca", "id": other["id"]},
                "plain": {"src": "hda", "id": plain["id"]},
            }, inputs_by="name")
            inv_id = r.json()["id"]
            for _ in range(240):
                inv = wp.get_invocation(inv_id)
                if inv["state"] in ("failed", "completed", "cancelled"):
                    break
                time.sleep(1)
            dp.wait_for_history(history_id, assert_ok=False)
            jobs = Counter((j["tool_id"], j["state"]) for j in self._get(f"jobs?history_id={history_id}").json() if j["tool_id"] in ("cat1", "multi_data_param"))
            out = (inv.get("output_collections") or {}).get("result")
            shape = None
            if out:
                d = self._get(f"histories/{history_id}/contents/dataset_collections/{out['id']}").json()
                def walk(els):
                    return {e["element_identifier"]: (walk(e["object"]["elements"]) if e["element_type"] == "dataset_collection" else (e["object"]["state"], e["object"]["file_ext"])) for e in els}
                shape = (d["collection_type"], walk(d["elements"]))
            sub = [wp.get_invocation(s["subworkflow_invocation_id"]) for s in inv["steps"] if s.get("subworkflow_invocation_id")]
            print("PROBE", name, "conditional" if conditional else "plain", inv["state"], [m.get("details") or m for m in inv["messages"]],
                  "sub", [(s["state"], [m.get("details") or m for m in s["messages"]]) for s in sub], "jobs", dict(jobs), "out", json.dumps(shape))
