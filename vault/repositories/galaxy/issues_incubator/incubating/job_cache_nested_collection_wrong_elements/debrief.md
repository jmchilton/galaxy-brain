# Debrief

Recommendation: post.

## Reproduced

Run on `release_26.2` at 6724495c325, each tool twice on the same input, the second time with `use_cached_job`. Other releases and `dev` were only read.

| Variant | Output with reused jobs |
| --- | --- |
| `collection_creates_pair` over a `list:list`, tools API | wrong structure, results for `c` and `d` missing |
| same, as a workflow step | same wrong output |
| `collection_creates_pair` over a flat `list` | correct |
| `cat1` over the same `list:list` | correct |

The first run's collection was not changed. Only a `list:list` input and a `paired` output were tried.

## Relation to #15083

Both come from the same lookup, but the symptoms differ: #15083 is a `KeyError` without job reuse, this is a wrong result with it. See [`nested_list_fewer_datasets_than_lists_fails`](../nested_list_fewer_datasets_than_lists_fails/index.md).

## Review

One round. It said that both runs should give the same output, clarified the Context line, and corrected the oldest affected release from 23.0 to 20.09. No duplicate found; #24670 and #24436 (merged) fixed other job cache bugs.
