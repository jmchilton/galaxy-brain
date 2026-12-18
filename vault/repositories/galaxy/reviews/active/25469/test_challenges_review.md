# Test review: galaxy#25469

- Profile: gx_test_challenger
- Model: Claude Opus 5.5
- Effort: medium
- Reviewed commit: `97a262bf6792a41b0e7e9a2698364c6cdce85f34`

The tests are good for the code as written: three of the four fail without the fix, and the fourth protects existing `https://` callers. But they cover an argument nothing uses. Mutation results are in [test_challenges_debrief.md](test_challenges_debrief.md).

## P2 1: Remove `scheme` instead of fixing and testing it

No caller in Galaxy passes `scheme` to `build_url`, and any value other than the default `"http"` has crashed since the function was added in 2016 (`06b9737e093`). The fix and its tests therefore support input that never worked, and no API or integration test could reach it.

**Fix:** remove the parameter and its `if` block, and drop the new tests. The check on the base URL's own scheme stays:

```diff
-def build_url(base_url, port=80, scheme="http", pathspec=None, params=None, doseq=False):
+def build_url(base_url, port=80, pathspec=None, params=None, doseq=False):
...
     parsed_url = urlparse(base_url)
-    if scheme != "http":
-        parsed_url = parsed_url._replace(scheme=scheme)
     assert parsed_url.scheme in ("http", "https", "ftp"), f"Invalid URL scheme: {parsed_url.scheme}"
```

`galaxy-util` is a published package, so an outside caller passing `scheme="http"`, or `pathspec` by position, would need to change. If the author has a real use for `scheme`, keep the fix and the tests.

## P3 1: Split the default-scheme case out of the parametrized test

Only applies if `scheme` stays. `test_build_url_scheme` uses `None` to mean "don't pass the argument" and branches on it, which hides the one case that protects existing callers.

**Fix:** drop the `None` row and the `if`, and add:

```python
def test_build_url_keeps_base_url_scheme_by_default():
    assert util.build_url("https://example.org/base") == "https://example.org/base"
```
