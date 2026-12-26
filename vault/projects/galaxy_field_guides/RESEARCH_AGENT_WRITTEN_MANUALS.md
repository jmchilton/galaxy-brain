# Research: manuals written and maintained by agents

Researched 2026-12-26 against the 30 goals in `DESIGN_GOALS.md` and the three outlines. Bracketed numbers refer to the sources in section 5. "Vendor" marks a source that sells or builds the kind of tool it describes. Many of the 2026 studies are preprints.

## 1. What we'd do differently

### 1. Count every workaround as a failed test

**Suggestion.** Goal 23 has an agent follow each tutorial and save evidence. Finishing should not be the pass condition. The follower should see only the published page and the browser, with no outline, Galaxy source or API. It should log every point where it searched, guessed, retried, or used a control under a different name than the page gives. A run that reaches the right answer with a non-empty log fails the page.

**Evidence.** In a study of stale instruction files, 133 agent runs took a stale path. Agents recovered in 130 of them, and none corrected the file. In one condition none of 20 final reports mentioned the problem [1]. In a Microsoft experiment every agent recovered from an outdated page, at up to 38% more tokens [2]. Drasi, which tests its tutorials this way, tells its agent to be naive and literal, blocks web access, and forbids debugging. It reports 18 distinct issues from more than 200 runs [3].

**Why it isn't obvious.** A more capable agent looks like a better tester. It is a worse one, because it repairs the page in its head and a bench scientist can't.

**What changes.** Goal 23 gains a pass rule and an information limit. Goal 26 reports workarounds per page beside completion. The outlines' agent checks mostly read the API, so each also needs one based on what the reader sees on screen.

**Cheap trial.** Run section 2 of `workbook-import` twice, once with the page alone and once with the outline and API access.

### 2. Plant mistakes to measure the reviewers

**Suggestion.** Before trusting an "agent reviewed" status, make copies of a finished page with known defects. Swap a label, drop a step, reverse a fold change, cite the wrong paper, overstate a conclusion. Run the normal reviews and the follower on them. Publish the catch rate for each defect type, and rerun when a skill or model changes.

**Evidence.** In a trial with 607 BMJ reviewers, each test paper had nine planted major errors. Reviewers found 2.58 on average in the first paper, and short training barely helped [4]. In a GitBook experiment one page described a scale backwards. All 12 agent runs that used it reported success with a wrong result [5, vendor].

**Why it isn't obvious.** Goal 26 checks agent scores against human ratings. That measures agreement, and both can miss the same error. Planted defects have known answers and need no expert panel.

The project already has a real case. The old workbook examples used a fruit fly genome for soil and *Vibrio* data, and swapped two replicate labels. Import steps don't depend on either being right, so running them could not have exposed the problem.

**What changes.** Goals 25 and 26. A review status links to that reviewer's catch rate.

**Cheap trial.** Plant ten defects in the finished `sample-sheet-rnaseq` text, two of each kind above. The rate will be rough, but it will show which kinds nobody catches.

### 3. Don't let the test run supply its own answers

**Suggestion.** Record where every expected value came from: an independent calculation, a published source, a definition, or only a Galaxy run. A value from the last group can detect change but can't show the page is right. Values that carry a biological conclusion need one of the first three.

**Evidence.** A study of 24 Java repositories found that model-written test assertions tend to capture what a program does, not what it should do [6]. A later study planted faults in three Python projects. Between 8.4% and 16.9% of generated tests passed on the faulty code and failed on the corrected code, so they protected the fault [7]. Both concern code, and applying them to tutorials is our inference.

**Why it isn't obvious.** "Executed, and the output matches the page" sounds like proof. It is circular if the page's numbers were copied from an earlier run.

**What changes.** Goals 14, 23 and 24. The notebook outline already does this well, with gene counts calculated outside Galaxy. The others are mixed. `workbook-import` plans to replace its scripted GC values with FastQC's after the first run. It should keep both and explain any gap. `sample-sheet-rnaseq` will fill in whether CHD1 makes the significant list from a test run.

**Cheap trial.** Add a "source of value" column to the expected results in `sample-sheet-rnaseq`, then independently calculate those marked "Galaxy run only".

### 4. Test the servers readers use, not just a Galaxy version

**Suggestion.** "Executed on 26.1" doesn't tell readers whether the page works on their server today. Each page should ship a small requirements file listing the minimum Galaxy version, tools and versions, and features. A scheduled job compares it with the public servers. The page then says, for example, "Ready on usegalaxy.org. Not on usegalaxy.org.au: missing a sample sheet tool."

