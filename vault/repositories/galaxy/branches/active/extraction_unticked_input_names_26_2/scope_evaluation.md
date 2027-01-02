Run via Claude Opus 5.6.

**Recommendation: keep the scope as it is.** It is one topic: the extraction form never chooses a name that it then refuses. The rule for copies belongs to it, because without it the numbers would turn a message in the form into an error from the server. No neighbouring case makes the branch wrong or incomplete.

**The description has to change, not the code.** The title and the prepared issue speak only of unchecked inputs, but more than half of the change to the form is about outputs. Suggested title: "Fix how workflow extraction numbers inputs and outputs with the same name".

Judged at `6eea1ee688d` by reading. Nothing was run. Later, `039e0dd0f40` made the rule for copies right for mapped steps, which doesn't change the scope.

## Possible Decompositions

+412 −146 in seven files, of which +143 −111 is code of the form. The rest is tests and selectors. These are options, not recommendations.

| PR | Contents | Order |
| --- | --- | --- |
| A. Input names | [The first version](alts/original_scope.md): +45 −56 in the form, with its tests. The message after a rename can go here too | First |
| B. Output labels | `labels.ts`, `exposedOutputs`, `labelOutput`, `starOutput` and their tests | After A, because it shares `uniqueName` |

B can't be split further: numbers without the rule for copies lead to the server error.

## Scopes considered

### As implemented (recommended)

Inputs are numbered only against checked inputs and step labels, and starred outputs against each other. An output and its copy share one star. A rename that adds a number says so.

| Pros | Cons |
| --- | --- |
| - The input numbers and the check of output labels came in together (`063fb67738b`, new in 26.2), so this repairs one change<br>- Starring the outputs of two runs on one dataset no longer blocks the form<br>- Only the form changes, not the server or the API<br>- One function makes every number | - A reviewer has to learn two rules, numbers and stars<br>- Three more places to merge by hand with #24225 |

<details>

**Is the rule for copies still the same topic?** Yes. The server turns an output and its copy into one workflow output and accepts one label for it. Before, two stars gave equal labels, and the form blocked. With numbers they would differ, the button would work, and the server would refuse. From a notebook this needs no click, because the server stars both.

**It overlaps with #24225 in one place.** There the server stars only one of them from a notebook, so `starOnce` in `types.ts` (about nine lines, two tests) may be unnecessary after the merge. It is needed on `release_26.2` as it is today. `starOutput` is needed in both, because a user can still star both by hand.

</details>

### Contract: inputs only (not recommended)

The first version, as in the prepared issue.

| Pros | Cons |
| --- | --- |
| - About a third of the code<br>- Matches the issue exactly | - **Create Workflow** is still disabled after two ordinary clicks, with names the form chose itself<br>- The same lines would be changed again in a second PR<br>- It was already judged too narrow, and the expansion has been reviewed and tested |

### Contract: outputs without the rule for copies (not recommended)

| Pros | Cons |
| --- | --- |
| - About 25 lines and three tests less | - A new error from the server, with a database id in it, where the form used to explain the problem |

### Expand: number output labels that the user types (not recommended, closest call)

Renaming an input to a taken name gives it a number. Renaming a starred output to one is refused: the button is disabled with "Exposed output labels must be unique".

| Pros | Cons |
| --- | --- |
| - Inputs and outputs would behave the same after a rename<br>- A few lines, with the message that inputs already have<br>- A reviewer may ask about it | - The difference is as old as the numbers, and the branch doesn't make it worse<br>- The user caused it, sees it at once, and fixes it in the same place<br>- It reverses a deliberate choice, and three existing tests change |

One thing looks a little odd: a typed label that is refused gets a number if its star is removed and set again. The result is valid and visible.

Answer for a reviewer: the form numbers what it chose itself, and refuses what the user typed. Inputs are the exception, because they already worked that way.

### Expand: number step labels (not recommended)

| Pros | Cons |
| --- | --- |
| - Every name would follow one rule | - Steps start without a label, so every clash comes from something the user typed<br>- The form already says that step labels must differ from each other and from input names |

## Follow-ups, not for this branch

- **Typed output and step labels:** numbering them as well. If it is done, do both together.
- **Which output is it?** "Exposed output labels must be unique" doesn't name the label. This matters less now, because only a typed label can cause it.
- **Merging with #24225:** lock the copies of an output that the report uses ([finding 5](thermo_nuclear_review.md)), and check whether `starOnce` is still needed.
- **Left to #24225:** input cards with copies, and names with quotes or line breaks.
- **Dropping a number when its reason is unchecked:** still no. It would rename something the user didn't touch.

## Before the PR

- Change the title in [`index.md`](index.md), and mention the outputs in the prepared issue or the PR.
- `implementation_debrief.md` doesn't exist yet, but the initial debrief and the thermo-nuclear review link to it. The second says that finding 5 is recorded there.
