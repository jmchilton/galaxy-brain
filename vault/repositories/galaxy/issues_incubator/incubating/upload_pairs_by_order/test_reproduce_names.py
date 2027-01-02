"""Sends the request that the upload form builds for four files sorted from Z to A, and saves what Galaxy stores.

The second round adds ``created_from_basename``. Copy to lib/galaxy_test/api/ and run with PAIR_REQUEST=request.json
and PAIR_RESULT=<output file>.
"""
import copy
import io
import json
import os

from galaxy_test.base.populators import DatasetPopulator
from ._framework import ApiTestCase

PAYLOAD = json.load(open(os.environ["PAIR_REQUEST"]))


class TestPairNames(ApiTestCase):
    def setUp(self):
        super().setUp()
        self.dataset_populator = DatasetPopulator(self.galaxy_interactor)

    def test_names(self):
        out = []
        for with_basename in (False, True):
            with self.dataset_populator.test_history() as history_id:
                targets = copy.deepcopy(PAYLOAD["targets"])
                names = PAYLOAD["names"]
                if with_basename:
                    flat = [e for pair in targets[0]["elements"] for e in pair["elements"]]
                    for element, name in zip(flat, names):
                        element["created_from_basename"] = name
                files = {
                    f"files_{i}|file_data": io.StringIO(f"@{name}\nACGT\n+\nIIII\n") for i, name in enumerate(names)
                }
                response = self.dataset_populator.fetch(
                    {"history_id": history_id, "targets": targets, "auto_decompress": True, "__files": files}, wait=True
                )
                hdca_id = response.json()["output_collections"][0]["id"]
                hdca = self._get(f"histories/{history_id}/contents/dataset_collections/{hdca_id}").json()
                for pair in hdca["elements"]:
                    for element in pair["object"]["elements"]:
                        hda = self.dataset_populator.get_history_dataset_details(
                            history_id, dataset_id=element["object"]["id"]
                        )
                        content = self.dataset_populator.get_history_dataset_content(
                            history_id, dataset_id=element["object"]["id"]
                        )
                        out.append(
                            dict(
                                sent_basename=with_basename,
                                collection_state=hdca["populated_state"],
                                pair=pair["element_identifier"],
                                element=element["element_identifier"],
                                dataset_name=hda["name"],
                                state=hda["state"],
                                created_from_basename=hda["created_from_basename"],
                                sources=hda["sources"],
                                first_line=content.splitlines()[0],
                            )
                        )
        json.dump(out, open(os.environ["PAIR_RESULT"], "w"), indent=1)
