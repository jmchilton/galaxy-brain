> Independent review by Codex (`gpt-6.3-astra`; its log shows "reasoning effort: none"), 2026-12-26. It read the files on GitHub because its local shell failed. Kept as written; see [`GOAL_CANDIDATES.md`](../GOAL_CANDIDATES.md) for what was checked and what we propose.

# Galaxy Field Guides — independent design review

## 1. Verdict

The goals are a sound starting point, but I would revise them before writing the implementation plan. They specify the publishing machinery in considerable detail while leaving the central promise of the project underspecified. A tutorial can execute successfully, pass its workflow tests, receive three agent reviews and still teach a scientist the wrong thing. The first three outlines already contain examples of that risk. I would make scientific validity, data integrity, reader reproducibility and the reliability of the checks themselves first-class design goals. Several publishing features can wait.

**Evidence and limits.** I read the requested project files, all three source and outline pairs, and the three blocker notes through GitHub on `jmchilton/galaxy-brain` main. The local shell failed during sandbox startup, so I could not establish whether the local checkout differs. I also inspected the Galaxy workbook parser at `fe84c387a65`, the IWC #1583 workflow and tests at `a80c138`, and the #1584 tests at `458316e` through GitHub. I did not run Galaxy, reproduce the analyses, inspect Foundry or Planemo, or independently verify the papers, server installations or current PR statuses. Findings about the outlines below distinguish documented evidence from my assessment.

## 2. Proposed new goals

Ordered by the value I expect them to add.

### 31. **Scientific claims have evidence.**

Every guide distinguishes what the reader observes, what follows from the analysis, what comes from an external source and what remains uncertain. The review record connects each substantive conclusion to its evidence and states the assumptions needed to draw it. A claim that the exercise cannot establish is framed as a hypothesis or removed.

- **Prevents:** Goal 23 certifying a successful analysis whose interpretation overreaches, as in the workbook guide's identification of a mixture from GC content.
- **Met when:** A reviewer can trace every headline conclusion and answer-key claim to an output, source or explicit assumption. Unsupported claims block publication.
- **Cost:** Medium, mostly scientific review time.

### 32. **Sample identity survives the analysis.**

Guides that combine files, metadata or results check that each sample, pair, condition and measurement stays attached to the right identifier. Checks follow the data through transformations and joins. Readers learn how to detect a plausible-looking result produced from incorrectly associated data.

- **Prevents:** Fourteen green datasets with two reverse reads swapped, or a successful DESeq2 analysis with conditions assigned to the wrong count tables.
- **Met when:** Deliberately swapping mates, condition labels or join keys fails a check, even when dimensions, group sizes and job states remain correct.
- **Cost:** Medium. A shared fixture format would help all three guides.

### 33. **A reader can find a working Galaxy server before starting.**

Each guide names at least one publicly accessible environment on which its complete main path has passed. It lists required features, tools, account privileges, reference data and approximate resource requirements. The reader can check these prerequisites before downloading data or beginning a long analysis.

- **Prevents:** The RNA-seq guide passing on a private CI server while none of the public servers checked in its outline can run it.
- **Met when:** A fresh ordinary account completes the guide on a named server. A missing dependency produces an actionable warning before the affected exercise.
- **Cost:** Medium, with recurring maintenance.

### 34. **The checks can detect a wrong answer.**

Each guide defines the results that matter, how they are checked, and how much variation is acceptable. Tests include plausible mistakes that complete successfully but change the answer. Expected results have an independent justification wherever possible. Updating a failed expectation requires an explanation.

- **Prevents:** Goals 23 and 27 turning an incorrect first run into a permanent reference, or accepting an image because it is a nonempty PNG.
- **Met when:** A small set of deliberately incorrect runs fails for the intended reasons. Legitimate numerical and presentation variation passes.
- **Cost:** Medium to high initially. Highest return of the testing investments.

### 35. **The published instructions are sufficient.**

Before publication, a fresh reader or agent completes the main path using only the rendered guide, its linked prerequisites and the stated starting environment. The executor has no access to author notes, replay scripts, expected intermediate files or unpublished corrections. A bench scientist tries each substantially new teaching pattern.

