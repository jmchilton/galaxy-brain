Run via Claude Opus 5.6.

No refactoring of the base branch was performed; this is only an assessment. Before a PR, the 19 commits should become 5: two refactorings that don't change behavior, the two fixes, and the browser tests. The recipe below makes them, and I tried it on `6eea1ee688d`, and again on `cf10ac23bc3` while polishing. Neither refactoring needs a PR of its own.

# Baseline refactor

## The history it should have

| | Commit | Files | Lines |
| --- | --- | --- | --- |
| 1 | Share the card helpers of the extraction form tests | form test | +27 -35 |
| 2 | Collect the checked inputs and starred outputs of the extraction form in one place | form | +32 -48 |
| 3 | Number extracted inputs only when two checked ones share a name | form, `types.ts`, `labels.ts`, tests | +114 -41 |
| 4 | Number equal labels of starred outputs | the same | +196 -34 |
| 5 | Test extracting inputs and starred outputs with equal names | browser tests, `navigation.yml` | +91 |

## What belongs before the fix

- **Test helpers: yes (1).** They replace four local functions and work on the tests of `release_26.2` as they are. The helpers that only new tests use come with those tests.
- **`selectedInputSteps` and `exposedOutputs`: yes (2).** They replace repeated conditions in the form. Both fixes need them.
- **`labels.ts`: no.** Its limit of 255 characters for numbered names, and its way of counting an emoji, are new behavior. `uniqueName` comes with the inputs (3) and `normalizeOutputLabel` with the outputs (4).
- **`nameInput`: no longer.** The first assessment gave it a commit of its own. That needs a version of it that compares with all inputs, which the next commit would replace. Commit 3 is easy to review without that step.

**Why not a separate PR:** the two refactorings are small, and their only use is in the fixes. They do come first, so they can still be split off as a [baseline branch](../../../../../agents/gx_branches/DECOMPOSE_BASELINE_CHANGES_AND_POLISH.md).

The two fixes can be reviewed one at a time, but 4 builds on 3.

## How it was checked

In a temporary clone, removed afterwards:

- **Nothing is lost:** after commit 5, all files are identical to `6eea1ee688d`.
- **Commits 1 and 2 change no behavior:** the 48 tests of `release_26.2` pass on both, with only the helpers changed. I also compared the form of commit 2 with the one of `release_26.2` at random: 60 forms, half from a notebook, and 1500 actions. The cards, the button, the reason it is disabled and what is sent to the server were always the same. The same comparison fails on commit 3, as it should.
- **Commits 3 and 4 are the fixes:** 5 of the form's tests fail without commit 3, and 6 without commit 4. All pass with them.
- **Lint and types:** eslint and prettier report no errors for commits 1 to 4, and `vue-tsc` none for 1 to 3. For the final files it was already run on the branch, without errors.
- The browser tests weren't run here.

**Again while polishing,** on `cf10ac23bc3`, which has two more commits. They end up in commit 4. One line of the script had to follow a changed comment, and the message of commit 4 names mapped steps. All files are identical to `cf10ac23bc3`, and the form's tests pass on commits 2, 3 and 4. The random comparison, lint and types weren't repeated.

## Recipe

The old branch is on John's fork, so putting the new history there under the same name needs a force push. That is his decision. The recipe makes a new local branch and pushes nothing.

1. Save the script below outside the repository, for example as `/var/tmp/N/recipe.py`.
2. Run this in a clean worktree. The last command must print nothing.

```bash
TIP=$(git rev-parse extraction_unticked_input_names_26_2)
git switch -c extraction_unticked_input_names_26_2_clean 11dcd0b704f
python3 /var/tmp/N/recipe.py $TIP
git diff $TIP
```

If the branch changes first, the script takes the new code from `TIP`. It stops with an error if it can't find a piece of text that it needs. New tests end up in commit 4 unless they are added to the script. Run the form's tests on commits 3 and 4 again in that case.

<details><summary>recipe.py</summary>