**Evidence.** We queried three public servers on 2026-12-26:

| | usegalaxy.org | usegalaxy.eu | usegalaxy.org.au |
|---|---|---|---|
| Galaxy | 26.2rc1 | 26.1 | 26.1 |
| Default DESeq2 | `+galaxy7` | `+galaxy8` | `+galaxy6` |
| *Sample sheet to tabular* | yes | yes | **no** |

Lab protocols show the wider problem. A project to repeat 193 cancer biology experiments found none described in enough detail to repeat without asking the authors [9].

**Why it isn't obvious.** CI encourages thinking in versions, but readers choose a server and its administrators choose the tools.

**What changes.** Goals 23, 25 and 27. Goal 27 re-runs on a schedule and per release, but a server can change its tools at any time.

**Cheap trial.** A short script over `/api/version` and `/api/tools/<id>` for the three guides. Run it at build time. None of the three servers returned a cross-origin header to our test request, so a check from the reader's browser would probably be blocked.

### 5. Separate reviewers by what they see, not by role

**Suggestion.** Goal 25 has separate agents for science, Galaxy steps and teaching. If all three read the same draft, they share its framing. Give the science reviewer the results and the cited paper, but not the draft. It writes its own "can conclude" and "can't conclude" lists, and a second step compares them with the page. Every interpretive sentence should also point to a supporting passage and keep its limits: organism, sample size, conditions.

**Evidence.** Across more than 350 models, two models that were both wrong gave the same wrong answer 60% of the time on one leaderboard. More accurate models had more correlated errors [10]. In a 2026 preprint, nine model judges carried about two independent votes' worth of information [11]. The errors also lean one way. A study of 4,900 model-written summaries of scientific texts included a direct comparison with human-written ones. The models' summaries were nearly five times as likely to contain broad generalizations (odds ratio 4.85). Asking for accuracy did not fix it [12].

**Why it isn't obvious.** Specialist reviewers look independent. Different instructions don't supply different evidence.

**What changes.** Goals 24 and 25. Overgeneralization becomes a named rubric item. A page can't be marked as science reviewed if nobody read the cited paper. The `workbook-import` outline says its paper has not been read in full.

**Cheap trial.** Do the blind version for the CHD1 guide and compare it with section 5 of that outline.

### 6. End with a task that has no steps

**Suggestion.** Finish each tutorial with a short problem that gives a goal, a way to check the answer, and no clicks. Include a fault to find. Let readers know that getting stuck is expected.

**Evidence.** A meta-analysis of 24 studies (2,183 people) compared training that encourages errors with step-by-step or unprompted exploratory training. Most of the studies taught software. The average benefit was d = 0.44. It was larger on later tasks (0.56) and largest on tasks unlike the training (0.80) [13]. This was training, not web tutorials.

**Why it isn't obvious.** Goal 4 wants tasks an agent can check, and goal 26 measures completion. Both reward pages that remove all difficulty. Someone can follow every step and still be unable to import their own spreadsheet.

**What changes.** Goals 4, 24 and 26. The learner measure becomes success on the final task. In `workbook-import`, add a second lab sheet with a misleading header, such as `Sample type`, and ask the reader to import it correctly.

**Cheap trial.** Watch three to five bench scientists do the `workbook-import` problem after the guided part. An agent can't stand in for them here.

### 7. Make status travel with the text, and say what wasn't checked

**Suggestion.** Goals 25 and 27 show status on the page. Agents, feeds and converted copies receive the text without the badge. Put the tested version, last run date and known gaps in the first lines of the Markdown, JSON, feed and OTTR copies. When a page goes stale, its Markdown should open with that notice. The visible status should also name the largest missing check, such as "No biologist has reviewed the interpretation."

**Evidence.** Agents can follow stale text. With an outdated page, one model wrote obsolete API addresses in 10 of 15 runs, against 0 of 15 with the corrected page. Another model checked a second source and was never misled [2]. Generic AI labels are poor signals for people as well. In an experiment with 433 participants in China, a "detected as being generated by AI" label lowered the credibility of correct science posts and *raised* that of false ones [14]. In a 40-person news study, detailed disclosures lowered trust and one-line disclosures didn't, though both led to more source checking [15].

**Why it isn't obvious.** Status looks like a design element, so it gets built as a component. Components are what plain-text exports lose.

**What changes.** Goals 1, 14, 25, 27, 28 and 29. Goal 28 should rank page Markdown above `llms.txt`. Ahrefs found that 97% of `llms.txt` files on 38,000 sites received no requests in May 2026 [16, vendor]. Keep the file, but don't spend design effort on it.

