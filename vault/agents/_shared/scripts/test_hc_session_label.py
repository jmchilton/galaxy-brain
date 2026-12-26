"""hc_session_label.sh against a stub hc that logs its arguments and a stub ps with a made-up process tree."""

import base64
import hashlib
import json
import os
import subprocess
import time
from pathlib import Path

SCRIPT = Path(__file__).with_name("hc_session_label.sh")
RESUME = SCRIPT.with_name("resume_agent.sh")
TOKEN = "dummy-token-replace-me"


def run_hook(tmp_path, harness, payload, terminal="t7", processes=None, token=None, extra_env=None):
    """The finished hook and the stub's `hc` arguments (None if hc wasn't called).

    processes: (tty, command) of the hook's ancestors, nearest first; tty "TTY" is the file tmp_path/tty. Pids are 501, 502…
    """
    log = tmp_path / "hc.log"
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir(parents=True)
    hc = bin_dir / "hc"
    hc.write_text(f"#!/bin/sh\nprintf '%s\\n' \"$@\" > {log}\n")
    hc.chmod(0o755)
    (tmp_path / "tty").touch()
    rows = [("??", "sh -c hook"), *(processes if processes is not None else [("TTY", harness)])]
    cases = ""
    for i, (tty, command) in enumerate(rows):
        tty = f"..{tmp_path}/tty" if tty == "TTY" else tty
        row = f"{501 + i if i + 1 < len(rows) else 1} {tty} {command}"
        cases += f"  {500 + i if i else '*'}) echo '{row}' ;;\n"
    # The hook's real parent is the catch-all first row, so it goes last.
    first, *rest = cases.splitlines(keepends=True)
    ps = bin_dir / "ps"
    ps.write_text(f"#!/bin/sh\nfor pid; do :; done\ncase $pid in\n{''.join(rest)}{first}esac\n")
    ps.chmod(0o755)
    env = {**os.environ, "PATH": f"{bin_dir}:{os.environ['PATH']}"}
    for name in ("HC_TERMINAL_ID", "OSC7577_TOKEN", "CLAUDE_PROJECT_DIR", "CLAUDE_ENV_FILE"):
        env.pop(name, None)
    env.update(extra_env or {})
    if token:
        env["OSC7577_TOKEN"] = token
    if terminal:
        env["HC_TERMINAL_ID"] = terminal
    stdin = payload if isinstance(payload, str) else json.dumps(payload)
    result = subprocess.run(["sh", SCRIPT, harness], input=stdin, env=env, capture_output=True, text=True)
    return result, (log.read_text().splitlines() if log.exists() else None)


START = {
    "hook_event_name": "SessionStart",
    "session_id": "d5c3f065-247e-45da-9a2c-e00ad9c9aa9a",
    "transcript_path": "/home/u/.claude/projects/-v/d5c3f065-247e-45da-9a2c-e00ad9c9aa9a.jsonl",
    "source": "startup",
}


def test_labels_terminal_with_session(tmp_path):
    result, args = run_hook(tmp_path, "claude", START)
    assert result.returncode == 0, result.stderr
    assert args == [
        "label",
        "t7",
        "gb.harness=claude",
        "gb.session=d5c3f065-247e-45da-9a2c-e00ad9c9aa9a",
        f"gb.transcript={START['transcript_path']}",
        "gb.flags=",
    ]


def test_codex_without_transcript_clears_it(tmp_path):
    payload = {"hook_event_name": "SessionStart", "session_id": "019a-codex"}
    result, args = run_hook(tmp_path, "codex", payload)
    assert result.returncode == 0, result.stderr
    assert args == ["label", "t7", "gb.harness=codex", "gb.session=019a-codex", "gb.transcript=", "gb.flags="]


PROMPT = {"hook_event_name": "UserPromptSubmit", "session_id": START["session_id"], "prompt": "one more thing"}


def test_prompt_clears_clean_finish(tmp_path):
    for harness in ["claude", "codex"]:
        result, args = run_hook(tmp_path / harness, harness, PROMPT)
        assert result.returncode == 0, result.stderr
        assert args == ["label", "t7", "gb.clean="]


