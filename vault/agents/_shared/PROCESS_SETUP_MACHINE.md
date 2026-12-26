Set up MACHINE for agent work. MACHINE is an ssh target such as `chickenstraws` or `jmchilton.net` (entries in John's `~/.ssh/config`). If none is given, use this machine. Run each step over `ssh MACHINE`.

Prefer user-level installs under `~/.local/bin`. Ask John before using `sudo` or the system package manager.

## git and make

They only need to be installed. If either is missing, ask John to approve installing it with the system package manager, e.g. `sudo apt-get install -y git make`.

## uv

- Missing: `curl -LsSf https://astral.sh/uv/install.sh | sh`
- Present: `uv self update`

## gh

- Missing or older than the latest release: install the latest `gh` binary from https://github.com/cli/cli/releases into `~/.local/bin`. Match the architecture to `uname -m`.
- Run `gh auth status`. If it isn't logged in, ask John to run `ssh -t MACHINE 'gh auth login && gh auth setup-git'` in a terminal, because login is interactive.
- If `~/.ssh/known_hosts` has no `github.com` entry, add GitHub's host keys from `gh api meta --jq '.ssh_keys[]'`. Then check that `ssh -T git@github.com` authenticates.

## git config

1. Copy John's `~/.gitconfig` and `~/.config/git/ignore` from this machine with `scp`. If the remote files exist and differ, show the diff and ask first.
2. On MACHINE, remove every `credential` section with `git config --global --remove-section`. They point at macOS paths.
3. Run `gh auth setup-git`.
4. If `interactive-rebase-tool` isn't installed there, drop `sequence.editor` and the `interactive-rebase-tool` section.

## herdr

- Missing: `curl -fsSL https://herdr.dev/install.sh | sh`
- Present: `herdr update`. It stops a running herdr server, so if one is running, ask John first.
- If `herdr machine list` on this machine doesn't list MACHINE, ask John to run `! herdr machine add MACHINE`, so agents launched there show in his local herdr.

## Node

Use [nvm](https://github.com/nvm-sh/nvm) with the current LTS release.

1. If nvm is missing, run the install script from nvm's latest release.
2. Run `nvm install --lts && nvm alias default 'lts/*'`.

3. Plain `ssh MACHINE <command>` shells stop reading `~/.bashrc` early, at its interactive check. Move `export PATH="$HOME/.local/bin:$PATH"` and nvm's `NVM_DIR`/`nvm.sh` lines above that check, so tools resolve there too.

## ghwt

Install from `jmchilton/ghwt` main, not npm, because the npm release lags main. `ghwt --version` doesn't change between commits, so report the commit instead.

1. Clone `https://github.com/jmchilton/ghwt.git` to `~/projects/repositories/ghwt`. If the clone already exists, run `git pull --ff-only` on main.
2. In the clone, run `npm install && npm run setup`.
3. Check that `ghwt --help` runs.
4. If `~/.ghwtrc.json` is missing, run `ghwt init --vaults-path ~/projects/obsidian-vaults --vault-name ghwt`.

## galaxy-brain

1. Clone `git@github.com:jmchilton/galaxy-brain.git` to `~/projects/repositories/galaxy-brain`. If the clone already exists, pull main; if it has local changes, ask John first.
2. Check that MACHINE's entry in [ENVIRONMENTS.yml](ENVIRONMENTS.yml) points at its `vault/`.
3. So agents there can start auto actions ([`scripts/auto_action.sh`](scripts/auto_action.sh)), install the herdr-plugin's build dependencies. In the clone, run `git submodule update --init differential-review-lib`, then `npm ci` in `differential-review-lib/` and in `herdr-plugin/`. The script rebuilds the bundle itself. Check with `vault/agents/_shared/scripts/auto_action.sh nope x`, which should answer `unknown auto action: nope`.

## Claude Code

- Missing: `curl -fsSL https://claude.ai/install.sh | bash`
- Present: `claude update`
- If `claude auth status` shows it isn't logged in, ask John to run `! ssh -t MACHINE claude` and `/login`.
- So the Herdr app can resume and fork sessions, and agents come back after a restart (needs hc 0.1.23: `hc update`), `~/.claude/settings.json` needs a `SessionStart` hook with no matcher running `sh '<clone>/vault/agents/_shared/scripts/hc_session_label.sh' claude` (timeout 5), and the same command as a `UserPromptSubmit` hook so a new prompt drops a [quiet finish](QUIET_FINISH.md) and renews the resume command. Add them if they're missing.
- On chickenstraws, which is always on, set `"remoteControlAtStartup": true` in `~/.claude/settings.json`. Every Claude session there then shows in the Claude app and Claude Duet. Remote Control needs the `/login` account, so a session on a setup-token stays off it.

## Codex

- Install or update with `npm install -g @openai/codex@latest`.
- If `codex login status` shows it isn't logged in, ask John to run `! ssh -t MACHINE codex login --device-auth`.
- The first codex launch in the galaxy-brain clone stops on a trust prompt. Accept it over ssh with `herdr pane send-keys <pane> Enter`.
- `~/.codex/hooks.json` needs a `SessionStart` group and a `UserPromptSubmit` group, each running `sh '<clone>/vault/agents/_shared/scripts/hc_session_label.sh' codex` (timeout 5). Append each as the last group of its event, because the hook trust entries in `config.toml` are keyed by position. The next codex launch then asks you to review hooks. Choose "Trust all and continue" only if it lists exactly the hooks you added.

## Antigravity

Optional, only when John asks.

- Missing: `brew install --cask antigravity-cli` on a Mac, else `curl -fsSL https://antigravity.google/cli/install.sh | bash`, which appends a PATH line to `~/.bashrc` and `~/.profile`; drop it if `~/.local/bin` is already on PATH.
- Present: `brew upgrade --cask antigravity-cli`, or `agy update`.
- If `agy login --status` shows it isn't signed in, John runs `ssh -t MACHINE agy login --no-browser` in a terminal of their own, since `!` can't take the code. Without a system keyring, `agy` keeps separate logins for SSH and Herdr terminals, so they also sign in from a Herdr shell on MACHINE. Check that one with `hc run --rm --on MACHINE -- agy login --status`.
- John runs `agy` once there to get through its first-run setup, which blocks launches.
- On Ubuntu, AppArmor can block its sandbox. `--mode auto` then falls back to asking before commands.

## Desks

Only on chickenstraws, and only when John asks. The [telegram desk](../telegram/AGENTS.md) and the [Duet desk](../duet/AGENTS.md) share [DESK.md](DESK.md). Run each on one machine only: two telegram desks would fight over the bot.

- Keep a desk running across reboots and crashes: `systemctl --user link <clone>/vault/agents/_shared/systemd/gb-desk@.service <clone>/vault/agents/_shared/systemd/gb-desk@.timer`, then `systemctl --user enable --now gb-desk@<agent_dir>.timer` (`telegram`, `duet`). Needs `loginctl enable-linger`.
- Telegram: `~/.config/galaxy-brain/telegram.env` (mode 600) holds `TELEGRAM_BOT_TOKEN` and `TELEGRAM_ALLOWED_USERS`. Ask John for them.
- Telegram, optional, so the desk outlives the machine's `/login`: John runs `claude setup-token` there and puts `CLAUDE_CODE_OAUTH_TOKEN=<token>` in `~/.config/galaxy-brain/agent_env/telegram.env` (mode 600). `launch_agent.sh` (`herdr: app`) loads `agent_env/<agent_dir>.env` for that agent dir only. That desk then has no Remote Control; the Duet desk has it.
- Duet: needs `remoteControlAtStartup` (Claude Code, above) and no `agent_env/duet.env` token.

## Report

End with a table showing each tool's version before and after, plus the ghwt commit. List anything you skipped or that is waiting on John.
