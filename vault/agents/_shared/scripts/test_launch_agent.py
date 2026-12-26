"""launch_agent.sh's `hc run` call, against stub hc and herdr-app binaries."""

import json
import os
import re
import subprocess
from pathlib import Path

SCRIPT = Path(__file__).with_name("launch_agent.sh")
VAULT = SCRIPT.parents[3]


def run_launch(tmp_path, prompt, *flags, kind="claude", name="probe", rc_hosts="", agent_dir="factory", agent_args=()):
    """The finished run and the stub's `hc run` arguments (None if it didn't run); `hc exec` runs here, git skipped."""
    log = tmp_path / "run.log"
    bin_dir = tmp_path / ".local" / "bin"
    bin_dir.mkdir(parents=True)
    hc = bin_dir / "hc"
    hc.write_text(
        "#!/bin/sh\n"
        'if [ "$1" = exec ]; then shift 3; [ "$1" = git ] && exit 0; exec "$@"; fi\n'
        '[ "$1" = run ] || { echo "{}"; exit 0; }\n'
        f'printf \'%s\\n\' "$@" > {log}\n'
        "echo '{\"address\":\"t9\"}'\n"
    )
    (bin_dir / "herdr-app").write_text("#!/bin/sh\nexit 0\n")
    hc.chmod(0o755)
    (bin_dir / "herdr-app").chmod(0o755)
    env = {k: v for k, v in os.environ.items() if k != "GB_REMOTE_CONTROL_HOSTS"}
    env.update(HOME=str(tmp_path), GB_HERDR="app", **({} if rc_hosts is None else {"GB_REMOTE_CONTROL_HOSTS": rc_hosts}))
    result = subprocess.run([SCRIPT, *flags, agent_dir, kind, name, prompt, *agent_args], env=env, capture_output=True, text=True)
    return result, (log.read_text().splitlines() if log.exists() else None)


def launch(tmp_path, prompt):
    """The arguments of the stub's `hc run` for a launch with this prompt."""
    result, args = run_launch(tmp_path, prompt)
    assert result.returncode == 0, result.stderr
    return args


def record_labels(args):
    return [arg for arg, before in zip(args[1:], args) if before == "--label" and arg.startswith("gb.record.")]


def test_labels_records_the_prompt_names(tmp_path):
    prompt = (
        "Shelve /v/repositories/galaxy/branches/active/fix_26.1. Blocked on: x\n"
        "See `/v/repositories/galaxy/reviews/active/24635/round_1/notes.md` and the queue repositories/foundry/issues/MY_ISSUES.md"
    )
    labels = record_labels(launch(tmp_path, prompt))
    refs = sorted(label.split("=")[0] for label in labels)
    assert refs == ["gb.record.galaxy/branches/fix_26.1", "gb.record.galaxy/reviews/24635"]
    assert all(re.fullmatch(r"\d{9,}", label.split("=")[1]) for label in labels)


def test_no_record_labels_without_a_record(tmp_path):
    args = launch(tmp_path, "Run ./TICK.md on galaxyproject/foundry#12")
    assert record_labels(args) == []
    assert args[-1] == "Run ./TICK.md on galaxyproject/foundry#12"


def test_require_starts_nothing_without_the_path(tmp_path):
    result, args = run_launch(tmp_path, "x", "--require", "repositories/nope/missing")
    assert result.returncode == 2
    assert "repositories/nope/missing isn't in" in result.stderr
    assert args is None


def test_require_launches_when_the_path_is_there(tmp_path):
    result, args = run_launch(tmp_path, "x", "--require", "agents/_shared")
    assert result.returncode == 0, result.stderr
    assert args[-1] == "x"


def test_require_checks_the_hosts_vault_after_its_pull(tmp_path):
    result, args = run_launch(tmp_path, "x", "--host", "box", "--vault", str(VAULT), "--require", "repositories/nope/missing")
    assert result.returncode == 2
    assert "isn't in" in result.stderr and "on box" in result.stderr
    assert args is None
    result, args = run_launch(tmp_path / "again", "x", "--host", "box", "--vault", str(VAULT), "--require", "agents/_shared")
    assert result.returncode == 0, result.stderr
    assert args[args.index("--on") + 1] == "box"


