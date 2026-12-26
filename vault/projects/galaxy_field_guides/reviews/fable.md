> Independent review by a Claude Fable subagent, 2026-12-26. Kept as written; see [`GOAL_CANDIDATES.md`](../GOAL_CANDIDATES.md) for what was checked and what we propose.

# Galaxy Field Guides: design-goal review

Basis: I read `index.md`, `DESIGN_GOALS.md`, `INITIAL_GUIDES.md`, the three guides' `SOURCES.md` and `OUTLINE.md`, and the three blocker notes. Spot checks against local checkouts are listed at the end. I did not open galaxy-hub, the GTN repository, Zenodo, ENA/GEO or any GitHub PR, so every claim the documents make about those is taken as stated.

## 1. Verdict

The goals are a sound base for the site and a weak base for the content pipeline. About twenty of the thirty describe the container (hub compatibility, metadata, feeds, vendoring, conversion), and those are specific and mostly checkable. The part that carries the risk, agents producing tutorials that are true and that a scientist can follow, rests on goals 23 to 27, which say what happens but not in what order, against what environment, or at what cost. The three outlines show the gap: all were written with no Galaxy run, and each lists a page of "unverified" items and upstream dependencies that no goal governs. The plan needs goals about evidence and dependencies before it needs feeds or OTTR.

## 2. Proposed new goals

**1. Run before writing.** No outline is approved, and no prose drafted, until an exploratory run on a real server has recorded every expected value the guide will state. Facts carry a source class (observed in a run, read in a primary source, computed outside Galaxy, read from code), and only the first two may appear in a published page.
*Prevents:* goal 23 places execution "before publication", so three outlines are awaiting review on predicted results. The workbook guide's payoff, the 6-LMG bump among 14 curves, is "the main thing to test" (`workbook-import/OUTLINE.md` §8); notebook §8 says sort, join, cut and count were "imitated".
*Met when:* every expected value in an outline links to a run artifact, and a lint rejects "unverified" in anything sent for review.
*Cost:* low. It reorders work that goal 23 already requires.

**2. One step record per guide.** Each hands-on step exists once, as structured data: instruction, UI labels, expected result, assertion, screenshot target. The prose, the agent check, the replay script and the screenshots are rendered from or linted against it. Each step has a stable ID.
*Prevents:* goals 22 and 23 allow prose, checks and screenshot scripts to be three artifacts that drift. The outlines already hold values in two places (the workbook table in §3 and the checks in §4.4), and labels that differ by surface ("Rule-based Data Import" and "Rule Based Data Import", §8).
*Met when:* changing a count or a label in one file changes the page and the check, and a mismatch fails CI.
*Cost:* medium, and it shapes the content model, so it conflicts with "plain Markdown by default" (goal 8) unless the record lives beside the Markdown and is linted against it.

**3. Reader-equivalent execution.** The executing agent gets the published text, a browser and a fresh account, and nothing else: no API, no source, no outline. A separate oracle checks state through the API. Each "likely mistake" the page names is triggered and its message recorded.
*Prevents:* goal 23's "an agent follows" can be satisfied by an API recipe. The notebook use cases "drive Galaxy through its API" (`notebook-to-workflow/SOURCES.md`), and the sample-sheet builder steps are "read from source, not observed" (§8).
*Met when:* evidence holds two separate logs, and the executor's tool list contains no API client.
*Cost:* medium to high per run; this is the main recurring spend.

**4. Declared environment and visible availability.** Every guide declares the Galaxy version range and exact tool versions it needs. CI runs on a project-controlled server built from that declaration. Public servers are probed, not load-tested, and the page shows where the guide works today.
*Prevents:* "no checked server has everything" (`sample-sheet-rnaseq/OUTLINE.md` §8), and usegalaxy.eu has no Extract Workflow button (notebook §8). Readers would fail at step one with no warning, and goal 27's scheduled reruns would put 128-job workflows on public servers.
*Met when:* the page header names servers and dates from a probe, and no scheduled job runs tools on a public server without a stated quota.
*Cost:* medium: one maintained Galaxy with pinned tools.

