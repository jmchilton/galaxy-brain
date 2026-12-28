# Debrief

No proposal: this is galaxyproject/galaxy#15083 (open, 2022), whose traceback ends at the same line, `completed_collection[index]`, with `KeyError: 106`. Its title blames the filter tools and its thread has no small reproduction, so it is easy to miss.

#22450 (closed) has the same last line but another cause: a single element was sliced with its parent's structure. #22453 fixed that and does not touch this case.

## Reproduced

`release_26.2` at 6724495c325, stock `cat1` mapped over a `list:list`, in a workflow and through the tools API:

| Input | Lists | Datasets | Result |
| --- | --- | --- | --- |
| `[[a], [], [b]]` | 3 | 2 | workflow fails with `unexpected_failure` and no details; API returns 500 |
| `[[a], []]` | 2 | 1 | same |
| `[[a], [], [b, c]]` | 3 | 3 | correct |

The server log has `KeyError: 2` for the first one. No job reuse is needed. `dev` has the same line; not run there.

## Suggested comment on #15083 (not posted)

> This isn't specific to the filter tools. Mapping a tool over a nested collection fails when there are fewer jobs than outer lists, which happens when some of the lists are empty. With `cat1` mapped over a `list:list` on `release_26.2`, `[[a], [], [b]]` and `[[a], []]` fail with this `KeyError`, and `[[a], [], [b, c]]` works.

It could also get a clearer title: "Mapping over a nested collection fails when it has more outer lists than jobs".

A second reader checked the duplicate and agrees. `KeyError: 106` means 106 jobs and at least 107 outer lists, the same condition. The reporter's input isn't available, so this is inferred from the traceback.

The same lookup gives wrong results, without an error, when jobs are reused: [`job_cache_nested_collection_wrong_elements`](../job_cache_nested_collection_wrong_elements/index.md).
