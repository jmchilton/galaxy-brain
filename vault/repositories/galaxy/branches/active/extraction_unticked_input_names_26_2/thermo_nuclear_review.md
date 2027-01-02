Run via Claude Opus 5.6.

# Thermo-nuclear review after the scope was expanded

The code of finding 2 was later corrected for mapped steps (`039e0dd0f40`): there, an equal `output_name` doesn't always mean a copy.

## What was acted on

- **1 to 4:** done as proposed, in one commit. `starOutput` also hands over the label, and when the form opens it prefers a copy that isn't deleted (both from the [Codex review](codex_review.md)).
- **5, the lock in #24225:** for the merge. It is in the [debrief](implementation_debrief.md).

## Verdict

Reviewed `e7f2b6a8c00` against `origin/release_26.2`. The model from the first round still holds: a name or label has an own value and a stored, perhaps numbered one. I found no wrong result that a user is likely to meet on this branch. But the expansion left three things less simple than they should be:

- Output labels are normalized again at every use.
- The one-star rule is written twice.
- The text rules can only be tested by mounting the form.

| | Before the PR? |
| --- | --- |
| 1. Normalize an output label once | **Yes** |
| 2. One function for the one-star rule | **Yes** |
| 3. Move the text rules to `labels.ts`, with unit tests | **Yes** |
| 4. Remove code that can't run, and repeated checks | **Yes**, with 1 |
| 5. A copy can take the star from an output that #24225 locks | No, when merging with #24225 |

I made 1 to 4 together in a copy. The form goes from 652 to 611 lines, and its 56 tests pass unchanged.

Paths are under `client/src/components/History/`, lines are those of `e7f2b6a8c00`.

## Findings

### 1. Normalize an output label once, when it is set (would change)

`WorkflowExtractionForm.vue:212-216`, `:258`, `:275`, `:322-325` and `:470-471`.

`label` can hold raw or normalized text. Starring stores it normalized, renaming stores it raw. So every reader has to repair it: three trim it, and two normalize it. This is also the only reason that `labelOutput` looks different from `nameInput`.

Normalize `ownLabel` in the two places where it gets a value, and all of that goes away:

```ts
// types.ts, toExtractionOutput
const label = normalizeOutputLabel(output.suggested_name || output.name || output.output_name || "");
```

```ts
// WorkflowExtractionForm.vue
async function renameOutput(newName: string) {
    const output = toRenameOutput.value;
    if (!output) {
        throw new Error("Output not found");
    }
    output.ownLabel = normalizeOutputLabel(newName);
    output.label = output.ownLabel;
}

function labelOutput(output: ExtractionOutput, others = exposedOutputs.value.filter((other) => other !== output)) {
    output.label = uniqueName(
        output.ownLabel,
        others.map((other) => other.label),
    );
}

const hasDuplicateOutputLabels = computed(() => hasDuplicates(selectedOutputLabels.value.map((hint) => hint.label)));
```

`selectedOutputLabels` and `hasUnnamedSelectedOutputs` then use `output.label` without `trim()`.

It also removes a trap. `normalizeOutputLabel` gives another result the second time if the cut falls just after a space. `labelOutput` then misses that two labels are equal, and the form blocks. I could only cause this with a label over 255 characters. The server already cuts the labels it suggests, so a user would have to type one. In `labels.ts` below, `truncate` also trims the end, which fixes it.

**What changes for the user:** a typed label with double spaces, or over 255 characters, is shown the way the server will store it.

### 2. The one-star rule is written twice (would change)

`WorkflowExtraction/types.ts:115-125` and `WorkflowExtractionForm.vue:397-404`.

Both say that outputs with one `output_name` have one star. One builds a set and copies the objects, the other clears and sets. One function in `types.ts` can do both:

```ts
/** Star one of a step's outputs. Its copies have its `output_name` and are the same workflow output, so they lose theirs. */
export function starOutput(outputs: ExtractionOutput[], starred: ExtractionOutput) {
    for (const output of outputs) {
        if (output.output_name === starred.output_name) {
            output.exposed = output === starred;
        }
    }
}
```

In `toExtractionRow`, instead of `withoutStarredCopies`:

```ts
const outputs = (job.outputs ?? []).map(toExtractionOutput);
// The server can star an output and its copies. The first one keeps the star.
outputs.forEach((output) => output.exposed && starOutput(outputs, output));
```

In the form:

```ts
function exposeOutput(job: ToolStep, output: ExtractionOutput) {
    starOutput(job.outputs, output);
    labelOutput(output);
}
```

Keep `exposeOutput`, although it is short: #24225 calls it from two places.

**Is the star in the right place at all?** Strictly, it belongs to the workflow output and not to each dataset: the server turns every copy into its original, so it makes no difference which copy has the star. Grouping the copies in a `WorkflowOutput` would make two stars impossible. But it changes the card, its events and the data that #24225 adds, for a rare case. I wouldn't do that on a release branch, and with one function there is little to gain.

### 3. Move the text rules to a small module (would change)

`WorkflowExtractionForm.vue:41-42`, `:264-272` and `:300-309`.

In the first round this was one function of ten lines, and a module wasn't worth it. Now there are three functions and a limit, they know nothing about the form, and `types.ts` needs one of them (1). They copy rules of the server, so they should be tested exactly. Today the rule about emoji needs a mounted form, two jobs and two clicks.

`WorkflowExtraction/labels.ts`:

```ts
/** Longest name or label of a workflow input, step or output. */
const MAX_LABEL_LENGTH = 255;

/** The first `length` characters, counted as the backend does: an emoji is one, not two. */
function truncate(text: string, length: number): string {
    return Array.from(text).slice(0, length).join("").trimEnd();
}

/** An output label as the backend's `_sanitize_output_label` stores and compares it. */
export function normalizeOutputLabel(label: string): string {
    return truncate(label.trim().replace(/\s+/g, " "), MAX_LABEL_LENGTH);
}

/** `name`, with a number if it is taken. The backend rejects equal names, so the form never picks one. */
export function uniqueName(name: string, taken: string[]): string {
    const takenNames = new Set(taken);
    let unique = name;
    for (let number = 2; takenNames.has(unique); number++) {
        const suffix = ` (${number})`;
        unique = truncate(name, MAX_LABEL_LENGTH - suffix.length) + suffix;
    }
    return unique;
}
```

`WorkflowExtraction/labels.test.ts`, which can replace "shortens a long label of a starred output …" in the form's test:

```ts
import { describe, expect, it } from "vitest";

import { normalizeOutputLabel, uniqueName } from "./labels";

describe("uniqueName", () => {
    it("takes the first free number", () => {
        expect(uniqueName("T", [])).toBe("T");
        expect(uniqueName("T", ["T", "T (2)"])).toBe("T (3)");
    });

    it("shortens a long name to make room for the number, without splitting an emoji", () => {
        const name = "x".repeat(250) + "🧬".repeat(5);
        expect(uniqueName(name, [name])).toBe("x".repeat(250) + "🧬 (2)");
    });
});

describe("normalizeOutputLabel", () => {
    it("collapses spaces and cuts as the server does", () => {
        expect(normalizeOutputLabel(" a \n b ")).toBe("a b");
        expect(normalizeOutputLabel("🧬".repeat(300))).toBe("🧬".repeat(255));
    });

    it("leaves a normalized label as it is", () => {
        const label = normalizeOutputLabel("x".repeat(254) + " y");
        expect(normalizeOutputLabel(label)).toBe(label);
    });
});
```

**Leave `nameInput` and `labelOutput` in the form.** After 1 they only say what counts as taken, and that comes from what the form has selected. In the module, they would need the selection passed in or worked out a second time. The rule that matters is when a name is chosen, and that is in the click handlers, so its tests need the form either way.