- **Prevents:** Goal 23's replay succeeding because its author knows which buttons, defaults and omitted steps make it work. The notebook guide's eight-tool table is a particularly good test.
- **Met when:** The review records every intervention and undocumented assumption. A subsequent independent run needs no rescue.
- **Cost:** Medium, including scarce human time. Sample new teaching patterns rather than every revision.

### 36. **The materials needed to repeat a guide are versioned together.**

Each published revision identifies its exact datasets, checksums, workflow definitions, tool versions, reference data, example files and expected results. Materials created for the guide have a stable home, a license and a named maintenance responsibility. A reader can retrieve the materials for an earlier revision.

- **Prevents:** Goal 17 preserving a citation to a guide whose companion workflow has changed, whose PR disappeared or whose inputs have been replaced.
- **Met when:** Someone can reconstruct a released exercise from its recorded materials without consulting the author or a moving branch.
- **Cost:** Medium. Existing Zenodo deposits and Git history cover much of it.

### 37. **Publication evidence belongs to a specific revision.**

Approval, execution and review apply to identified versions of the guide and its dependencies. Changes invalidate the affected evidence. Pages distinguish a known incorrect result from an untested environment, a temporary service failure and an overdue review. A known error that could change a scientific conclusion receives an immediate visible warning.

- **Prevents:** Goals 14, 25 and 27 leaving a reassuring execution badge on a materially changed or scientifically incorrect page until its next scheduled run.
- **Met when:** Changing a contrast, input file or workflow invalidates the relevant status. A temporary server outage does not automatically condemn the science.
- **Cost:** Medium. Start with coarse invalidation rules.

### 38. **Readers can transfer the method to their own data.**

Each tutorial explains which properties of the example data the method depends on, what readers must change for another experiment, and when they should stop and seek a different method. Include a short exercise that changes one meaningful assumption or input.

- **Prevents:** Readers applying the notebook workflow to tables with different column meanings, or treating the yeast design and thresholds as a general RNA-seq recipe.
- **Met when:** A reader can identify an incompatible input and explain the necessary change without repeating the worked example.
- **Cost:** Low to medium.

## 3. Changes to existing goals

| Goals | Recommendation |
|---|---|
| **4, 23** | Approve the task-based scope, with verification proportionate to the task. Allow qualitative interpretation with explicit assessment criteria. Apply execution requirements to how-tos too. Defer agent-assisted analyses until the first content types work. |
| **2, 24, 25** | Define publication blockers. Human approval and a successful run are insufficient for novel biological findings or statistical advice. Require competent human scientific review for those claims. Three separate agent reviewers need not be mandatory for a simple interface how-to. |
| **5–10** | Keep the real hub build. Make successful migration of one representative guide, including assets, links, components and metadata, the acceptance test. Tracking every major stack version is an expensive proxy for compatibility. |
| **18–20** | Defer vendoring. Link to FAQs until licensing is settled and repeated reader testing demonstrates a need for embedding. A Liquid converter introduces a second maintained content system. |
| **21–22** | Keep shared executable checks. Avoid making a Foundry refactor a launch dependency. Start with a pinned, documented subset of writing guidance. |
| **26–27** | Split maintenance from research into agent performance. Start with completion, interventions, incorrect results and maintenance cost. Defer public model benchmarks. Budget scheduled runs by jobs, runtime and storage, with limits on retries and public-server use. |
| **15–16, 28–29** | Defer registries, ordered pathways, multiple feed variants and production OTTR conversion. Test one representative Quarto export early if portability is essential. Retain plain-text fallbacks. |
| **30** | Separate accessibility, licensing and operating cost. Static hosting says little about the cost of running Galaxy, retaining histories and generating agent reviews. Give those costs explicit budgets. |

## 4. Initial guide outlines

### Workbook import

`guides/workbook-import/OUTLINE.md`, §§1, 4.4–4.5, 5, 7–8.

The pitch promises to determine whether each library contains its labeled phage. The exercise establishes GC distributions consistent with a mixture and finds independent archive documentation of that mixture. It cannot establish the identity or purity of every library. Reframe the question around finding an unusual library and investigating it.