```python
import re, subprocess, sys

TIP, BASE = sys.argv[1], "11dcd0b704f"
H = "client/src/components/History/"
FORM, TEST = H + "WorkflowExtractionForm.vue", H + "WorkflowExtractionForm.test.ts"
TYPES, LABELS, LTEST = (H + "WorkflowExtraction/" + f for f in ("types.ts", "labels.ts", "labels.test.ts"))
TRAILER = """Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01S9mD3nNY1EtZPF317X5Cgg"""

def git(*args):
    return subprocess.run(["git", *args], check=True, stdout=subprocess.PIPE, text=True).stdout
def write(path, text):
    open(path, "w").write(text)
def commit(*message):
    git("add", H)
    git("commit", "-q", *[a for m in (*message, TRAILER) for a in ("-m", m)])
def sub(text, old, new):  # exactly once, or stop
    assert text.count(old) == 1, old
    return text.replace(old, new)
def cut(text, start, end):  # from start up to end
    i = text.index(start)
    return text[i : text.index(end, i)]
def it(title):  # one test of TIP
    return cut(test, f'        it("{title}', "\n        });\n") + "\n        });\n\n"

form, test, types, labels, ltest = (git("show", f"{TIP}:{p}") for p in (FORM, TEST, TYPES, LABELS, LTEST))
form0, test0, types0 = (git("show", f"{BASE}:{p}") for p in (FORM, TEST, TYPES))

# 1. Test helpers
helpers = cut(test, "function card(", "// ── Tests")
select = cut(helpers, "/** Check or uncheck a card. */", "/** Open the rename window")
t = sub(test0, "// ── Tests", sub(helpers, select, "") + "// ── Tests")
t = re.sub(r"(?ms)^ {8}(async )?function (card|renameOutputVia|labelStepVia)\(.*?^ {8}\}\n\n", "", t)
t = sub(t, cut(t, '            card(wrapper, 1).vm.$emit("rename");', "\n            expect(inputJobOf"),
        '            await renameVia(wrapper, 1, "rename", "myfile.txt");\n')
t = re.sub(r"renameOutputVia\(wrapper, (\d)", r'renameVia(wrapper, \1, "rename-output"', t)
t = re.sub(r"labelStepVia\(wrapper, (\d)", r'renameVia(wrapper, \1, "label-step"', t)
write(TEST, t)
commit("Share the card helpers of the extraction form tests",
       "One helper opens the rename window for inputs, outputs and steps.")

# 2. Collect what is selected
end = "/** Step labels for checked tool steps"
new = cut(form, "/** Checked inputs, the only ones", end)
new = sub(new, "(output) => output.label)", "(output) => output.label.trim())")
new = sub(new, "label: output.label,", "label: output.label.trim(),")
f = sub(form0, cut(form0, "/**\n * A parallel mapping for `checked` input", end), new)
unnamed = "const hasUnnamedSelectedOutputs", "function hasDuplicates"
f = sub(f, cut(form0, *unnamed), sub(cut(form, *unnamed), "!output.label)", "!output.label.trim())"))
f = sub(f, "    type ExtractionRow,\n", "    type ExtractionOutput,\n    type ExtractionRow,\n")
write(FORM, f)
commit("Collect the checked inputs and starred outputs of the extraction form in one place",
       "No change in behavior.")

# 3. Inputs
f = sub(f, "import {\n    type ExtractionOutput,",
        'import { uniqueName } from "./WorkflowExtraction/labels";\nimport {\n    type ExtractionOutput,')
f = sub(f, cut(form0, "/** Append a numeric suffix", "async function extractWorkflow"),
        "// Names are stored when an input is checked or renamed. Computed from what is checked, they could\n"
        "// change when the user checks another input.\n\n"
        + cut(form, "/** Name an input apart", "/** Label a starred output"))
opening = "            const rows = result.jobs.map", "        }\n\n        warnings.value"
f = sub(f, cut(form0, *opening), cut(form, "            jobsList.value = result.jobs.map", "            exposedOutputs.value.forEach"))
selecting = "                output.exposed = false;\n            });\n        }\n"
f = sub(f, selecting, selecting + """        if (job.checked && isInputStep(job)) {
            // Its name may have been taken by now.
            nameInput(job);
        }
""")
renaming = "async function renameInput(", "async function renameStep("
write(FORM, sub(f, cut(form0, *renaming), cut(form, *renaming)))
y = sub(types0, "    /** Modifiable name used for the workflow input in the generated workflow. */\n",
        cut(types, "    /** What the input is called", "    newName: string;"))
y = sub(y, "    }\n    return {\n        id: job.id,", "    }\n    const name = defaultInputName(outputs);\n    return {\n        id: job.id,")
write(TYPES, sub(y, "        newName: defaultInputName(outputs),", "        ownName: name,\n        newName: name,"))
write(LABELS, sub(labels, cut(labels, "/** An output label ", "/** `name`, with"), ""))
write(LTEST, sub(ltest.split('\ndescribe("normalizeOutputLabel"')[0], "normalizeOutputLabel, ", ""))
t = sub(t, "/** Open the rename window", select + "/** Open the rename window")
toast = cut(test, "            expect(Toast.info).toHaveBeenCalledWith(\n                'Another", "        });\n")
after = '(card(wrapper, 1)).newName).toBe("myfile.txt (2)");\n            expect(wrapper.findComponent(GButton).props("disabled")).toBe(false);\n'
t = sub(t, after, after + toast)
before = '        it("disables submit when two exposed outputs share'
t = sub(t, before, it("numbers the input that is checked") + it("drops the number") + before)
last = '"Step labels must be unique and distinct from input names",\n            );\n        });\n'
t = sub(t, last, last + "\n" + it("numbers an input whose name a step")[:-1])
before = '        it("pre-stars referenced'
write(TEST, sub(t, before, it("gives the name of an input") + before))
commit("Number extracted inputs only when two checked ones share a name",
       """A deleted dataset, or an input that a notebook doesn't use, is listed
but not checked. It kept its name from the input below it, which became
"Table (2)" and couldn't be renamed back. Only checked inputs are sent
to the server, so only their names count. Checking an input whose name
is taken numbers that input. Labels of checked steps count as taken too,
because they share the names with the inputs.

Renaming an input to a taken name now says that a number was added.""")

# 4. Outputs
git("checkout", TIP, "--", H)
commit("Number equal labels of starred outputs",
       """Starring the outputs of two runs of a tool on one dataset disabled the
button that creates the workflow, because both got the same label. A
notebook could open the form that way. The second label now gets a
number, as for inputs. A label that the user types is still refused if
it is taken.

An output and its copy in the history are one workflow output, and the
server refuses labels for more than one. So only one of them can have
the star. An element of a mapped output that was copied into the history
has none, because only the whole collection can be a workflow output.""")

# 5. Browser tests, and anything else
git("checkout", TIP, "--", ".")
commit("Test extracting inputs and starred outputs with equal names")
```

</details>