**Cheap trial.** Mark a sample page stale, give an agent only its Markdown, and ask for help with the task.

### 8. Test whether agents can leave things alone

**Suggestion.** Include cases in the benchmark where the right answer is "no change", "link to the GTN" or "don't write this". Score those separately.

**Evidence.** DoGBench tests agents on maintaining user documentation, and 87 of its 292 items call for no change. The best agent scored 47.3 out of 100 on held-out items. In 30.1% of failure traces, agents stopped at the first plausible page and left others stale [17, vendor authors]. Ona's documentation agent tried to document internal changes until told what to exclude, and running it on every commit was too noisy [18, vendor].

**Why it isn't obvious.** Benchmarks usually start from pages that exist. Unneeded edits look like diligence, and each one uses up the time of the maintainer who answers for the page.

**What changes.** Goals 3, 26 and 27. Maintenance proposals arrive as one batch per week, except for broken pages.

**Cheap trial.** Take ten merged Galaxy client changes, five of which affect an outline. Ask the updating skill which pages need work.

## 2. What others have tried

- **Drasi (Microsoft, 2026).** After an infrastructure update broke every tutorial, a four-person team built weekly agent runs in clean containers. Failures open issues. The post gives no false alarm rate or cost [3].
- **GitHub Agentic Workflows (2026).** A daily documentation updater had 57 of 59 pull requests merged. A "noob tester" had 9 of 21 merged, which the authors attribute to its exploratory nature. Merge rate is not accuracy [19, vendor].
- **Ona (2026).** Per-commit runs were abandoned for a daily batch. The team reports about 30 seconds to review each draft [18, vendor]. That is fast approval, not evidence of careful review.
- **Wikipedia (2025).** A trial of AI summaries, opt-in and labeled "unverified", was paused after editors objected. A warning label did not settle concerns about credibility [20].
- **Microsoft Learn (2026).** The author of a well-known Git diagram found a garbled, uncredited version there, with wrong arrows and nonsense text, and attributes it to an AI image generator [21]. We found no statement from Microsoft. Our figures should be captured or scripted, never generated.

## 3. What the studies say

- **Quality.** The best agents are well short of maintainers' standards on DoGBench. The common faults were unfinished tasks (45.5% of submissions), technical errors (36.6%) and thin coverage (32.5%). Fabrication was rarer, at 6.1%. Each agent ran once per item, and the rubrics are partly model-written [17].
- **Review.** In 119 cases where a person later edited an agent-changed documentation file, a median of 98.7% of the agent's lines survived [22]. That could mean good text or light review. The study can't tell.
- **Learning.** In a study of 274 online participants, ChatGPT math hints and human tutor hints gave gains that were not statistically different. About 32% of the raw hints failed quality checks before filtering [23]. We found no comparable trial for software or bioinformatics tutorials.
- **Execution.** Running tutorial code blocks naively succeeded 26% of the time. Human annotation roughly doubled that, yet no tutorial ran completely [8].
- **Simulated readers.** On a site with 17 planted usability problems, simulated users surfaced 9 and a small human report contained 11. They found different problems, and people did better on discovery and interaction (5 of 7 against 2 of 7) [24]. Use agents before human testing, not in its place.

## 4. Where the evidence is weak or conflicts

- **No study matches this project.** Most agent evidence concerns developer documentation, code or news. We found none on agent-written tutorials for bench scientists.
- **Disclosure.** Studies disagree on when labels lower trust [14, 15]. We found none that tested "agent written, human approved", so test our own wording.
- **Error help in manuals.** A 42-person experiment had mixed results: readers corrected some errors better, but detected others worse and took longer [25]. A 2020 review is more positive [26]. This is why suggestion 6 asks for practice, not longer troubleshooting text.
- **Files for agents.** Ahrefs found `llms.txt` almost unread [16]. GitBook credits `llms-full.txt` with helping its agents around a broken link [5]. The first measures ordinary traffic and the second one fictional product, so both can be true.
- **Vendors.** Several measured results come from companies that sell related products. Two DoGBench authors work for one [17].
- **Suggestion 4** rests mainly on our own server checks from one day.

## 5. Sources

We opened each source except where noted.