def test_subagent_prompt_does_nothing(tmp_path):
    result, args = run_hook(tmp_path, "claude", {**PROMPT, "agent_id": "a1"})
    assert result.returncode == 0
    assert args is None


def test_outside_hc_does_nothing(tmp_path):
    result, args = run_hook(tmp_path, "claude", START, terminal=None)
    assert result.returncode == 0
    assert args is None


def test_subagent_session_does_nothing(tmp_path):
    result, args = run_hook(tmp_path, "claude", {**START, "agent_id": "a1"})
    assert result.returncode == 0
    assert args is None


def test_other_events_do_nothing(tmp_path):
    result, args = run_hook(tmp_path, "claude", {**START, "hook_event_name": "Stop"})
    assert result.returncode == 0
    assert args is None


def test_bad_input_does_nothing(tmp_path):
    for payload in ["not json", "{}"]:
        result, args = run_hook(tmp_path / payload[:3], "claude", payload)
        assert result.returncode == 0
        assert args is None


def test_unknown_harness_does_nothing(tmp_path):
    result, args = run_hook(tmp_path, "cursor", START)
    assert result.returncode == 0
    assert args is None


def test_codex_under_shared_daemon_does_nothing(tmp_path):
    """The daemon's HC_TERMINAL_ID belongs to whichever terminal started it."""
    result, args = run_hook(tmp_path, "codex", START, processes=[("??", "/n/bin/codex app-server"), ("TTY", "codex")])
    assert result.returncode == 0, result.stderr
    assert args is None


def test_codex_without_daemon_labels(tmp_path):
    processes = [("TTY", "/n/vendor/codex --no-daemon"), ("TTY", "node /n/bin/codex --no-daemon")]
    result, args = run_hook(tmp_path, "codex", START, processes=processes)
    assert result.returncode == 0, result.stderr
    assert args[:4] == ["label", "t7", "gb.harness=codex", f"gb.session={START['session_id']}"]


NESTED = {
    "claude -p in a tool call": ("claude", [("??", "claude -p hi"), ("??", "bash -c x"), ("TTY", "claude")]),
    "codex exec in a tool call": ("codex", [("??", "codex exec hi"), ("??", "bash -c x"), ("TTY", "claude")]),
    "claude on another tty": ("claude", [("ttys099", "claude"), ("??", "script x"), ("TTY", "codex --no-daemon")]),
}


def test_nested_agent_leaves_its_terminals_labels_alone(tmp_path):
    """A nested agent inherits HC_TERMINAL_ID; its session isn't the terminal's."""
    for i, (name, (harness, processes)) in enumerate(NESTED.items()):
        for payload in (START, PROMPT):
            where = tmp_path / f"{i}{payload['hook_event_name']}"
            result, args = run_hook(where, harness, payload, processes=processes, token=TOKEN)
            assert result.returncode == 0, result.stderr
            assert args is None, name
            assert (where / "tty").read_text() == "", name


def report(tmp_path):
    """The OSC 7577 report written to the tty, checked against the spec: its keys, with argv and cwd decoded."""
    raw = (tmp_path / "tty").read_text()
    assert raw.startswith("\x1b]7577;") and raw.endswith("\x1b\\") and raw.count("\x1b") == 2
    assert len(raw) <= 2048
    body, mac = raw[len("\x1b]7577;") : -2].rsplit(":mac=", 1)
    assert mac == hashlib.sha256(f"{body}:{TOKEN}".encode()).hexdigest()
    keys = dict(pair.split("=", 1) for pair in body.split(":"))
    assert abs(int(keys["time"]) - time.time()) < 30
    keys["argv"] = [base64.b64decode(arg, validate=True).decode() for arg in keys["argv"].split(",")]
    keys["cwd"] = base64.b64decode(keys["cwd"], validate=True).decode()
    return keys


