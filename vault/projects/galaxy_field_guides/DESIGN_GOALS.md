# Galaxy Field Guides design goals

These goals come before the implementation plan. John reviewed the first draft and approved it apart from goal 4. Goals 21 and 29 were reworded from his notes. Goals 31 to 36, 38 and 39 were added on 2026-12-26 after two design reviews and two research reports, and John dropped 37. [`GOAL_CANDIDATES.md`](GOAL_CANDIDATES.md) gives the reasons for each. On 2026-12-30 goal 40 was added, and goals 4, 9, 18, 23, 26 and 29 were reworded to say what was built. `docs/DECISIONS.md` in the repository gives the reason for each choice. A goal keeps its number, so 40 has a section of its own after goals 1 to 4. On 2026-12-31 John decided that a guide may teach GTN material again in its own words, and goals 3 and 19 were reworded.

## Purpose and scope

1. **Agent-powered user documentation.** The project publishes Galaxy tutorials and user docs that agents draft, test, review and maintain through documented skills. The site says so openly.
2. **People stay accountable.** Every page names a human maintainer who decides to publish it and answers for it. Agents can recommend publication but can't approve it.
3. **Complement existing material.** Before drafting, the authoring skill searches the Galaxy Training Network (GTN), the hub and the Galaxy docs, and the outline records what it found. A guide may teach Galaxy basics again in its own words, because the reader needs them where they are used. For the science behind a method, it links to good existing material instead of teaching it again. Some overlap is expected, and the outline says where it is.
4. **Verifiable, task-based content.** Every page guides a reader through something they can do in Galaxy, with a result that a script can check in Galaxy's state. People judge whether the reader understood. The types are hands-on tutorials and short how-tos. Doing a guide's analysis with Orbit, Galaxy's agent, is a second page of that guide and not a type of its own. The content model lets new types be added, each with its own template and quality rubric. News and opinion pieces are out of scope.

## The reader

40. **Written for bench scientists.** The reader knows their biology and their data, may be new to Galaxy, and may read English as a second language. A guide needs no command line and no programming, and explains a Galaxy term by what it does for the reader. It starts from a biological question and ends with an answer the reader can interpret. A guide for a different reader names that reader in its outline and at the top of the page.

## Hub compatibility

5. **Moving into galaxy-hub is an explicit goal.** The site is developed and deployed independently, but its content and components should be able to move into the hub without a rewrite. Design choices that make this harder need a written reason.
6. **Same technical stack.** Use the hub's stack: Astro, Tailwind 4, Vue 3 with Reka UI, and MDX. Track its major versions.
7. **Shared design system.** Use `@galaxyproject/brand-tokens` and the hub's semantic color roles, typography and layout patterns. Treat the hub's `astro/DESIGN.md` as the authority, including its rule that every color has a dark value.
8. **Hub-shaped content.** Follow the hub's conventions: `content/<path>/index.md`, plain Markdown by default, and `components: true` to opt in to MDX. Frontmatter extends the hub's article fields (`title`, `tease`, `tags`, `subsites`, `contributions`).
9. **Portable markup.** Steps, boxes, questions and solutions are ordinary Markdown lists, quotations and `<details>` with fixed first words. One plugin and one stylesheet give them their look, use only shared tokens, and could move into the hub as they are. The same file reads correctly on GitHub, in the hub and in Quarto. A guide that needs something interactive, such as a quiz that marks answers, can opt in to components.
10. **Compatibility is tested.** CI regularly builds sample content inside a real galaxy-hub checkout and checks that it renders.

## Content model and metadata