def agent_command(args):
    """The command after `--`, past the env-cleaning `sh -c` prefix."""
    command = args[args.index("--") + 1 :]
    assert command[:2] == ["sh", "-c"] and command[3] == "sh", command
    return command[2], command[4:]


def test_codex_skips_the_shared_daemon(tmp_path):
    """The daemon's env would point hooks at whichever terminal started it."""
    result, args = run_launch(tmp_path, "x", kind="codex")
    assert result.returncode == 0, result.stderr
    assert agent_command(args)[1] == ["codex", "--no-daemon", "x"]


def test_claude_gets_no_daemon_flag(tmp_path):
    result, args = run_launch(tmp_path, "x")
    assert result.returncode == 0, result.stderr
    assert agent_command(args)[1] == ["claude", "x"]


def agy_trust(cwd):
    return ["--settings", json.dumps({"trustedWorkspaces": [str(cwd)]}, separators=(",", ":"))]


def test_agy_takes_the_prompt_by_flag_and_trusts_its_folder(tmp_path):
    result, args = run_launch(tmp_path / "a", "x", kind="agy", agent_args=("--model", "m", "--effort", "high"))
    assert result.returncode == 0, result.stderr
    trust = agy_trust(VAULT / "agents" / "factory")
    assert agent_command(args)[1] == ["agy", *trust, "--model", "m", "--effort", "high", "-i", "x"]
    result, args = run_launch(tmp_path / "b", "", kind="agy")
    assert result.returncode == 0, result.stderr
    assert agent_command(args)[1] == ["agy", *trust]


def test_agy_trusts_the_hosts_folder(tmp_path):
    result, args = run_launch(tmp_path, "x", "--host", "box", "--vault", str(VAULT), kind="agy", rc_hosts="box")
    assert result.returncode == 0, result.stderr
    assert agent_command(args)[1] == ["agy", *agy_trust(f"{VAULT}/agents/factory"), "-i", "x"]


def test_security_work_never_goes_to_agy(tmp_path):
    for n, flags in enumerate([(), ("--host", "box", "--vault", str(VAULT))]):
        result, args = run_launch(tmp_path / str(n), "x", *flags, kind="agy", agent_dir="gx_security")
        assert result.returncode == 2
        assert "gx_security" in result.stderr
        assert args is None
    result, args = run_launch(tmp_path / "claude", "x", agent_dir="gx_security")
    assert result.returncode == 0, result.stderr


def test_unknown_kinds_are_refused(tmp_path):
    result, args = run_launch(tmp_path, "x", kind="gemini")
    assert result.returncode == 2
    assert args is None


def test_agy_in_the_tui_gets_trust_but_no_prompt_flag(tmp_path):
    """There herdr sends the prompt once the agent is ready."""
    log = tmp_path / "herdr.log"
    bin_dir = tmp_path / ".local" / "bin"
    bin_dir.mkdir(parents=True)
    herdr = bin_dir / "herdr"
    herdr.write_text(
        "#!/bin/sh\n"
        'case "$1 $2" in\n'
        "  'workspace create') echo '{\"result\":{\"root_pane\":{\"pane_id\":\"p1\"}}}' ;;\n"
        f"  'agent start'|'agent prompt') printf '%s\\n' \"$@\" >> {log} ;;\n"
        "esac\n"
    )
    herdr.chmod(0o755)
    env = {**os.environ, "HOME": str(tmp_path), "GB_HERDR": "tui", "GB_REMOTE_CONTROL_HOSTS": ""}
    result = subprocess.run([SCRIPT, "factory", "agy", "probe", "x", "--model", "m"], env=env, capture_output=True, text=True)
    assert result.returncode == 0, result.stderr
    lines = log.read_text().splitlines()
    end = lines.index("prompt") - 1
    assert lines[lines.index("--kind") + 1] == "agy"
    assert lines[lines.index("--") + 1 : end] == [*agy_trust(VAULT / "agents" / "factory"), "--model", "m"]
    assert lines[end:] == ["agent", "prompt", "p1", "x"]


