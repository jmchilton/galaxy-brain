# Galaxy Brain tooling

Paths are relative to the galaxy-brain repository root. Note contracts live in [`VAULT_NOTES.md`](../_shared/VAULT_NOTES.md).

## Repository map

- `meta_tags.yml` is the tag registry. Every tag on a validated note must appear here.
- `meta_schema.yml` defines the frontmatter contract in JSON Schema Draft 07, written as YAML.
- `validate_frontmatter.py` validates notes. It declares PEP 723 dependencies for `uv`.
- `meta_record_schema.yml` defines repository record frontmatter. `validate_records.py` validates it, including `blockers:`/`blocking:`, `related_records:` and `parent_branch:`/`child_branches:` references and their pairing.
- `test_validate_frontmatter.py`, `test_validate_records.py`, `test_check_references.py` and `test_pull_screenshots.py` contain the root Python tests.
- `dashboard_sections.json` drives `generate_dashboard.py` and `site/src/pages/index.astro`.
- `generate_index.py` generates `vault/Index.md`, a catalog of validated note types and their summaries. It excludes agent workflows, repository records, and workspace sub-files.
- `vault/log.md` is the append-only operations journal, written by the ingest workflow. It is excluded from validation and content collections, but published at `/log/`.
- `tasks_sync.yml` configures `.claude/commands/sync-tasks.md`, which maintains `vault/JOHNS_TASKS.md`.
- `.claude/commands/` contains repository slash-command workflows for task/review sync. Ingestion and project creation live in `vault/agents/gx_research/`.
- `skill/` contains the `galaxy-brain` lookup skill.
- `LIBRARY_*.md` are research/planning documents about this library, not vault notes. They need no frontmatter.
- `site/` contains the Astro static site.
- `obsidian-plugin/`, `herdr-plugin/`, and `chrome-extension/` provide repository views and agent launchers. `herdr-app-mod/` holds the Herdr app mods: a pane header with suggested prompts and an agents sidebar.
- `differential-review-lib/` is a Git submodule of the differential review package ([jmchilton/differential-review](https://github.com/jmchilton/differential-review)): a pure core (`src/core/`, no Node imports) shared by the plugins, and a generic snapshot CLI. `differential-review/` is galaxy-brain's CLI on top of it, which agents run after each phase with `--record <record dir>`. See `LIBRARY_DIFFERENTIAL_REVIEW.md`. Its Obsidian view is `obsidian-plugin/src/diff-review-*.ts`, the only writer of `review-state.json`. Plugin builds also need `npm install` in `differential-review-lib/`, and the CLI in `differential-review/`.
- `review-factory/` reads a review round's `review_<N>_findings.yml`: a closed decoder, cross-field gates, trim work, a byte-range toggle and the composer for posted comments and PR bodies. `src/` is Node-free except `record.ts`, `branch-gates.ts` and `run.ts`, so the plugins can bundle it. CLI: `review-factory validate|status|compose`. See `vault/agents/factory/REVIEW_STRUCTURE_PLAN.md`.
- `galaxy-architecture/` is a Git submodule. `generate_architecture_views.py` renders its topics into `vault/projects/architecture/topics/`.
- `check_references.py` checks paper manuscript citations against each paper's `references.yml`.
- `pull_screenshots.py` pulls gitignored `screenshots/` files from each remote in `ENVIRONMENTS.yml` (staged under `~/.cache/galaxy-brain/screenshots/`), placing record screenshots in the record's current status directory and moving local ones stranded by a status move. Copies only missing or newer files; never deletes.

## Commands

Run commands from the repository root. Python commands require `uv`. Run `npm install` in each relevant JavaScript package before building or testing it. Herdr's picker also requires Node and `fzf`.

```sh
make test                           # root Python tests, not the JS suites
make test ARGS="-k pattern"         # select Python tests
make validate                       # validate vault/ note and record frontmatter, and findings YAML
make validate ARGS="vault/research/" # validate a directory
make dashboard                      # generate vault/Dashboard.md
make check-dashboard                # fail on dashboard drift
make index                          # generate vault/Index.md
make check-index                    # fail on catalog drift
make references                     # report paper citation coverage/errors
make check-references               # fail on paper citation errors
make pull-screenshots               # dry run: plan screenshot pulls from remotes
make pull-screenshots ARGS=--apply  # write them into vault/
make architecture-views             # regenerate architecture topic views
make check-architecture-views       # fail on architecture view drift
make site-dev                       # Astro dev server
make site-build                     # build into site/dist/
make site-preview                   # preview the production build
make site-test                      # site Vitest suite
make plugin-build                   # typecheck/build Obsidian plugin into vault
make plugin-dev                     # watch/rebuild Obsidian plugin
make plugin-test                    # Obsidian plugin Vitest suite
make herdr-plugin-build             # typecheck/bundle terminal and native host code
make herdr-plugin-test              # Herdr plugin Vitest suite
make herdr-app-mod-build            # typecheck/bundle the Herdr app mods
make herdr-app-mod-test             # Herdr app mods Vitest suite
make herdr-app-mod-install          # build, install into ~/.config/herdr-app, create `gb` layout
make chrome-ext-build               # build Herdr host and Chrome popup
make chrome-native-install          # register native messaging host for macOS Chrome
make diff-review-build              # typecheck/bundle differential-review CLI
make diff-review-test               # differential-review Vitest suite
make review-factory-build           # typecheck/bundle review-factory CLI
make review-factory-test            # review-factory Vitest suite
```

`make install` links the lookup skill into `~/.claude/skills/` and this repository to `~/.galaxy-brain`. `make architecture-update` runs `scripts/sync_architecture.py`, which updates the submodule pin, regenerates views, and stages the changes for review. Read the script before using that maintenance workflow.

## Static site

- Self-hosted at `galaxy-brain.jmchilton.net` (nginx on the jmchilton.net Linode). Deploy manually with `make site-deploy` (builds `origin/main` locally, rsyncs; skill `deploy-site`). No CI deploy.
- `site/src/content.config.ts` loads `../vault/`. Collection patterns live in `site/src/lib/collection-patterns.ts`.
- Collections are `vault` for typed notes and `projectFiles`, `paperFiles`, `repositoryFiles`, and `factoryFiles` for plain Markdown documents.
- `site/src/pages/index.astro` imports the shared dashboard sections. `generate_dashboard.py` produces the matching Obsidian Dataview queries.
- Routes cover note details (`[...slug].astro`), project sub-files (`projects/[project]/[...path].astro`), paper workspaces, repository records, tags, raw Markdown, the catalog, and the log. `/catalog/` renders `vault/Index.md` and `/log/` renders `vault/log.md` directly outside the content collections.
- `site/src/lib/vault-urls.ts` maps vault paths to URLs. Repository record URLs omit the status directory so they survive status moves, and keep record names verbatim (minus `.md`) so agents can write them by hand. See `LIBRARY_REPOSITORY_RECORDS.md`.
- Repository pages display per-file help from `vault/repositories/{_defaults,<repo>}/<kind>/FILE_DOCS.md` through `site/src/lib/file-docs.ts`, which is Node-free because the plugins bundle it (`file-docs-load.ts` holds the `fs` loader). Record root pages link their documented files above `index.md`, from `recordFileLinks()`, with first-sentence hover help, and under that their frontmatter references (`recordLinks()` in `obsidian-plugin/src/blockers.ts`; agent blockers are plain text, as `agents/` isn't published). See `LIBRARY_RECORD_FILE_DOCS.md`.
- Factory pages publish `vault/agents/factory/FACTORY.md`, `*_FACTORY.md` and `DIFFERENTIAL_REVIEW.md`, the only published slice of `agents/`. `/factory/` is the hub. The child-page map lives in `site/src/lib/factory-pages.ts`. Links to unpublished agent documents use absolute GitHub URLs.
- Wiki-link rendering lives in `site/src/lib/remark-wiki-links.ts` and `site/src/lib/wiki-links.ts`. Note detail pages include a frontmatter backlinks panel.
- GitHub alert blockquotes render as `.callout` asides through `site/src/lib/remark-github-alerts.ts`.
- Tailwind CSS v4 uses `@tailwindcss/vite` and `@tailwindcss/typography`. Theme tokens live in `site/src/styles/global.css`. Dark mode uses a class toggle and detects OS preference.

## Repository views and launchers

### Shared records and configuration

- Records live at `vault/repositories/<repo>/<kind>/<status>/<id>/`, where kind is `branches`, `issues`, `issues_incubator`, or `reviews`. Their `index.md` files need no frontmatter; when present it follows `meta_record_schema.yml`.
- `site/src/lib/records.ts` supplies record paths, status helpers, and queue grouping shared by the site and Obsidian plugin. Keep it dependency-free and free of Node imports because the plugin also loads on mobile.
- Branch, issue and review records group by sections in their queue file (`vault/repositories/<repo>/<kind>/MY_BRANCHES.md`, `MY_ISSUES.md`, `MY_REVIEWS.md`) when present. Unlisted records fall back to status groups. The tab also embeds the queue file.
- Launchers come from `vault/repositories/<repo>/<kind>/LAUNCHERS.md` and `_defaults/<kind>/LAUNCHERS.md`. The format is documented in `vault/agents/_shared/LAUNCHERS.md` and parsed by `obsidian-plugin/src/launchers.ts`.
- Launch profiles (agent, model, effort, args) come from `vault/agents/_shared/AGENT_PROFILES.yml`, parsed by `obsidian-plugin/src/profiles.ts`.
- Launch environments come from `vault/agents/_shared/ENVIRONMENTS.yml`, parsed by `obsidian-plugin/src/environments.ts`. Remote ones pass `--host`/`--vault` to the local `launch_agent.sh`, with vault paths in the prompt re-rooted; it pulls the host's vault clone first. Command launchers stay local.
- `vault/agents/_shared/scripts/launch_agent.sh` starts agents, dispatching on `herdr:` in `vault/agents/_shared/DISPATCH_CONFIG.yml` (`GB_HERDR` overrides). `app` runs the agent with `hc run` under fresh `herdr.space`/`herdr.tab` label ids, which the Herdr desktop app adopts as a new space and tab, then names them with `herdr-app do space.rename`/`tab.rename` when `herdr-app` is installed. It needs no window, so agents on remote hosts can launch too. Remote launches run on the `hc` machine named like the host. `tui` uses herdr workspaces, starting a headless server if none is running, and runs remote launches through the host's own script over ssh (`herdr machine add` shows them locally). Agents run as `<agent_dir>-<name>` (just `<agent_dir>` with an empty name; a name already so prefixed is kept), and forks as `<agent_dir>-<subject>-fork` (`herdr-plugin/src/fork.ts`). An agent directory is one with an `AGENTS.md` and no leading `_`; launchers list exactly those. `--require <vault path>` starts nothing unless that path is in the vault the agent runs in, checked after a remote host's pull. Claude agents on a `remote_control_hosts:` machine (the `--host`, else `hostname -s`; `GB_REMOTE_CONTROL_HOSTS` overrides) get `--remote-control <name>`, which names them in the Claude app and Duet but, unlike `-n`, leaves the terminal title (Herdr's topic) alone. App launches run the agent through `sh -c` with `CLEAN_ENV` (`obsidian-plugin/src/environments.ts`; the script holds the same string, and `environments.test.ts` pins it). That removes every `CLAUDE*` variable, because an hc core started from a Claude shell passes on `CLAUDE_CODE_CHILD_SESSION`, which turns off Claude's transcripts.
- Auto actions are launchers agents start on their own, listed under `auto_actions:` in `DISPATCH_CONFIG.yml`, each with `enabled`, `launcher` (label, emoji optional), and optional `environment` and `profile` (unset: the first environment, the launcher's profile). `vault/agents/_shared/scripts/auto_action.sh <action> <record>` rebuilds the herdr-plugin bundle when a source is newer, then runs its CLI `auto` (`herdr-plugin/src/auto-actions.ts`). That says when the action is off, refuses unknown names, and starts the launcher on the record with `--require`. An environment on the machine it runs on (no host, or a host named like `hostname`) launches there; any other needs the record committed and pushed first. `GX_QUEUING_ISSUE_CREATION.md` uses `prepare_to_file`.
- `vault/agents/_shared/scripts/hc_session_label.sh <claude|codex>` is a SessionStart hook in each machine's `~/.claude/settings.json` and `~/.codex/hooks.json` (see `PROCESS_SETUP_MACHINE.md`). It labels the hc terminal with `gb.harness`, `gb.session` and `gb.transcript`, for resuming, forking or moving that session. Claude fires it at startup and again after `/clear`, `/compact` or a resume. Codex fires it on the first prompt, so a new Codex terminal has no labels until then. Codex's shared app-server daemon runs hooks with the environment of the terminal that started it, so the hook skips under the daemon. `launch_agent.sh` (app) and `skills/config/herdr-codex.zsh` start Codex with `--no-daemon`, and fork or resume commands need it too. As a UserPromptSubmit hook it drops `gb.clean`, so a quiet finish no longer holds once John prompts the agent again.
- Launchers whose prompt ends "then finish per `../_shared/QUIET_FINISH.md`" (each agent's ⏱️ Tick, factory's 🔄 Resync brain, Galaxy branches' 🚀 Open PR, Galaxy reviews' 💬 Respond to review) have the agent label its terminal `gb.clean=<epoch seconds>` when the run needs no attention. The `gb-agents` sidebar dims such a row and puts a ✕ in place of its status. Clicking ✕ closes the agent, and the sidebar closes it on its own 4 hours after the label, every 5 minutes while the app is open (`expiredClean`, `closeCleanCommand` in `herdr-app-mod/src/sidebar.ts`). A space with a live sub-agent is left alone, and its ✕ asks first. The label counts only while the agent isn't working, blocked or erroring.
- `herdr-plugin/src/fork.ts` (app request `fork`) forks a terminal's session into a new tab of the same space (a new space if it has none), on the same machine and in the same cwd. Claude runs `--resume <id> --fork-session`; Codex runs `fork --no-daemon … <id>`. It keeps the model and effort flags (`profileFlags`, the reverse of `profileArgs`) and `gb.record.*` labels, and adds `gb.fork.from` and `gb.fork.session`. Names follow `launch_agent.sh`'s rules (`<name>-fork`, `-2`…). It refuses a working agent, one with no `gb.session` yet, or one whose `gb.transcript` isn't on disk. Forks share the source's checkout.
- Agent directories' `SUGGESTED_PROMPTS.md` files feed the Herdr app mod's pane header.

### Obsidian plugin

- TypeScript + esbuild builds into `vault/.obsidian/plugins/galaxy-brain/`. Pure logic lives in plain modules with Vitest tests.
- The repository view provides launch buttons and an upstream activity feed fetched with `gh api graphql` (`github-feed.ts`). Tab definitions and GitHub list URLs are shared with the site through `site/src/lib/repository-tabs.ts`. The site links to GitHub lists, while the plugin fetches them. A repository can add issue-search tabs there (`SEARCH_TABS`, e.g. Foundry's Needs triage, Ready for implementation and Ready for research). Launchers match records' queue sections as well as statuses (`withSections()` in `launchers.ts`), and GitHub tab rows' live labels (`label:` entries), which replace sections there. Records (and feed rows matching them) get a 🔒 per `blockers:` entry, opening an agent blocker's condition and follow-up (`blocker-modal.ts`) or the blocking record, a 🚫 per `blocking:` entry, a 🔗 per `related_records:` entry, and ↑/↓ per `parent_branch:`/`child_branches:` entry (`blockers.ts`).
- A record's `index.md` is its landing page: `record-strip.ts` adds a strip above the note with its frontmatter references (`recordLinks()`), its files in `FILE_DOCS.md` order (hover for help; folders and undocumented files open a menu) and, on desktop, buttons for its matching launchers. The note stays an ordinary editable note, so every route to it gets the strip.
- Branch records with PR files (`pr_titles.md`, `pr_description.md`, `pr_tags.md`, `pr_checklist.md`) or a `pr:` also get a PR panel (`branch-strip.ts`, mobile included): Open PR's readiness, the PR files, labels and checklist count, a title picker writing `pr_title` to `index.md`'s frontmatter (`setFrontmatterScalar()` in `record-frontmatter.ts`), and a preview of the title and body Open PR would post. The model, `branch-panel.ts`, is Node-free and shared with Herdr.
- `gb-tasks` fenced blocks render as task cards with launch-and-remove, snooze (hides until `snoozed_until`) and remove buttons; `kind: human` cards get ✔ (remove) instead of launch. Cards are shared with the Agents view (`task-cards.ts`). See `vault/agents/_shared/TASK_LIST_YAML_FORMAT.md` and `obsidian-plugin/src/task-list.ts`.
- `gb-missed-prs` fenced blocks render cards for merged Galaxy PRs John missed (`vault/agents/gx_reviews/the_cracks/FELL_THROUGH_THE_CRACKS_NOTE_FORMAT.md`, `obsidian-plugin/src/missed-prs.ts`). ✔ / ↺ toggle the entry's `reviewed: true`; reviewed cards show dimmed. A `gb-missed-prs-feed` block renders unreviewed cards from every `YYYY-MM-DD.md` file in `the_cracks/` (or the directory in its body), newest first; it shares `cracks-feed.ts` with the Agents view's tab.
- The Agents view (`agents-view.ts`) has an agent-dir dropdown. Each agent page shows buttons for its routines (launchers marked `routine: true` in its `LAUNCHERS.md`) and its `TASKS.md` task cards. The landing page has a tile per agent with those routines as icons and chips opening its tabs, agents with something pending first and the rest on compact rows, then merges all `TASKS.md` cards, by priority then recommended first. Tasks and Blockers tabs, with counts, switch between those cards and the `blockers/` entries (`vault/agents/_shared/BLOCKERS.md`): name, agent dir and `condition.md`. Agents with a `the_cracks/` directory add a Fell Through the Cracks tab of unreviewed `gb-missed-prs` cards, and a missed-PR chip on the landing page. See `agent-routines.ts` and `blockers.ts`.
- My issues / My reviews tabs show `SYNC_REPORT.md` and a sync button. `vault/agents/_shared/RECORD_AGENTS.yml` maps each repo/kind to an agent. `obsidian-plugin/src/record-agents.ts` selects `PROCESS_SYNC_ISSUE_STATE.md` or `PROCESS_SYNC_REVIEW_STATE.md` and the `Sonnet (medium)` profile.
- The plugin's Recent tab lists up to 25 records by creation time or `index.md` modification time, with kind and repository filters, including all repositories. See `recentRecords()` in `obsidian-plugin/src/repository.ts`.

### Herdr plugin

- `herdr-plugin/herdr-plugin.toml` defines an fzf popup for choosing a record, launcher, and profile, then confirming/editing the launch. Ctrl-clicking a GitHub PR/issue URL opens the picker for that record or an untracked stand-in.
- It reuses the Obsidian plugin's pure modules. Filesystem reads live in `herdr-plugin/src/vault.ts`.
- `make herdr-plugin-build` bundles into gitignored `dist/`. Run it after cloning/pulling, then `herdr plugin link herdr-plugin` to register. Linking does not build the plugin.
- `GB_DRY_RUN=1` prints launches instead of running them.

### Herdr app mods

- `herdr-app-mod/` bundles `src/main.ts` into the `gb-pane` mod: a pane header modeled on the app's shipped `pane` mod, with the machine's `icon:` and the folder's name. Every pane gets 📋 (Send, or Draft in an edit dialog) and emoji quick-send buttons from its folder's `SUGGESTED_PROMPTS.md` plus `../_shared/`'s; agent folders with record launchers add 🚀 (`herdr-plugin` CLI `actions <dir>`, re-rooted for remote panes). Prompts go in with `hc send`, so any agent works. A terminal labelled `gb.record.<repo>/<kind>/<id>=<epoch seconds>` gets 📎 (`launch_agent.sh` labels records named in the prompt; agents label theirs per the root `AGENTS.md`): its newest records, each opening in Obsidian or starting a launcher as a new agent, after a dialog for its prompt, profile and environment. The popup opens at once, outlined from the labels, and loads itself.
- `src/agents.ts` is the `gb-agents` sidebar, in place of the shipped spaces and agents lists: every terminal grouped by agent dir (shells and other folders under Other), each row its program icon, its machine's `icon:` from `ENVIRONMENTS.yml`, launch name past its `<agent_dir>-` (the title alone for a bare or numeric one) · title, and status, then a Pages group of open mod tabs, which the `gb` layout has no tab bar to find. The + in the sidebar header (agent dir, machine, ⚡ default or ⚙️ picked profile) and each group's + start blank agents through the `herdr-plugin` CLI's `host` command. The popup's rows and the group headers also have the dir's routines, which start at once with their own profile. The header's 🤖 opens the Auto actions popup: each action's switch, machine and profile, read and written through the `autoActions` and `setAutoAction` app requests, which keep `DISPATCH_CONFIG.yml`'s comments. An agent row with a `gb.session` label that isn't working gets ⑂, which forks it through the `fork` app request.
- `src/board.ts` is the `gb-board` mod, a tab opened from the sidebar's 🧠: the Obsidian Agents view's tiles, Tasks, Blockers and Fell Through the Cracks, in emoji. It reads through the host's `agents` request and reloads on `watchFolder` changes. Launches, routines and 🪄 open `gb-pane`'s draft dialog with a `newAgent` request; remove, snooze and a PR's ✔ edit the note through the host (`note-edits.ts`, `herdr-plugin/src/app-host.ts`), which refuses to overwrite a change made since the read.
- `src/record.ts` is the `gb-record` mod, a record's landing page in a tab (`record-tab.ts`), opened from the board's 📓 and Page in the 📎 popup. It reads through the host's `recordPage` request: its frontmatter references (records open their own tab, agent blockers show their condition and open in Obsidian), the same file links as Obsidian (`.md` only), launchers through `gb-pane`'s draft dialog, and `index.md` or the chosen file rendered in place. Links to the record's files stay in the tab; other vault notes open in Obsidian. Branch records draw the Obsidian PR panel (`branch-panel.ts`) through the host's `branchPanel` and `setBranchTitle` app requests (`herdr-plugin/src/branch-host.ts`).
- `src/repository.ts` is the `gb-repository` mod, a repository's records in a tab, opened from the sidebar's 📚, `gb-go` and a record page's 📚 chip. It reads through the host's `repositoryPage` app request (`herdr-plugin/src/repository-host.ts`): the Obsidian repository view's kind tabs, queue sections and status groups, Recent, and the queue file and sync report, shut until opened. Without a repository it lists every repository's Recent. Rows and record links in those notes open `gb-record`. Not ported: GitHub tabs, 🔄 Sync, and per-row launch and blocker icons.
- `src/go.ts` is the `gb-go` popup, opened with `mod.open` from the sidebar's 🧭 and the `cmd-g` key the install binds if free: every record and repository (`recordIndex` app request), filtered in the mod (`go-model.ts`). Enter opens its tab.
- `src/markdown-blocks.ts` covers the GitHub markdown the app's `TextView` doesn't, and `markdown-view.ts` draws it in any mod: `<details>` as disclosure rows, `> [!NOTE]` alerts as colored bars, `#123`, `owner/repo#123` and `@user` as links (`obsidian-plugin/src/github-refs.ts`, shared with `render.ts`; unchecked, so a number with no such issue still links), `<kbd>` as code. `TextView` won't load local files, so a local image becomes a link that opens it. Not covered: Mermaid (shows as code), `<sub>`/`<sup>` (plain text), emoji shortcodes.
- `src/review.ts` is the `gb-review` mod, a record's differential review in a tab, opened from 🔎 Review on its `gb-record` page. The script runtime stops a call after about 500 ms, so `herdr-plugin/src/review-host.ts` (CLI `review <request JSON>`) loads and changes the review in Node with the same core as Obsidian, and the tab only draws and colors the reply. Every branch and review record offers it; one with no snapshot gets a button that runs `differential-review capture`, as Obsidian's does. See `LIBRARY_DIFFERENTIAL_REVIEW.md`.
- All mods and copies share one script heap, 256 MB in Herdr 0.1.13, and a hot reload keeps the old modules until the app restarts; `Null"null"` most likely means that heap is full, so restart Herdr. Keep parsers and other large libraries in Node: `herdr-plugin/src/app-host.ts` (CLI `app <request JSON>`, not reachable from Chrome) holds YAML, the sidebar loads environments once and shares them, and the build fails if `gb-pane`, one copy per pane, passes 40 KB.
- The app doesn't keep a log of mod failures, so `~/.config/herdr-app/gb-errors.log` does (`herdr-plugin/src/error-log.ts`, one old file kept past 1 MiB): the sidebar adds new `herdr-app status` errors each minute, and `logRenderFailures` adds our mods' render failures. Not covered: the shipped mods' render failures, failures in handlers and tasks, renders stopped at the 50 ms limit, and possibly a render failing on a full heap, since reporting needs memory too.
- Pure logic (`prompts.ts`, `context.ts`, `sidebar.ts`, `board-model.ts`, `record-page.ts`, `repository-page.ts`, `go-model.ts`, `review-rows.ts`, `markdown-blocks.ts`, `render-log.ts`) has Vitest tests; the UI is checked with `herdr-app check` (run by the install) and in the window.
- `make herdr-app-mod-install` copies the mods to `~/.config/herdr-app/mods/` and writes layout `gb`: `main` (or the existing `gb`) with `gb-pane` as pane header, `gb-agents` as the sidebar's header (🧠, 📚, 🧭, 🤖, +, search, collapse) and list, and no tab or status bar. It also binds `cmd-g` to `gb-go` in `keys.json` when the key is free; Herdr stops updating default shortcuts in a `keys.json` once it's edited. Show it with `herdr-app do layout.switch --name gb`. Tabs opened before a switch keep their old header.

### Chrome extension

- The MV3 popup offers launchers for the current GitHub PR, issue, or branch. Tree/commits/compare pages match branch records by name; a PR from the fork also gets its branch record (head branch via `gh pr view`). It also offers new blank agents for each agent directory. It opens as an outline, sends a `quick` lookup that reads only the page's records, then on PRs a full one, whose `gh` call can add the head branch's record.
- Requests use Chrome native messaging through `herdr-plugin/src/native.ts`, with handlers in `native-host.ts`. `galaxy-brain.cjs host <request JSON>` answers one request from the command line, for the Herdr app mods. Launchers, records, and profiles are resolved again on the host.
- After installing dependencies in both `herdr-plugin/` and `chrome-extension/`, run `make chrome-ext-build`, load `chrome-extension/` unpacked, and run `make chrome-native-install` once to register the macOS Chrome host.
- The manifest key pins extension ID `mkckliibikdomehoflcgoefdhlolgdah`. The installer allows that extension origin. Build output in `dist/` is gitignored.

## Verification and working rules

- Root Python tests load the real schema and tag registry. Unit tests call `validate_data()` with dictionaries. File-level tests use `validate_file()` and `tmp_path`.
- Prefer red-to-green for behavior changes. Never remove tests or weaken assertions to make them pass. Fix the implementation.
- `make test` covers the two root Python suites. Site, Obsidian, and Herdr tests are separate targets. Chrome's build includes a TypeScript check.