11. **GTN-aligned tutorial metadata.** Reuse GTN field names and meanings where they fit: `questions`, `objectives`, `key_points`, `time_estimation`, `level`, `requirements`, `follow_up_training`, `edam_ontology`, `zenodo_link` and `answer_histories`. Additions are documented as extensions.
12. **Strict validation.** Schemas are enforced in CI with error messages an agent can act on. The hub's schemas are deliberately permissive for legacy content, and new content doesn't need that.
13. **Shared contributor identities.** Use the GTN `CONTRIBUTORS`, `ORGANISATIONS` and `GRANTS` data, which the hub already syncs daily, and the same contribution roles. Agents are recorded separately and never listed as people.
14. **Provenance on every page.** Record the models, skills and versions used, the source materials, the Galaxy version tested, and who reviewed what. Readers see a short summary, and the full record is machine-readable.
15. **Structured training markup.** Emit Bioschemas `TrainingMaterial` JSON-LD, as the GTN does, so training registries and search engines can index the content.
16. **Topics and learning paths.** Support topics, tags, prerequisites and ordered pathways. A pathway can mix local pages with links to GTN tutorials.
17. **Stable, citable pages.** URLs persist, renames create redirects, and each page has a version history and a suggested citation.

## Reusing GTN content

18. **Link to GTN FAQs, and embed one only when a step needs it.** Guides link to FAQs by default. A copy embedded in a step is pinned to a commit, checked weekly against the original, and shown with its authors, license and a link. The automated pull request that refreshes copies waits for the first embedded FAQ.
19. **Vendored text stays verbatim.** Agents never rewrite, summarize or translate GTN text in place. Corrections go upstream through the GTN's own contribution process and AI policy, and generated prose is never sent there. Teaching the same thing in our own words isn't copying, and a guide that follows a GTN tutorial closely names it and its authors.
20. **Render GTN markup deterministically.** 147 of the 178 Markdown files in `faqs/galaxy` contain Liquid tags, mostly icons, links and conditionals. A tested converter handles a defined subset and fails loudly on anything else.

## Skills, review and evaluation

21. **Skill-based construction with a shared writing style.** Drafting, screenshots, testing, review, updating and conversion are versioned skills that work across agent harnesses and are readable by people. General prose rules are synced from Galaxy Foundry at a pinned commit with a drift check. Tutorial-specific guidance is maintained here. Vendored GTN text is exempt from the prose rules.
22. **One implementation for everyone.** Skills, CI and human contributors run the same scripts and checks. Skills add judgment and don't duplicate the logic.
23. **Tutorials are executed, in three kinds of run.** An exploratory run on a real Galaxy server comes before the page (goal 31). A literal run, in which a fresh agent follows only the page, is needed to publish (goal 32). A scripted replay repeats the steps for screenshots and upkeep, and never counts as a literal run. Every run saves its evidence, and associated workflows have tests.
24. **Published quality standards.** A written rubric covers scientific accuracy, reproducibility, teaching quality, clarity, accessibility and citations. Mechanical rules are linted, and the rest are scored with reasons.
25. **Layered review with visible status.** Separate agent reviewers cover the science, the Galaxy steps and the teaching. Pages show what has happened, such as "agent reviewed", "executed on 26.1" or "expert reviewed", and never imply more.
26. **Agentic evaluation and metrics, starting small.** Record whether each run finished, where the agent departed from the page and which results were wrong, and record how many planted mistakes each reviewer catches. Rubric scores from agents are advice until they are checked against human ratings. Not built yet: measuring learners, comparing skills and models, and a published benchmark set.
27. **Continuous maintenance.** Re-run tutorials on a schedule and for each Galaxy release. Failures open an issue or a proposed fix, and pages that stay broken are marked stale and then retired.

## Publishing and access

28. **Feeds and machine-readable access.** Provide RSS/Atom and JSON feeds for the whole site, topics and tags, separating new pages from major updates. Also offer a JSON catalog, plain Markdown for each page and an `llms.txt`.
29. **Agent-powered conversion, starting with OTTR.** The guide's Markdown is the only source. A supported skill converts tutorials to OTTR-compatible Quarto, renders each chapter in OTTR's own template, and compares every word with the guide. Converted copies are never edited by hand. Questions stay as text with fold-out solutions, and Leanpub and Coursera copies aren't covered. Sphinx and Docsify are future targets: they aren't implemented now, but they inform design choices. Content therefore stays plain Markdown, which is its own fallback, and a component that a guide opts in to defines a plain-text fallback.
30. **Accessible, open and cheap to run.** Meet WCAG 2.1 AA, work on mobile and in print, and deploy as a static site with pull request previews. License content CC BY 4.0 and code MIT, matching the hub.