def test_claude_on_a_remote_control_host_joins_under_its_name(tmp_path):
    result, args = run_launch(tmp_path, "x", "--host", "box", "--vault", str(VAULT), rc_hosts="other box")
    assert result.returncode == 0, result.stderr
    assert agent_command(args)[1] == ["claude", "--remote-control", "factory-probe", "x"]


def test_remote_control_host_matches_this_machine_without_host(tmp_path):
    here = subprocess.run(["hostname", "-s"], capture_output=True, text=True, check=True).stdout.strip()
    result, args = run_launch(tmp_path, "x", rc_hosts=here)
    assert result.returncode == 0, result.stderr
    assert agent_command(args)[1] == ["claude", "--remote-control", "factory-probe", "x"]


def test_no_remote_control_on_other_hosts_or_for_codex(tmp_path):
    result, args = run_launch(tmp_path / "a", "x", "--host", "box", "--vault", str(VAULT), rc_hosts="other")
    assert result.returncode == 0, result.stderr
    assert agent_command(args)[1] == ["claude", "x"]
    result, args = run_launch(tmp_path / "b", "x", "--host", "box", "--vault", str(VAULT), kind="codex", rc_hosts="box")
    assert result.returncode == 0, result.stderr
    assert agent_command(args)[1] == ["codex", "--no-daemon", "x"]


def test_remote_control_hosts_come_from_dispatch_config(tmp_path):
    result, args = run_launch(tmp_path, "x", "--host", "chickenstraws", "--vault", str(VAULT), rc_hosts=None)
    assert result.returncode == 0, result.stderr
    assert agent_command(args)[1] == ["claude", "--remote-control", "factory-probe", "x"]


def test_agents_start_without_claude_session_env(tmp_path):
    """An hc core started from a Claude shell would turn off launched Claude's transcripts."""
    result, args = run_launch(tmp_path, "x")
    assert result.returncode == 0, result.stderr
    script, _ = agent_command(args)
    env = {**os.environ, "CLAUDE_CODE_CHILD_SESSION": "1", "CLAUDECODE": "1", "CLAUDE_EFFORT": "max", "KEEP_ME": "yes"}
    out = subprocess.run(["sh", "-c", script, "sh", "env"], env=env, capture_output=True, text=True, check=True).stdout
    assert "KEEP_ME=yes" in out
    assert [line for line in out.splitlines() if line.startswith("CLAUDE")] == []


def test_agents_load_their_agent_env_file(tmp_path):
    """~/.config/galaxy-brain/agent_env/<agent_dir>.env is set after the CLAUDE_* cleanup, for that agent dir only."""
    result, args = run_launch(tmp_path, "x")
    assert result.returncode == 0, result.stderr
    script, _ = agent_command(args)
    env_dir = tmp_path / ".config" / "galaxy-brain" / "agent_env"
    env_dir.mkdir(parents=True)
    (env_dir / "telegram.env").write_text("CLAUDE_CODE_OAUTH_TOKEN=tok\n")
    env = {**os.environ, "HOME": str(tmp_path)}

    def agent_env(agent_dir):
        cwd = tmp_path / "agents" / agent_dir
        cwd.mkdir(parents=True)
        return subprocess.run(["sh", "-c", script, "sh", "env"], cwd=cwd, env=env, capture_output=True, text=True, check=True).stdout

    assert "CLAUDE_CODE_OAUTH_TOKEN=tok" in agent_env("telegram").splitlines()
    assert "CLAUDE_CODE_OAUTH_TOKEN" not in agent_env("gx_branches")


def launched_name(tmp_path, name):
    result, args = run_launch(tmp_path, "x", name=name)
    assert result.returncode == 0, result.stderr
    return args[args.index("--name") + 1]


def test_names_start_with_the_agent_dir(tmp_path):
    assert launched_name(tmp_path / "a", "25131") == "factory-25131"
    assert launched_name(tmp_path / "b", "morning") == "factory-morning"


def test_names_already_prefixed_or_empty_keep_one_prefix(tmp_path):
    assert launched_name(tmp_path / "a", "factory-morning") == "factory-morning"
    assert launched_name(tmp_path / "b", "factory") == "factory"
    assert launched_name(tmp_path / "c", "") == "factory"