The proposed peak detector was tried on only three libraries using an external script. The reader sees a MultiQC plot, while the agent checks FastQC tables. Both could satisfy their respective checks while the second peak is unreadable in the plotted figure. Require a reader-visible comparison, ideally isolating the relevant curves.

I confirmed the early `break` on an empty first URI in Galaxy's [workbook parser](https://github.com/galaxyproject/galaxy/blob/fe84c387a65/lib/galaxy/tools/fetch/workbooks.py). The blocker notes document the numeric-name failure separately. The guide needs an explicit decision about supported workbook inputs and checks against the original sample manifest. Counting rows alone misses substitutions.

**Implication:** Goals 31–34 should precede generalizing the workbook example to readers' own spreadsheets.

### Sample sheet RNA-seq

`guides/sample-sheet-rnaseq/OUTLINE.md`, §§3, 4.1, 4.4–4.7, optional extension, 8. See also `SOURCES.md`, “Status” and “Known problems.”

The central teaching workflow does not exist. The [#1583 tests](https://github.com/galaxyproject/iwc/blob/a80c138/workflows/transcriptomics/rnaseq-de-sample-sheet/rnaseq-de-sample-sheet-tests.yml) establish the PHO84 and TEF4 expectations for a list of count tables plus a separate table. They do not establish that the proposed collection conversion, hidden inputs and report work together.

The outline acknowledges uncertainty about biological replication, then interprets adjusted p-values as strong evidence. Make the independence assumption explicit beside the result. Also correct the claim about 10% false alarms on the final list. The [workflow](https://github.com/galaxyproject/iwc/blob/a80c138/workflows/transcriptomics/rnaseq-de-sample-sheet/rnaseq-de-sample-sheet.ga) applies a separate fold-change filter after adjusted-p-value filtering. The stated false discovery guarantee does not automatically carry over to that subset.

The [#1584 test](https://github.com/galaxyproject/iwc/blob/458316e/workflows/transcriptomics/rnaseq-pe-de/rnaseq-pe-de-tests.yml) confirms TEF4's absence. Attributing that difference to the counting route requires controlling the other differences, including the documented DESeq2 version discrepancy.

**Implication:** A passing upstream test supplies useful evidence for a component. The guide needs its own scientific and execution checks.

### Notebook to workflow

`guides/notebook-to-workflow/OUTLINE.md`, §§1, 3, 4.2, 4.6–4.8, 5, 8.

“Which genes change most” asks about effect size. The workflow ranks by raw P value. Change the question or the ranking. The interpretation section partially recognizes this mismatch.

The claim that the cutoff is already incorporated through TREAT is inferred from table behavior and another tutorial's settings. Verify the actual generating analysis before teaching that as fact.

The reused counts table contains all twelve samples. The second heatmap changes the selected genes while retaining both cell types and all stages. Make that explicit. A different image alone cannot demonstrate that the intended comparison refreshed correctly.

The strongest lesson is the deliberate stale interpretation. Extend its test beyond searching for `941` and “luminal cells.” A sentence can remain wrong without containing either string. Inspect the meaning of the reused text and verify every rendered output against the second invocation.

**Implication:** Reusability requires checking data dependencies and assumptions in prose. Extraction success establishes only part of it.

## 5. What the plan should prove first

Build **one thin notebook-to-workflow exercise** before building the publishing system.

Use the two differential-expression tables, one filter, the direction calculation and a grouped count. Embed the counts in a notebook alongside a deliberately dataset-specific sentence. Extract the workflow, repair its report and rerun it on the other table. Leave out the heatmap initially.

Have an independent executor follow the rendered instructions on a named public server. Verify the change from 941 to 115 against independently calculated results. Deliberately reuse the first input and leave the stale sentence in separate runs. Demonstrate that the review process catches both. Record elapsed time, interventions and execution cost.

Render that same exercise inside the hub checkout and retain its revision-specific evidence.

This tests the project's most distinctive promise with three tools and two small inputs. If the team cannot reliably distinguish a correct, understandable second report from a plausible but wrong one, the plan should address that before investing in converters, feeds or a larger catalog.