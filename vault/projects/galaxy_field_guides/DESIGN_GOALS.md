# Galaxy Field Guides design goals

These goals come before the implementation plan. John reviewed the first draft and approved it apart from goal 4. Goals 21 and 29 were reworded from his notes. The new wording of goal 4 is still a proposal. Goals 31 to 36, 38 and 39 were added on 2026-12-26 after two design reviews and two research reports, and John dropped 37. [`GOAL_CANDIDATES.md`](GOAL_CANDIDATES.md) gives the reasons for each and lists proposed changes to goals 4, 18 to 20, 23, 26 and 29, which aren't settled.

## Purpose and scope

1. **Agent-powered user documentation.** The project publishes Galaxy tutorials and user docs that agents draft, test, review and maintain through documented skills. The site says so openly.
2. **People stay accountable.** Every page names a human maintainer who decides to publish it and answers for it. Agents can recommend publication but can't approve it.
3. **Complement existing material.** Before drafting, the authoring skill searches the Galaxy Training Network (GTN), the hub and the Galaxy docs. If good material exists, it links there and covers only what is missing.
4. **Verifiable, task-based content (proposed).** Every page guides a reader through something they can do in Galaxy and an agent can check. The first types are hands-on tutorials and short how-tos, with agent-assisted analyses planned next. The content model lets new types be added, each with its own template and quality rubric. Feature reference, news and opinion pieces are out of scope.

## Hub compatibility

5. **Moving into galaxy-hub is an explicit goal.** The site is developed and deployed independently, but its content and components should be able to move into the hub without a rewrite. Design choices that make this harder need a written reason.
6. **Same technical stack.** Use the hub's stack: Astro, Tailwind 4, Vue 3 with Reka UI, and MDX. Track its major versions.
7. **Shared design system.** Use `@galaxyproject/brand-tokens` and the hub's semantic color roles, typography and layout patterns. Treat the hub's `astro/DESIGN.md` as the authority, including its rule that every color has a dark value.
8. **Hub-shaped content.** Follow the hub's conventions: `content/<path>/index.md`, plain Markdown by default, and `components: true` to opt in to MDX. Frontmatter extends the hub's article fields (`title`, `tease`, `tags`, `subsites`, `contributions`).
9. **Portable components.** Tutorial components are self-contained, use only shared tokens, and could be registered in the hub's MDX component index as they are. A search of the hub found no hands-on, question/solution or quiz components, so these would be additions to it.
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

18. **Vendored FAQs, starting small.** Tutorials can embed GTN FAQs as snippets. Each copy is pinned to a commit, refreshed by an automated pull request, and shown with its authors, license and a link to the original.
19. **Vendored text stays verbatim.** Agents never rewrite, summarize or translate GTN text in place. Corrections go upstream through the GTN's own contribution process and AI policy, and generated prose is never sent there.
20. **Render GTN markup deterministically.** 147 of the 178 Markdown files in `faqs/galaxy` contain Liquid tags, mostly icons, links and conditionals. A tested converter handles a defined subset and fails loudly on anything else.

## Skills, review and evaluation

21. **Skill-based construction with a shared writing style.** Drafting, screenshots, testing, review, updating and conversion are versioned skills that work across agent harnesses and are readable by people. General prose rules are synced from Galaxy Foundry at a pinned commit with a drift check. Tutorial-specific guidance is maintained here. Vendored GTN text is exempt from the prose rules.
22. **One implementation for everyone.** Skills, CI and human contributors run the same scripts and checks. Skills add judgment and don't duplicate the logic.
23. **Tutorials are executed.** An agent follows each hands-on tutorial against a real Galaxy server before publication and saves the evidence. Associated workflows have tests, and screenshots come from replayable scripts.
24. **Published quality standards.** A written rubric covers scientific accuracy, reproducibility, teaching quality, clarity, accessibility and citations. Mechanical rules are linted, and the rest are scored with reasons.
25. **Layered review with visible status.** Separate agent reviewers cover the science, the Galaxy steps and the teaching. Pages show what has happened, such as "agent reviewed", "executed on 26.1" or "expert reviewed", and never imply more.
26. **Agentic evaluation and metrics.** Measure whether agents and learners can complete a tutorial, where they get stuck, and how skill or model changes affect results. Keep a benchmark set, publish the results, and check agent scores against human ratings.
27. **Continuous maintenance.** Re-run tutorials on a schedule and for each Galaxy release. Failures open an issue or a proposed fix, and pages that stay broken are marked stale and then retired.

## Publishing and access

28. **Feeds and machine-readable access.** Provide RSS/Atom and JSON feeds for the whole site, topics and tags, separating new pages from major updates. Also offer a JSON catalog, plain Markdown for each page and an `llms.txt`.
29. **Agent-powered conversion, starting with OTTR.** Astro content is the only source. A supported skill converts tutorials to OTTR-compatible Quarto, with automated checks for lost content, and converted copies are never edited by hand. Sphinx and Docsify are future targets: they aren't implemented now, but they inform design choices. Content therefore stays mostly plain Markdown, and every custom component defines a plain-text fallback.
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

- **Goal 4 scope.** Is "a reader can do it and an agent can verify it" the right test, or should broader user docs be included?
- **Shared writing rules.** Foundry's prose rules sit inside `.agents/skills/foundry-documentation/SKILL.md` next to Foundry-specific guidance. The proposal is a small Foundry PR that moves the shared rules into their own file. The alternative is to sync the whole skill and add local overrides. Either way, the ban on "harness" needs an exception for agent harnesses. `foundry-content-cycle` will not be synced.
- **Code sharing with the hub.** The proposal is a separate repository that copies a small set of hub components, backed by the compatibility build in goal 10. iwc-lab builds IWC's own site with a different config file, but the hub would need changes to support that.
- **What "published" requires.** The working assumption is a human maintainer's approval plus a successful run, with expert review as an optional extra status.
- **GTN FAQ license.** GTN tutorial pages state CC BY 4.0. The repository's license file is MIT, and no license was found on the FAQ layout. Confirm before vendoring any FAQs.

## Sources checked

- `galaxyproject/galaxy-hub` at `9c7e9fd`: `astro/DESIGN.md`, `astro/README.md`, `astro/package.json`, `astro/src/content.config.ts`, and the GTN sync workflows.
- `galaxyproject/training-material` at `862a5e7`: `AI-policy.md`, `AGENTS.md`, the metadata schemas, and the feed, API, snippet and JSON-LD plugins.
- `galaxyproject/iwc-lab` at `ec482f8`: `README.md`.
- `galaxyproject/foundry` at `161947ef`: the two skills in `.agents/skills/` and `vendored_upstreams.yml`.