## Evidence and correctness

31. **Run before writing.** An exploratory run on a real Galaxy server comes before a guide's outline is approved. Expected results in the outline link to that run or to another named source.
32. **The printed page is enough.** Before publication, an agent follows the rendered page in a browser with a fresh account. It can't see the outline, Galaxy's source, the API or gxui. It records each place it had to guess or depart from the text, and any unresolved departure blocks publication, even if the final result is right.
33. **Checks are shown to catch wrong answers.** Checkers and agent reviewers are tested on planted mistakes, such as swapped read pairs, swapped conditions, a reversed fold change or a missing step. A reviewer's status counts only if its catch rate is known. Values that support a biological conclusion have a source other than the run being checked.
34. **Scientific claims have evidence.** Each conclusion points to an output, a source or a stated assumption. Every guide says what the reader can and can't conclude. Someone who has read the cited paper and knows the field checks the claims, and the page says so if nobody has.
35. **Readers know where it works.** Each guide lists the Galaxy version, tools and features it needs. A scheduled check compares that list with the public servers, and the page names the servers where it should work. At least one is open to ordinary accounts.
36. **Everything a guide depends on is pinned and owned.** Datasets, workflows, spreadsheets, tool versions, open pull requests and known bugs are listed in one file per guide, each with a version and an owner. A change to any of them prompts a recheck, and advice that works around a bug is removed once the fix ships.

## Transfer and step records

38. **Readers can use it on their own data.** Each tutorial has a short section on using your own data: what to change, what the method assumes and when to stop. It ends with an optional task that gives a goal and a way to check the answer, but no steps. Short how-tos don't need the task.
39. **Each step has one record.** Every hands-on step has a stable ID and a small structured record beside the Markdown with its on-screen labels, expected result and screenshot name. The page stays ordinary Markdown, CI fails if it disagrees with the record, and scripts read the record directly. Start with those four fields and try them on the workbook guide first.

## Open questions

- **Goal 4 scope.** "A reader can do it in Galaxy and a script can check it" is the test for tutorials and how-tos. Whether other user documentation, such as feature reference, belongs here isn't decided.

The other questions that are open now are in `STATUS.md` in the design vault.

## Earlier open questions, now answered

- **Shared writing rules.** Two sections of Foundry's documentation skill are copied at a pinned commit, with a local exception for "harness". A Foundry file that holds only the shared rules would replace the copy.
- **Code sharing with the hub.** This is a separate repository that copies a few hub files at a pinned commit. CI builds every guide inside a real galaxy-hub checkout.
- **What "published" requires.** A named maintainer's approval, an exploratory run, a literal run, and approved science and Galaxy reviews of the current page. Expert review is an extra status.
- **GTN FAQ license.** FAQ text is CC BY 4.0, checked on 2026-12-26. `docs/GTN_FAQS.md` has the evidence.

## Sources checked

- `galaxyproject/galaxy-hub` at `9c7e9fd`: `astro/DESIGN.md`, `astro/README.md`, `astro/package.json`, `astro/src/content.config.ts`, and the GTN sync workflows.
- `galaxyproject/training-material` at `862a5e7`: `AI-policy.md`, `AGENTS.md`, the metadata schemas, and the feed, API, snippet and JSON-LD plugins.
- `galaxyproject/iwc-lab` at `ec482f8`: `README.md`.
- `galaxyproject/foundry` at `161947ef`: the two skills in `.agents/skills/` and `vendored_upstreams.yml`.