**5. Tracked upstream dependencies with publish gates.** Each guide lists the unmerged PRs, open bugs, external records and workarounds it depends on, each with a pin, a fallback and a condition that blocks publication or triggers a recheck. Bugs found while authoring are filed, and each workaround in the text is tied to the issue that removes it.
*Prevents:* the first three guides depend on iwc#1583, iwc#1584, galaxy#24225 and two parser bugs. The workbook guide teaches "count the rows" for a silent data-loss bug with no rule for removing the advice once the fix ships.
*Met when:* a machine-readable file per guide, and CI flags a merged or closed dependency.
*Cost:* low.

**6. Works on the reader's own data.** Each guide states what the reader changes to reuse it and where it stops working, and execution includes one off-path run on different data.
*Prevents:* guides that pass only on their golden path. The notebook guide avoids seven defects by construction (§8 table: quoted names, copied datasets, inline results); a reader's own history will hit them. The workbook guide uses text names while labs number samples 1, 2, 3.
*Met when:* a "with your own data" section exists and has its own run evidence.
*Cost:* medium, and it will delay guides for features that are not ready, which is the point.

**7. Supporting artifacts are owned and tested.** Companion workflows, teaching spreadsheets, Zenodo deposits and replay scripts are versioned with the guide, licensed, tested in CI and have a named home and owner.
*Prevents:* the RNA-seq guide needs a workflow that "doesn't exist" (§8) and may have to carry a pinned copy of #1583 indefinitely. Goal 23 says "associated workflows have tests" but not where they live or who maintains them.
*Met when:* every artifact a page links has a checksum, a test and an owner in the repository.
*Cost:* low to medium.

**8. Bounded human review.** The maintainer's approval is made from a generated review packet (run evidence, science claims with sources, diffs since last approval) sized to be read in a stated time, and a maintainer's portfolio is capped.
*Prevents:* goal 2 decaying into rubber-stamping as goal 27 generates fix proposals across many pages.
*Met when:* the packet exists, approval records which packet version was approved, and time per approval is measured.
*Cost:* low.

**9. Step-addressable reader feedback.** Every step has a "this didn't work" route that opens an issue carrying the step ID, the page version and the reader's server.
*Prevents:* goal 26 promises to measure where learners get stuck, but a static site with no accounts has no mechanism.
*Met when:* a report from a page arrives pre-filled. Depends on goal 2 above.
*Cost:* low.

## 3. Changes to existing goals

- **18 to 20, defer; link instead of embedding.** The license is unresolved (open question), 147 of 178 files need a converter, and the RNA-seq outline (§6) already found three FAQs whose labels differ from the 26.2 client. Goal 19 forbids fixing them in place, so embedding stale verbatim text inside an executed tutorial conflicts with goal 23. This is the largest cost in the goals for the least reader value.
- **26, shrink.** "Check agent scores against human ratings" and learner measurement are a research programme. Keep one metric for now: completion by the reader-equivalent agent, per step. Defer the benchmark set.
- **24 and 25, merge and define.** Three reviewer agents plus a scored rubric is heavy for three pages. "Expert reviewed" has no definition, and the open question on "published" leaves it optional, so science is approved by a maintainer who may not be a domain scientist. State who must check the science claims.
- **29, split.** Keep the rule that every component has a plain-text fallback. Defer the OTTR converter until someone asks for it; no consumer is named.
- **23 and 27, specify.** "A real Galaxy server" must say which (see new goal 4). Goal 27 needs a cost ceiling.
- **4, tighten.** "An agent can check" is satisfied too easily. Workbook §5's check is that an archive web page contains `11.6 : 88.4`; §1's is a row count on a downloaded file. Neither checks anything the reader did in Galaxy. Require checks on Galaxy state, and accept that paper exercises (RNA-seq §8) are uncheckable teaching content.
- **3, make it leave a record.** "Covers only what is missing" can't be tested. Require the search result and the overlap decision in the guide's sources; the notebook guide repeats most of GTN heatmap2 and says so only in an outline.
- **21, narrow.** "Works across agent harnesses" doubles testing. Pick one harness, keep skills readable.
- **8, 11 and 12, possible conflict (inferred).** GTN-shaped fields under strict validation here must also pass the hub's schema after the move. I did not read the hub's `content.config.ts`; goal 10 should test frontmatter, not only rendering.
- **15, 16, 17, 28:** sound, cheap to add later, and should not be in the first milestone.

