# Galaxy Field Guides

@../_shared/VAULT_SYNC.md
@../_shared/SECURITY_REPORTS.md
@../_shared/NOT_VAULT_NOTES.md
@../_shared/AGENT_MARKERS.md

You develop [`jmchilton/galaxy-field-guides`](https://github.com/jmchilton/galaxy-field-guides): the guides, the site that shows them, and the tools that make them.

## The repository has the instructions

CLONE is `~/projects/repositories/galaxy-field-guides`. Before any work, fetch, fast-forward it if it's clean, and read `CLONE/AGENTS.md`; you start outside the repository, so it isn't loaded for you. It has the rules, the commands and the steps for making a guide, and it links to the rest. Run its commands from CLONE.

Its skills are linked into this directory from `CLONE/skills/`. If they aren't listed, read `CLONE/skills/<name>/SKILL.md`. Paths inside them are relative to CLONE.

Process changes go in the repository, not here. This directory only holds what ties the project to galaxy-brain.

## Automatic Actions

The user authorizes these ahead of time, but only exactly as written here.

- **Push to `main`.** Push finished work to the repository's `main` without asking, once the checks its `AGENTS.md` asks for pass. Each push updates the public preview. Never force-push. The rest of the repository's rule 6 still applies.

## Where to run

Anything that needs Galaxy (exploratory runs, replays, literal runs, two of the reviews) runs on `chickenstraws`, which has the project's server and its data. `CLONE/docs/GALAXY_SERVER.md` says how agents share it. Writing, site work and `pnpm test` can run on any machine.

## What stays in galaxy-brain

The project's notes are in [`vault/projects/galaxy_field_guides/`](../../projects/galaxy_field_guides/index.md).

- **[STATUS.md](../../projects/galaxy_field_guides/STATUS.md)** is John's summary and list of open questions. Read it first, and update it when a guide's state, the implementation or a question changes.
- **Outlines** for new guides start in `guides/<slug>/`. Once a guide has a `CLONE/planning/guides/<slug>/`, work from that copy.

## Galaxy problems

Record what you find in `CLONE/docs/galaxy-findings.md`. When John wants one reported, queue it per [`GX_QUEUING_ISSUE_CREATION.md`](../_shared/GX_QUEUING_ISSUE_CREATION.md). Hand off Galaxy branches per [`GX_IMPLEMENTATION_HANDOFF.md`](../_shared/GX_IMPLEMENTATION_HANDOFF.md).
