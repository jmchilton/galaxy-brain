"""Which files are kept in a paired_or_unpaired element, for each way to build such a list.

Run with Galaxy's virtualenv, from the root of a Galaxy checkout (25.1 or later):

    PYTHONPATH=lib:test/unit/data/model:test/unit/app/managers python reproduce_storage.py
"""

import contextlib
import io
import json
import logging
import os
from tempfile import mkdtemp

from base import BaseTestCase
from test_model_discovery import (
    _import_directory_to_history,
    _mock_app,
)

from galaxy.managers.collections import DatasetCollectionManager
from galaxy.managers.datasets import DatasetManager
from galaxy.managers.hdas import HDAManager
from galaxy.managers.histories import HistoryManager
from galaxy.model import store
from galaxy.model.store.discover import persist_target_to_export_store
from galaxy.schema.fetch_data import TargetsAdapter
from galaxy.tools import data_fetch
from galaxy.util.rules_dsl import RuleSet

logging.disable(logging.CRITICAL)

SAMPLES = {
    "both": ["forward", "reverse"],
    "only forward": ["forward"],
    "only reverse": ["reverse"],
    "only unpaired": ["unpaired"],
    "forward + unpaired": ["forward", "unpaired"],
}


def contents(collection):
    return [
        (e.element_identifier, contents(e.child_collection)) if e.child_collection else e.element_identifier
        for e in collection.elements
    ]


def fetch(collection_type, elements):
    """`POST /api/tools/fetch` without a server: check the request, run the fetch tool, store its results."""
    target = {"destination": {"type": "hdca"}, "name": "c", "collection_type": collection_type, "elements": elements}
    TargetsAdapter.validate_python([target])
    job_directory = mkdtemp()
    request_path = os.path.join(job_directory, "request.json")
    with open(request_path, "w") as f:
        json.dump({"targets": [target]}, f)
    data_fetch.main(["--request", request_path, "--working-directory", job_directory])
    with open(os.path.join(job_directory, "galaxy.json")) as f:
        fetched = json.load(f)["__unnamed_outputs"][0]

    app = _mock_app()
    export_directory = mkdtemp()
    with store.DirectoryModelExportStore(export_directory, serialize_dataset_objects=True) as export_store:
        persist_target_to_export_store(fetched, export_store, app.object_store, job_directory)
    history = _import_directory_to_history(app, export_directory, job_directory)
    collection = history.active_dataset_collections[0].collection
    return contents(collection), collection.populated_state, len(history.datasets)


def file(name):
    return {"src": "url", "url": "base64://eAo=", "ext": "txt", "name": name}


def report(how, result):
    print(f"\n{how}")
    for line in result:
        print("   ", line)


class Managers(BaseTestCase):
    def prepare(self):
        self.setUp()
        user = self.user_manager.create(email="u@example.org", username="u", password="123456")
        self.trans.set_user(user)
        self.history = self.app[HistoryManager].create(name="h", user=user)
        self.trans.set_history(self.history)
        self.manager = self.app[DatasetCollectionManager]
        return self

    def hda(self, name):
        return self.app[HDAManager].create(
            name=name, history=self.history, dataset=self.app[DatasetManager].create()
        )

    def from_identifiers(self, samples):
        """`POST /api/dataset_collections`, which the rule builder uses for datasets that are in Galaxy."""
        identifiers = [
            {
                "name": sample,
                "src": "new_collection",
                "collection_type": "paired_or_unpaired",
                "element_identifiers": [{"name": n, "src": "hda", "id": self.hda(n).id} for n in names],
            }
            for sample, names in samples.items()
        ]
        hdca = self.manager.create(
            self.trans, self.history, "c", "list:paired_or_unpaired", element_identifiers=identifiers
        )
        return contents(hdca.collection)

    def apply_rules(self, samples):
        """The Apply Rules tool: list:list in, list:paired_or_unpaired out."""
        elements = {
            sample: {"src": "new_collection", "collection_type": "list", "elements": {n: self.hda(n) for n in names}}
            for sample, names in samples.items()
        }
        source = self.manager.create(self.trans, self.history, "in", "list:list", elements=elements)
        rule_set = RuleSet(
            {
                "rules": [
                    {"type": "add_column_metadata", "value": "identifier0"},
                    {"type": "add_column_metadata", "value": "identifier1"},
                ],
                "mapping": [
                    {"type": "list_identifiers", "columns": [0]},
                    {"type": "paired_or_unpaired_identifier", "columns": [1]},
                ],
            }
        )
        new_elements = self.manager.apply_rules(source, rule_set, lambda dataset, tags: dataset)
        hdca = self.manager.create(self.trans, self.history, "out", rule_set.collection_type, elements=new_elements)
        return contents(hdca.collection)


def main():
    nested = [{"name": sample, "elements": [file(n) for n in names]} for sample, names in SAMPLES.items()]
    elements, state, datasets = fetch("list:paired_or_unpaired", nested)
    files = sum(map(len, SAMPLES.values()))
    how = f"{state}, {datasets} datasets in the history for {files} files"
    report(f"fetch, list:paired_or_unpaired ({how})", elements)
    report("fetch, paired_or_unpaired with only a forward file", [fetch("paired_or_unpaired", [file("forward")])[0]])
    report("fetch, list:paired (for comparison)", fetch("list:paired", nested[:3])[0])

    with contextlib.redirect_stdout(io.StringIO()):
        managers = Managers().prepare()
        from_identifiers = managers.from_identifiers(SAMPLES)
        applied = managers.apply_rules(SAMPLES)
    report("POST /api/dataset_collections, list:paired_or_unpaired", from_identifiers)
    report("Apply Rules tool, list:paired_or_unpaired", applied)


main()
