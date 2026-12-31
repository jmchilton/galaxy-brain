Run via claude-opus-5-6 at high effort.

# Performance challenges debrief

Measured at `ea864a6dbc3` against `a519dfb951d` (unfixed). In `lib/galaxy`, `b21e6717021` changes only comments. Both patches below and the test are applied in `dcf34dc9e97`; the test is in the baseline commit, because it also passes on unfixed code.

**One change made: select each child collection once per level again.** It matters only when something commits between two executions. Otherwise the new code costs milliseconds and no extra queries.

## Numbers

CPU time in ms (range of the two rounds' results; in-memory rows are medians of 7 runs per round). "Patched" is the branch with the first patch below; the `when_values_from` row for list:paired has both patches.

| Case | Unfixed | Branch | Patched |
|---|---|---|---|
| **In memory, `walk_collections`, 1 collection** | | | |
| list, 10,000 | 7-8 | 8 | 5 |
| list:paired, 5,000 pairs | 17-19 | 18-20 | 14-15 |
| list:list, 100 x 100 | 8-9 | 14-15 | 6 |
| list:list:paired, 50 x 100 x 2 | 18-19 | 23-25 | 14 |
| **In memory, `when_values_from`, 10,000 executions** | | | |
| list | not present | 7-8 | 7 |
| list:paired | not present | 23-25 | 20 |
| **SQLite, fresh session, queries / CPU ms** | | | |
| list, 10,000 | 2 / 160 | 2 / 158 | 2 / 156 |
| list:paired, 5,000 pairs | 10,002 / 3,280 | 10,002 / 3,200 | 10,002 / 3,200 |
| list:list, 100 x 100 | 202 / 237 | 202 / 245 | 202 / 230 |
| list:list:paired, 50 x 100 x 2 | 10,102 / 3,290 | 10,102 / 3,230 | 10,102 / 3,200 |
| **SQLite, commit after every execution, queries / rows loaded / CPU ms** | | | |
| list:paired, 300 pairs | 1,800 / 92,100 / 2,930 | 2,400 / 182,400 / 4,020 | 1,800 / 92,100 / 2,940 |
| list:paired, 600 pairs | 3,600 / 364,200 / 7,950 | 4,800 / 724,800 / 11,850 | 3,600 / 364,200 / 8,000 |
| list:list, 10 x 30 | 620 / 9,410 / 1,065 | 1,200 / 12,600 / 1,284 | 620 / 9,410 / 1,064 |

At 100,000 datasets in memory, `when_values_from` takes 96 ms for a list and 0.3 s for a list:paired, with a 28 and 41 MB peak. It grows linearly.

## What the numbers say

- `DatasetCollection.__getitem__` with an integer indexes the loaded `elements` list. The first access loads all elements in one query, and each `child_collection` is loaded once. After that nothing is queried, so walking from the root for every dataset adds no queries.
- A commit expires every loaded object (`expire_on_commit` is on). The branch then goes back to the outer collection for every dataset and reloads all its elements. The unfixed code did that once per inner collection.
- `walk_implicit_collections` is walked while jobs are created, so a commit there falls between two executions. `DataManagerToolAction.execute` commits per job. Ordinary tools pass `flush_job=False`, and I found no commit per job for them.
- The two queries per pair in a list:paired were there before. Not this branch's problem.
- `when_values_from` runs once per mapped step of a mapped conditional subworkflow, each time the step is scheduled. For 5,000 pairs that is under 1% of the time to load the same collection from SQLite.

## Speculative

- I read the data manager code but did not run a mapped data manager. The commit rows come from a loop that commits after each execution. I expect mapping a data manager over a nested list to be rare.
- SQLite in one process has no network round trips. I expect the extra queries to cost more on a remote PostgreSQL, but did not measure it.
- Elements had no datasets attached, like precreated outputs. I expect loading datasets to add the same cost to all three versions.
- No whole workflow was run. The computer was shared: load was up to 27 in round 1 and about 1 to 2.5 in round 2. The CPU times mostly agreed within 10%.

## Patch

175 unit tests pass with both patches on `b21e6717021` (`test/unit/data/dataset_collections`, including the test below, and `test/unit/workflows/test_map_over.py`). ruff and black are clean, and mypy reports nothing new for the two files. `element_at` goes away; the `when` fix is unaffected.

```diff
--- a/lib/galaxy/model/dataset_collections/structure.py
+++ b/lib/galaxy/model/dataset_collections/structure.py
@@ -129,9 +129,17 @@
     def walk_collections(
         self, collections: dict[str, "DatasetCollection"]
     ) -> Iterator[dict[str, DatasetCollectionElement]]:
-        """Yield the element that each collection has at every leaf."""
-        for coordinate in self.walk_coordinates():
-            yield {name: element_at(collection, coordinate) for name, collection in collections.items()}
+        """Yield the element that each collection has at every leaf, in the order of ``walk_coordinates``."""
+        for index, (_identifier, substructure) in enumerate(self.children):
+            elements = {name: collection[index] for name, collection in collections.items()}
+            if substructure.is_leaf:
+                yield elements
+            else:
+                # Select the child collections once and not per leaf. A commit between two leaves expires
+                # the outer collection, and selecting from it again would reload all of its elements.
+                yield from substructure.walk_collections(
+                    {name: element.child_collection for name, element in elements.items()}
+                )
 
     @property
     def is_leaf(self):
@@ -227,17 +235,6 @@
     return tree
 
 
-def element_at(collection: "DatasetCollection", coordinate: Coordinate) -> DatasetCollectionElement:
-    """Select an element by following one index per collection level."""
-    *outer_indices, last_index = coordinate
-    for index in outer_indices:
-        child_collection = collection[index].child_collection
-        assert child_collection is not None
-        collection = child_collection
-    element: DatasetCollectionElement = collection[last_index]
-    return element
-
-
 def get_collection(
     dataset_collection_instance: "CollectionLike",
 ) -> "DatasetCollection":
```

Optional and small (20 instead of 23 ms for 5,000 pairs): `outer.structure` copies the whole tree on each access, so read it once.

```diff
--- a/lib/galaxy/model/dataset_collections/matching.py
+++ b/lib/galaxy/model/dataset_collections/matching.py
@@ -93,8 +93,9 @@
         if not outer.when_values or len(outer.when_values) == 1:
             return outer.when_values
 
-        outer_rank = outer.structure.rank
-        outer_values = dict(zip(outer.structure.walk_coordinates(), outer.when_values, strict=True))
+        outer_structure = outer.structure
+        outer_rank = outer_structure.rank
+        outer_values = dict(zip(outer_structure.walk_coordinates(), outer.when_values, strict=True))
         coordinates = list(self.structure.walk_coordinates())
         if all(coordinate[:outer_rank] in outer_values for coordinate in coordinates):
             return [outer_values[coordinate[:outer_rank]] for coordinate in coordinates]
```

Query-count test for a new file, `test/unit/data/dataset_collections/test_walk_queries.py`: 40 queries on the branch, where it fails, and 30 patched.

```python
from sqlalchemy import event

from galaxy import model
from galaxy.model.dataset_collections.structure import get_structure
from galaxy.model.dataset_collections.type_description import CollectionTypeDescriptionFactory
from galaxy.model.mapping import init


def _persist_list_of_pairs(session, size: int) -> int:
    collection = model.DatasetCollection(collection_type="list:paired", populated=False)
    for index in range(size):
        pair = model.DatasetCollection(collection_type="paired", populated=False)
        for pair_index, identifier in enumerate(("forward", "reverse")):
            model.DatasetCollectionElement(
                collection=pair,
                element=model.DatasetCollectionElement.UNINITIALIZED_ELEMENT,
                element_index=pair_index,
                element_identifier=identifier,
            )
        model.DatasetCollectionElement(
            collection=collection, element=pair, element_index=index, element_identifier=f"pair{index}"
        )
    session.add(collection)
    session.commit()
    return collection.id


def test_walk_collections_loads_outer_elements_once_per_child_collection():
    mapping = init("/tmp", "sqlite:///:memory:", create_tables=True)
    session = mapping.session
    collection = session.get(model.DatasetCollection, _persist_list_of_pairs(session, 5))
    structure = get_structure(collection, CollectionTypeDescriptionFactory().for_collection_type("list:paired"))
    session.expire_all()
    queries = []
    event.listen(mapping.engine, "before_cursor_execute", lambda *args: queries.append(args[2]))
    leaves = 0
    for _elements in structure.walk_collections({"input": collection}):
        leaves += 1
        # Creating the job of an execution can commit, which expires every loaded collection.
        session.commit()
    assert leaves == 10
    # 4 to reach a pair from the outer list, 2 more to reach its second dataset
    assert len(queries) == 5 * 6
```