1. Mehtiyev et al., [When Instruction Files Go Stale](https://arxiv.org/abs/2611.09802), preprint, November 2026. Three stale instructions, 22 tasks, two models.
2. Microsoft, [Do inconsistent docs hurt AI coding agents?](https://developer.microsoft.com/blog/do-inconsistent-docs-hurt-ai-coding-agents/), 2026-11-25. About 140 runs, one product.
3. Microsoft, [How Drasi used GitHub Copilot to find documentation bugs](https://opensource.microsoft.com/blog/2026/04/09/how-drasi-used-github-copilot-to-find-documentation-bugs/), 2026-04-09. Project account.
4. Schroter et al., [What errors do peer reviewers detect?](https://researchonline.lshtm.ac.uk/id/eprint/6900), *J R Soc Med*, 2008. Abstract read.
5. GitBook, [What documentation defects cost AI coding agents](https://www.gitbook.com/research/docs-defect-experiment), 2026-12-25. 84 runs, one fictional API.
6. Konstantinou et al., [Do LLMs generate test oracles that capture the actual or the expected program behaviour?](https://arxiv.org/html/2410.21136v1), preprint, October 2024. GPT-3.5 only.
7. Charoosaei et al., [On the Risks of using LLM-Generated Tests for Regression Testing](https://arxiv.org/html/2610.11835), preprint, 2026-10-08. 145 pull requests, artificial faults, one model.
8. Mirhosseini and Parnin, [Docable](https://par.nsf.gov/servlets/purl/10196169), ESEC/FSE 2020. Over 600 tutorials.
9. Errington et al., [Challenges for assessing replicability in preclinical cancer biology](https://elifesciences.org/articles/67995), *eLife*, 2021-12-07. The page didn't load, so we read the abstract through Europe PMC.
10. Kim et al., [Correlated Errors in Large Language Models](https://arxiv.org/abs/2506.07962), ICML 2025. Abstract read.
11. Kohli, [Nine Judges, Two Effective Votes](https://arxiv.org/abs/2605.29800), preprint, 2026-05-28. Abstract read. Mainly language inference tasks.
12. Peters and Chin-Yee, [Generalization bias in LLM summarization of scientific research](https://arxiv.org/abs/2504.00025), *Royal Society Open Science*, 2025-04-30. Abstract read. Ten models, now superseded.
13. Keith and Frese, [Effectiveness of error management training](https://www.humanw.tu-darmstadt.de/media/orgpsy/preversioneffectivenessoferrormanagement.pdf), *J Applied Psychology*, 2008. Author version.
14. Lin and Zhang, [Visible sources and invisible risks](https://jcom.sissa.it/article/pubid/JCOM_2501_2026_A09/), *JCOM*, 2026-03-09. Two topics, single-item ratings.
15. Prajod et al., [Full Disclosure, Less Trust?](https://arxiv.org/abs/2601.09620), preprint, January 2026.
16. Ahrefs, [97% of llms.txt files never get read](https://ahrefs.com/blog/llmstxt-study/), 2026-06-15. Its own customers' sites.
17. Liu et al., [DoGBench](https://arxiv.org/html/2609.39909), preprint, 2026-09-30.
18. Ona, [Docs automation](https://ona.com/stories/docs-automation), 2026-02-12.
19. GitHub, [Meet the Workflows: Continuous Documentation](https://github.github.com/gh-aw/blog/2026-01-13-meet-the-workflows-documentation/), 2026-01-13.
20. TechCrunch, [Wikipedia pauses AI-generated summaries pilot](https://techcrunch.com/2025/06/11/wikipedia-pauses-ai-generated-summaries-pilot-after-editors-protest), 2025-06-11. Secondary source.
21. Driessen, [15+ years later](https://nvie.com/posts/15-years-later/), 2026-02-18. First-person account.
22. Yamasaki et al., [Who Writes the Docs in SE 3.0?](https://arxiv.org/html/2601.20171), preprint, January 2026.
23. Pardos and Bhandari, [ChatGPT-generated help and learning gains](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0304013), *PLOS ONE*, 2024-05-24. ChatGPT 3.5.
24. Holter et al., [UXCascade](https://arxiv.org/html/2601.15777), preprint, January 2026. One prototype site, 32 agents, feedback from 10 lay users.
25. Lazonder and van der Meij, [Effect of error information in tutorial documentation](https://doi.org/10.1016/0953-5438(94)90003-5), *Interacting with Computers*, 1994. Abstract read through OpenAlex.
26. Van der Meij and Flacke, [A review on error-inclusive approaches to software documentation and training](https://research.utwente.nl/en/publications/a-review-on-error-inclusive-approaches-to-software-documentation-/), 2020. The page refused our request, so we read the abstract through OpenAlex.
