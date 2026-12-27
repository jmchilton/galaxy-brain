"""Copy to lib/galaxy_test/api/ and run with -s. Prints what each output of cat1 contains, for a linked list
a1..a3 and an unlinked list x1, x2. The output at xN/aM should contain aM and xN."""
from galaxy_test.base.populators import DatasetCollectionPopulator, DatasetPopulator
from ._framework import ApiTestCase


class TestProbeUnlinkedApi(ApiTestCase):
    def test_probe(self):
        dp = DatasetPopulator(self.galaxy_interactor)
        cp = DatasetCollectionPopulator(self.galaxy_interactor)
        with dp.test_history() as h:
            def mk(names):
                r = cp.create_list_in_history(h, contents=[(n, n) for n in names], direct_upload=True, wait=True).json()
                return (r.get("output_collections") or r.get("outputs") or [r])[0]["id"]
            a, x = mk(["a1", "a2", "a3"]), mk(["x1", "x2"])
            inputs = {
                "input1": {"batch": True, "values": [{"src": "hdca", "id": a}]},
                "queries_0|input2": {"batch": True, "linked": False, "values": [{"src": "hdca", "id": x}]},
            }
            r = dp.run_tool("cat1", inputs, h)
            dp.wait_for_history(h, assert_ok=True)
            for ic in r["implicit_collections"]:
                d = dp.get_history_collection_details(h, hid=ic["hid"])
                for o in d["elements"]:
                    for i in o["object"]["elements"]:
                        c = dp.get_history_dataset_content(h, dataset_id=i["object"]["id"]).split()
                        print("PROBE", o["element_identifier"], i["element_identifier"], "contains", c)