def test_reports_resume_command_to_the_terminal(tmp_path):
    processes = [("TTY", "claude --model opus --effort high Fix it --model nope"), ("??", "herdr-core hold")]
    extra = {"CLAUDE_PROJECT_DIR": "/v/agents/factory"}
    for payload in (START, PROMPT):
        where = tmp_path / payload["hook_event_name"]
        payload = {"transcript_path": START["transcript_path"], "cwd": "/v/elsewhere", **payload}
        result, _ = run_hook(where, "claude", payload, processes=processes, token=TOKEN, extra_env=extra)
        assert result.returncode == 0, result.stderr
        keys = report(where)
        assert keys["pid"] == "501"
        assert keys["cwd"] == "/v/agents/factory"
        assert keys["argv"] == [
            "/bin/sh", str(RESUME), "claude", START["session_id"], START["transcript_path"],
            "--model", "opus", "--effort", "high",
        ]  # fmt: skip


def test_reports_codex_with_its_effort(tmp_path):
    command = '/n/codex --no-daemon -m gpt-6.1-sol -c model_reasoning_effort="high" go'
    payload = {**START, "cwd": "/v/agents/factory"}
    result, args = run_hook(tmp_path, "codex", payload, processes=[("TTY", command)], token=TOKEN)
    assert result.returncode == 0, result.stderr
    flags = ["-m", "gpt-6.1-sol", "-c", 'model_reasoning_effort="high"']
    assert report(tmp_path)["argv"][2:] == ["codex", START["session_id"], START["transcript_path"], *flags]
    assert args[-1] == f"gb.flags={' '.join(flags)}"


def test_keeps_flags_through_a_resume(tmp_path):
    """A resumed agent's own report has to bring it back the same way again."""
    command = "claude --resume old-id --fork-session --remote-control gx-1 --model opus"
    _, args = run_hook(tmp_path, "claude", START, processes=[("TTY", command)])
    assert args[-1] == "gb.flags=--remote-control gx-1 --model opus"


def test_no_report_without_token_or_agent(tmp_path):
    payload = {**START, "cwd": "/v"}
    for name, kwargs in {"token": {}, "agent": {"token": TOKEN, "processes": [("TTY", "zsh")]}}.items():
        _, args = run_hook(tmp_path / name, "claude", payload, **kwargs)
        assert args[0] == "label"
        assert (tmp_path / name / "tty").read_text() == ""


def test_token_is_kept_from_tool_commands(tmp_path):
    env_file = tmp_path / "env.sh"
    result, _ = run_hook(tmp_path / "run", "claude", {**START, "cwd": "/v"}, token=TOKEN, extra_env={"CLAUDE_ENV_FILE": str(env_file)})
    assert env_file.read_text() == "unset OSC7577_TOKEN\n"
    assert TOKEN not in result.stdout + result.stderr


def resume(tmp_path, *args):
    """What resume_agent.sh runs: the program, its arguments, and the CLAUDE* variables it sees."""
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    for name in ("claude", "codex"):
        stub = bin_dir / name
        stub.write_text('#!/bin/sh\nprintf "%s\\n" "${0##*/}" "$@"\nenv | grep "^CLAUDE"\nexit 0\n')
        stub.chmod(0o755)
    env = {**os.environ, "PATH": f"{bin_dir}:{os.environ['PATH']}", "CLAUDE_CODE_CHILD_SESSION": "1", "HOME": str(tmp_path)}
    result = subprocess.run(["sh", RESUME, *args], env=env, capture_output=True, text=True)
    assert result.returncode == 0, result.stderr
    return result.stdout.splitlines()


def test_resume_agent_resumes_with_flags_and_a_clean_env(tmp_path):
    transcript = tmp_path / "s.jsonl"
    transcript.touch()
    assert resume(tmp_path, "claude", "s1", str(transcript), "--model", "opus") == ["claude", "--resume", "s1", "--model", "opus"]


def test_resume_agent_resumes_codex_without_the_daemon(tmp_path):
    assert resume(tmp_path, "codex", "s1", "", "-m", "gpt") == ["codex", "resume", "--no-daemon", "-m", "gpt", "s1"]


def test_resume_agent_starts_fresh_without_a_transcript(tmp_path):
    """A session with no prompt yet has none, and can't be resumed."""
    out = resume(tmp_path, "claude", "s1", str(tmp_path / "never.jsonl"), "--model", "opus")
    assert out[1:] == ["claude", "--model", "opus"]
    assert "s1" in out[0]