## 4. Initial guide outlines

**workbook-import.**
- The question is partly manufactured. §1 asks whether each library "contains the phage its label says", but §3 says the archive already records 6-LMG as a mixture, and the lab sheet is "made for teaching" with a single-phage label. The guide should say the label was simplified, or it teaches a false history of the data. The full paper was not read (§3, §8).
- The GC assertion in §4.4 was tuned on script output for three of seven libraries, and the forward/reverse peaks differ (62% and 66%), which suggests read quality affects the signal. The thresholds fit the data they were derived from.
- The result depends on telling curves apart by colour among 14 lines; nothing addresses goal 30.
- §3 has the reader rename headers in a spreadsheet application. No agent check covers it, and the "wrong sheet in front" mistake depends on the application.

**sample-sheet-rnaseq.**
- The teaching pivot is TEF4 at adjusted p = 0.097 against a cutoff of 0.1 (§5, §7). The extension notes it vanishes with a different counting route, and servers differ between DESeq2 `+galaxy7` and `+galaxy8`. A check that close to a threshold will flip. Assert the lesson (a gene near the cutoff exists), not the gene.
- Thresholds are chosen "because they are the values in the workflow's tests" (§4.4), on two replicates of 5% of reads. PHO84 is phosphate-responsive, and with culture conditions unrecorded the headline gene could reflect culture differences (my inference; §5 partly concedes it).
- Five objectives, a required custom workflow and a second organism on paper in one "Introductory" hour is overloaded.

**notebook-to-workflow.**
- Two Zenodo records disagree on the sample key (§3). The outline picks one without saying how it was decided. Check against GEO before any text is written.
- Twenty minutes for eight parameter-exact tool steps is optimistic, and those steps are prerequisites, not the subject.
- The golden path exists to dodge PR 24225's defects (§8), and the feature runs on one public server at a release candidate.

**What this says about the goals.** Each outline spends its risk section on things no goal covers: unrun predictions, unmerged upstream work, server availability, and artifacts that must be built. Section 5 of every outline ("can / cannot conclude") is the best part and no goal requires it; goal 24's rubric should.

## 5. What the plan should prove first

One thin slice of `workbook-import` (§4.2 to §4.4 only), end to end, with no feeds, FAQs, JSON-LD or OTTR:

1. Run it by hand on a local 26.2 server and record real values. This settles whether the 6-LMG bump is visible.
2. Write the step record and render one page with one hands-on component in Astro.
3. Have a browser-only agent follow the rendered page, with an API oracle checking state. Measure completion, run time and cost.
4. Change one UI label in the step record and one expected count; confirm both are caught.
5. Build that page inside a galaxy-hub checkout (goal 10).
6. Time the maintainer's review from the packet.

This tests the four assumptions most likely to be wrong: that an agent can follow reader-facing prose in a browser reliably, that prose and checks can share a source under hub-shaped Markdown, that the hub build is practical, and that human review stays affordable.

## Verified, inferred, not checked

**Verified locally:** the `break` on an empty link cell is at `lib/galaxy/tools/fetch/workbooks.py:299-300` on the local `dev` checkout (`65e6daff233`, not the `release_26.2` commit the notes cite). Local fix branches `workbook_blank_rows_26_2`, `workbook_numeric_cells_26_2` and `workbook_wide_sheets_26_2` exist. "Extract Workflow" appears in `client/src/components/PageEditor/PageEditorView.vue`. Local IWC `main` (`c07557fb`) has `rnaseq-de`, `rnaseq-pe` and `rnaseq-sr` and no sample-sheet workflow directory. Foundry's `foundry-documentation/SKILL.md` line 27 bans "harness"; the local checkout is `9f83fd55`, not the `161947ef` cited. Planemo mentions `sample_sheet` in `planemo/galaxy/activity.py`; I did not confirm that a workflow test can supply a sample-sheet input, which the RNA-seq testing plan (§7.1) assumes.

**Inferred:** the PHO84 confound, the schema conflict on migration, the read-quality effect on GC peaks, and all cost estimates.

**Not checked:** galaxy-hub, GTN content and licences, Zenodo and archive records, PR states, tool versions on public servers, and every numeric value in the outlines.

**Security:** nothing to raise privately.
