"""What a fetch request with repeated or empty element identifiers ends up as.

Copy to lib/galaxy_test/api/test_repeated_identifiers.py in a Galaxy worktree and run with
    pytest -s lib/galaxy_test/api/test_repeated_identifiers.py
It prints one line per case and asserts nothing about them.
"""

import json

from galaxy_test.base.populators import DatasetPopulator
from ._framework import ApiTestCase

COLUMNS = [{"type": "string", "name": "condition", "optional": False, "default_value": "none"}]


class TestRepeatedIdentifiers(ApiTestCase):
    def setUp(self):
        super().setUp()
        self.dataset_populator = DatasetPopulator(self.galaxy_interactor)

    def _file(self, content, **kwd):
        return {"src": "url", "url": self.dataset_populator.base64_url_for_string(content), "ext": "txt", **kwd}

    def _describe(self, collection, level=0):
        rval = []
        for element in collection["elements"]:
            row = f" {element['columns']}" if element.get("columns") else ""
            if element["element_type"] == "dataset_collection":
                value = self._describe(element["object"], level + 1)
            else:
                value = self.dataset_populator.get_history_dataset_content(
                    self.history_id, dataset_id=element["object"]["id"]
                ).strip()
            rval.append(f"{element['element_identifier']!r}{row} = {value}")
        return "[" + ", ".join(rval) + "]"

    def _run(self, label, collection_type, elements, **kwd):
        self.history_id = self.dataset_populator.new_history()
        target = {"destination": {"type": "hdca"}, "collection_type": collection_type, "name": "c", "elements": elements}
        if collection_type.startswith("sample_sheet"):
            target["column_definitions"] = COLUMNS
        target.update(kwd)
        response = self.dataset_populator.fetch(
            {"history_id": self.history_id, "targets": [target]}, assert_ok=False, wait=False
        )
        if response.status_code != 200:
            print(f"\nCASE {label}: HTTP {response.status_code} {response.json().get('err_msg')}")
            return
        job = response.json()["jobs"][0]
        state = self.dataset_populator.wait_for_job(job["id"], assert_ok=False)
        contents = self._get(f"histories/{self.history_id}/contents?v=dev&limit=100").json()
        hdca_id = [c for c in contents if c["history_content_type"] == "dataset_collection"][0]["id"]
        hdca = self._get(f"histories/{self.history_id}/contents/dataset_collections/{hdca_id}").json()
        datasets = [c for c in contents if c["history_content_type"] == "dataset"]
        loose = [c["name"] for c in datasets if c["visible"]]
        print(
            f"\nCASE {label}: job {state}, collection {hdca['populated_state']} {hdca['populated_state_message'] or ''}, "
            f"{len(datasets)} datasets, visible {loose}\n   {self._describe(hdca)}"
        )

    def test_cases(self):
        f = self._file

        def pair(n, forward="forward", reverse="reverse"):
            return [f(f"{n}F", name=forward), f(f"{n}R", name=reverse)]

        self._run(
            "sheet, two 'quant'",
            "sample_sheet",
            [f("one", name="quant", row=["control"]), f("two", name="quant", row=["treated"])],
        )
        self._run(
            "sheet, reads, reads.fq, reads.fq",
            "sample_sheet",
            [f("1", name="reads", row=["a"]), f("2", name="reads.fq", row=["b"]), f("3", name="reads.fq", row=["c"])],
        )
        self._run("sheet, two ''", "sample_sheet", [f("one", name="", row=["a"]), f("two", name="", row=["b"])])
        self._run("sheet, two without name", "sample_sheet", [f("one", row=["a"]), f("two", row=["b"])])
        self._run(
            "sheet of pairs, three ''",
            "sample_sheet:paired",
            [{"name": "", "row": [r], "elements": pair(n)} for n, r in (("1", "a"), ("2", "b"), ("3", "c"))],
        )
        self._run(
            "sheet of pairs, two 'x'",
            "sample_sheet:paired",
            [{"name": "x", "row": [r], "elements": pair(n)} for n, r in (("1", "a"), ("2", "b"))],
        )
        self._run("list, two 'x'", "list", [f("one", name="x"), f("two", name="x")])
        self._run("list, two ''", "list", [f("one", name=""), f("two", name="")])
        unnamed = [f("one!"), f("two!")]
        for element in unnamed:
            element["url"] += "/quant.sf"
        self._run("list, no names, links end in the same file name", "list", unnamed)
        self._run("paired, two 'forward'", "paired", [f("one", name="forward"), f("two", name="forward")])
        self._run("list:paired, two 'x'", "list:paired", [{"name": "x", "elements": pair(n)} for n in "12"])
        self._run(
            "list:paired, 'x' in two parts",
            "list:paired",
            [{"name": "x", "elements": [f("1F", name="forward")]}, {"name": "x", "elements": [f("1R", name="reverse")]}],
        )
        self._run(
            "list:list, two 'x' with different members",
            "list:list",
            [{"name": "x", "elements": [f("1", name="a")]}, {"name": "x", "elements": [f("2", name="b")]}],
        )
        self.history_id = self.dataset_populator.new_history()
        hdas = [self.dataset_populator.new_dataset(self.history_id, content=c, wait=True) for c in ("one", "two")]
        response = self._post(
            "dataset_collections",
            {
                "collection_type": "list",
                "history_id": self.history_id,
                "element_identifiers": [{"name": "x", "src": "hda", "id": h["id"]} for h in hdas],
            },
            json=True,
        )
        print(f"\nCASE create API, list, two 'x': HTTP {response.status_code} {response.json().get('err_msg')}")
        response = self._post(
            "dataset_collections",
            {
                "collection_type": "list",
                "history_id": self.history_id,
                "element_identifiers": [{"name": "", "src": "hda", "id": h["id"]} for h in hdas[:1]],
            },
            json=True,
        )
        print(f"\nCASE create API, list, one '': HTTP {response.status_code} {json.dumps(response.json())[:300]}")
