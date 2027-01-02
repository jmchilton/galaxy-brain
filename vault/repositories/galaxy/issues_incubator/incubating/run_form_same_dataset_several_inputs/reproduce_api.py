# Put this in lib/galaxy_test/api/ of a Galaxy checkout and run it with G_OUT=<result file>.
# For the old option: GALAXY_CONFIG_OVERRIDE_ENABLE_UNIQUE_WORKFLOW_DEFAULTS=true
import json
import os

from galaxy_test.base.populators import DatasetPopulator, WorkflowPopulator, DatasetCollectionPopulator
from ._framework import ApiTestCase

WF = """
class: GalaxyWorkflow
inputs:
  Differential expression: {type: data, format: [tabular]}
  Normalised counts: {type: data, format: [tabular]}
  Genome: {type: data, format: [fasta]}
steps:
  cat:
    tool_id: cat
    in:
      input1: Differential expression
      queries_0|input2: Normalised counts
  cat_fa:
    tool_id: cat
    in:
      input1: Genome
"""
WFC = """
class: GalaxyWorkflow
inputs:
  Treated: {type: collection, collection_type: list}
  Control: {type: collection, collection_type: list}
steps:
  a:
    tool_id: cat_list
    in: {input1: Treated}
  b:
    tool_id: cat_list
    in: {input1: Control}
"""
OUT = os.environ["G_OUT"]


class TestReproG(ApiTestCase):
    def setUp(self):
        super().setUp()
        self.dataset_populator = DatasetPopulator(self.galaxy_interactor)
        self.workflow_populator = WorkflowPopulator(self.galaxy_interactor)
        self.dataset_collection_populator = DatasetCollectionPopulator(self.galaxy_interactor)

    def _model(self, wf, history_id):
        r = self._get(f"workflows/{wf}/download", data={"style": "run", "history_id": history_id})
        r.raise_for_status()
        return r.json()

    def test_it(self):
        log = {}
        cfg = self._get("configuration").json()
        log["enable_unique_workflow_defaults"] = cfg.get("enable_unique_workflow_defaults")
        with self.dataset_populator.test_history() as h:
            new = lambda n, c, t: self.dataset_populator.new_dataset(h, content=c, file_type=t, name=n, wait=True)
            ids = {}
            for n, c, t in [
                ("counts.tabular", "g1\t5\n", "tabular"),
                ("genome.fasta", ">a\nACGT\n", "fasta"),
                ("de_results.tabular", "g1\t0.01\n", "tabular"),
            ]:
                ids[new(n, c, t)["id"]] = n
            wf = self.workflow_populator.upload_yaml_workflow(WF)
            m = self._model(wf, h)
            json.dump(m, open(OUT + ".model.json", "w"), indent=1)
            log["workflow"] = {
                s["step_label"]: {
                    "value": [ids.get(v["id"]) for v in (s["inputs"][0]["value"] or {}).get("values", [])],
                    "options": [o["name"] for o in s["inputs"][0]["options"]["hda"]],
                }
                for s in m["steps"] if s["step_type"] == "data_input"
            }
            json.dump(log, open(OUT + ".partial", "w"), indent=1)
            payload = {
                "history_id": h, "inputs_by": "step_index", "batch": True, "require_exact_tool_versions": False,
                # the shape FormData.vue sends
                "inputs": {str(s["step_index"]): {"batch": False, "product": False, "values": s["inputs"][0]["value"]["values"]} for s in m["steps"] if s["step_type"] == "data_input"},
            }
            r = self._post(f"workflows/{wf}/invocations", data=payload, json=True)
            assert r.status_code == 200, r.text
            inv = r.json()[0]["id"]
            self.workflow_populator.wait_for_invocation_and_jobs(h, wf, inv)
            d = self._get(f"invocations/{inv}").json()
            log["invocation_state"] = d["state"]
            log["messages"] = d.get("messages")
            log["jobs"] = [j["state"] for j in self._get("jobs", data={"invocation_id": inv}).json()]
            out = [s for s in d["steps"] if s["workflow_step_label"] == "cat"][0]
            job = self._get(f"jobs/{out['job_id']}", data={"full": True}).json()
            oid = list(job["outputs"].values())[0]["id"]
            log["cat_output"] = self.dataset_populator.get_history_dataset_content(h, dataset_id=oid)
            b = self._get("tools/comp1/build", data={"history_id": h})
            if b.status_code != 200:
                log["tool_build"] = b.text[:200]
            else:
                log["tool_form"] = {i["name"]: [ids.get(v["id"], v["id"]) for v in (i["value"] or {}).get("values", [])] for i in b.json()["inputs"] if i["type"] == "data"}
        with self.dataset_populator.test_history() as h:
            cids = {}
            for n in ("control files", "treated files"):
                c = self.dataset_collection_populator.create_list_in_history(h, name=n, contents=[n], wait=True).json()
                c = c["output_collections"][0] if "output_collections" in c else c
                cids[c["id"]] = n
            wf = self.workflow_populator.upload_yaml_workflow(WFC)
            m = self._model(wf, h)
            log["collections"] = {
                s["step_label"]: [cids.get(v["id"], v) for v in (s["inputs"][0]["value"] or {}).get("values", [])]
                for s in m["steps"] if s["step_type"] == "data_collection_input"
            }
        json.dump(log, open(OUT, "w"), indent=1)