### 4. Code that can't run, and repeated checks (small, would change)

- **`WorkflowExtractionForm.vue:405-407`:** the fallback for an empty `ownLabel`. The rename window doesn't accept an empty name, and otherwise the fallback gives the same text that `toExtractionOutput` already chose. With 2 it is gone.
- **`:458-469`:** `renameOutput` looks up the output again, with three errors. `toRenameOutput` already does that. `renameInput` was simplified this way in the first round. The code is in 1.

### 5. With #24225, a copy can take the star from a locked output (when merging)

`WorkflowExtractionForm.vue:393` and `:398-404`.

#24225 locks the star of an output that the notebook's report uses. Only that output is marked, not its copies. This branch's rule takes the star away when a copy is starred. I ran it in the merged form with 1 to 4. The current `exposeOutput` does the same (read, not run):

| Action | Output (locked) | Copy |
| --- | --- | --- |
| Open | starred | - |
| Star the copy | - | starred |
| Remove that star | - | - |

The output then has no star, and its button is disabled. Only unchecking and checking the step brings the star back. Neither branch has this problem alone, the merge shows no conflict for it, and no test from either branch covers it.

**In the merge, lock the copies too:**

```ts
/** The notebook report uses this output or a copy of it, so its star stays where it is. */
export function isStarLocked(outputs: ExtractionOutput[], output: ExtractionOutput): boolean {
    return outputs.some((other) => other.referenced_by_report && other.output_name === output.output_name);
}
```

Use it instead of `output.referenced_by_report` in `onOutputToggle`, and in the card for `:disabled` and `reportLockTitle`. With that the star stays on the output in all three steps. Add a test for it there.

## What 1 to 4 mean for #24225

I merged both versions with `f65c07955a2`.

| | Conflicts in the form | In `types.ts` |
| --- | --- | --- |
| Now | 3 | 2 |
| With 1 to 4 | 3, in the same places | 2, in the same places |

So the proposal costs nothing there. Resolve them as [the last review](subagents/rescope_review.md) says, and also:

- `onJobSelect` merges without a conflict, but calls `exposeOutput(output)`. It must be `exposeOutput(job, output)`. `vue-tsc` reports it.
- #24225's line for `label` in `toExtractionOutput` must not come back, because it isn't normalized.
- Add finding 5.

With these, and `mountForm("history-1", "page-1")` in the three notebook tests from here, all tests of the merged form and card pass.

## Looked at and fine

- **`ownName`/`newName` and `ownLabel`/`label`:** the pairs mean the same thing and are documented the same way. One shared type would rename fields that the card and #24225 use, and remove no logic. The different words are older than this branch.
- **The `others` parameter:** it is needed only when the form opens. Opening could instead check and star everything in order, but that recalculates the selection for each one. The parameter is simpler.
- **Typed labels:** an input that is renamed to a taken name gets a number, an output is refused. That was decided when the scope was expanded, and the code shows it clearly.
- **`exposedOutputs`:** it replaces two copies of the same conditions. Good.
- **Existing helpers:** `cloneStepWithUniqueLabel` and `generateUniqueName` in `ServiceCredentials.vue` number in other formats and have no limit. Neither fits.
- **Size:** the form is far below 1000 lines.

## How it was checked

In a copy of `client/` under `/var/tmp/N/thermo`, removed afterwards. No server was run.

- **With 1 to 4:** the form's 56 tests and the new ones pass. `vue-tsc`, eslint and prettier report nothing.
- **Random comparison with the current form:** 50 forms, half from a notebook, with 1250 actions, 154 of them renames. Names, boxes, stars, labels (compared as the server stores them) and the reason for a disabled button were always the same.
- **Merged version:** tests only. `vue-tsc` ran with this branch's API types, so it also reported the field that #24225 adds, and nothing else in these files.
- **Not covered:** the browser tests, and the test edits made after `e7f2b6a8c00`.
