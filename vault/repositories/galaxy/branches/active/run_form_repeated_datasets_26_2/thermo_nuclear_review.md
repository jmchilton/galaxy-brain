# Thermo-nuclear review after the rescope

Run via opus.

**Afterwards:** all four "do" points are in the branch at `589f02d874a`.

Head `d9e8be76016`. Findings 1 and 2 were tried in a copy of the code: unit tests and a comparison with the current rule. No servers, API tests or browser tests were run.

**Verdict:** the structure is right, and nothing blocks. One thing is worth fixing: the new mark is missing in one place. Findings 2 to 4 make the code easier to read.

Left out, because they are settled or in progress: the layer of the rule, `get_initial_value`, and the wording of the note with `formDataField`.

## Do

### 1. Medium: pinned options that need a conversion don't get the mark

`lib/galaxy/tools/parameters/basic.py:3213` (`_pin_live_hda_inputs`)

`make_hda_entry` says it builds `options.hda` and `pinned.hda` entries, and that `implicit_conversion` "flags options that only match through a conversion". But `_pin_live_hda_inputs` has the same `match`, writes "(as tabular)" into the name, and doesn't pass the mark. As a missing mark means "direct", such an entry says the wrong thing.

The run form isn't affected: its rule reads only `options`. The next reader of the mark would be.

The cause is a copy: two places build the name from the match, and now only one of them passes the mark. One helper fixes both:

```python
def _make_hda_match_entry(security, match: HdaDirectMatch | HdaImplicitMatch, *, keep: bool = False) -> dict[str, Any]:
    """Build the entry of a matched HDA. A conversion is named after the dataset it is made from."""
    name = (
        f"{match.original_hda.name} (as {match.target_ext})" if isinstance(match, HdaImplicitMatch) else match.hda.name
    )
    return make_hda_entry(security, match.hda, name, keep=keep, implicit_conversion=match.implicit_conversion)
```

The mark can then be checked in existing unit tests, in `test/unit/app/tools/test_data_parameters.py`: one line each in `test_field_implicit_conversion_new`, `test_field_implicit_conversion_existing` and `_assert_offered_as_converted` (pinned). All 23 tests in that file pass with this.

### 2. Low: say which input is kept, in place of a flag

`lib/galaxy/managers/workflows.py:879`

`not (is_direct and only_one_direct)` is the hardest line of the rule. The docstring says it better: "that one keeps it". The code can say the same. The tuple then holds the option, and the two keys get a name.

```python
def _is_direct_match(option: dict[str, Any]) -> bool:
    """Whether an input takes the option as it is, without converting it or mapping over it."""
    return "implicit_conversion" not in option and "map_over_type" not in option
```

```python
    starts_by_item: dict[tuple[str, int], list[tuple[dict[str, Any], dict[str, Any]]]] = defaultdict(list)
    for input_dict in input_dicts:
        if option := _initial_option(input_dict):
            starts_by_item[option["src"], option["hid"]].append((input_dict, option))
    for starts in starts_by_item.values():
        if len(starts) == 1:
            continue
        direct = [input_dict for input_dict, option in starts if _is_direct_match(option)]
        kept = direct[0] if len(direct) == 1 else None
        for input_dict, _ in starts:
            if input_dict is not kept:
                input_dict["value"] = None
                input_dict["default_to_first_option"] = False
```

It gave the same result as the current code in 20,000 random cases, and is as fast.

### 3. Low: read the attribute once in `FormElement.vue`

`attrs.default_to_first_option !== false` is now there three times: in `leftEmptyText`, for `FormSelection` and for `FormData`. Make it one computed value, and use it in all three:

```ts
const defaultToFirstOption = computed(() => attrs.value["default_to_first_option"] !== false);
```

### 4. Low: say why `_initial_option` looks at `value`

`lib/galaxy/managers/workflows.py:860`

The docstring explains why the option isn't the value. It doesn't say what the value is still used for. Suggested:

```python
    """The option the run form starts a data input on, if any.

    ``value`` tells whether the input starts filled, and with a dataset or a collection. The form then
    shows the first option of that kind: a collection input's ``value`` can be of a type the input
    doesn't offer.
    """
```

## Don't

- **Put the `match` object, or "direct" and "converted", into the options.** The mark is right as it is: same name as on the matches, only sent when true, like `map_over_type`. The two are separate facts, and a collection can have both.
- **Build the "(with implicit datatype conversion)" suffix in `make_hdca_entry`.** It would save a repeated line, but a builder that changes the name it is given is a surprise. Both places already pass the mark.
- **Move the note to `FormData.vue`.** The type check would go away. But `FormElement` already shows the help, the alerts and the "required" badge, and the badge uses the same `isEmpty`. So badge and note always agree. `FormData.vue` also has 1,497 lines already.
- **Use a dataclass for the pair.** It lives for a few lines in one function.
- **Collect the inputs inside the long loop** of `_workflow_to_dict_run`. The call after the loop keeps the rule in one place.

## Also checked

- **Comments:** the other comments are short and right. "By hid, because ..." is in the right place now.
- **File sizes:** no file passes 1,000 lines because of this branch.
- **Types:** mypy reports nothing in the two changed Python files with findings 1 and 2 applied.
