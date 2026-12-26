#!/bin/sh
# SessionStart and UserPromptSubmit hook for Claude and Codex: label the hc terminal with the session at session start,
# drop gb.clean (QUIET_FINISH.md) on each prompt, and on both tell the terminal how to resume the session if it's lost.
# Usage (hook command, payload on stdin): hc_session_label.sh <claude|codex>
# Labels: gb.harness, gb.session, gb.transcript, gb.flags (model, effort), gb.clean. Does nothing outside an hc terminal,
# for subagents and nested agents, under Codex's shared daemon (run codex --no-daemon), or on bad input.

PATH="$PATH:$HOME/.local/bin:/opt/homebrew/bin:/usr/local/bin"

harness=${1:-}
case $harness in claude|codex) ;; *) exit 0 ;; esac
[ -n "${HC_TERMINAL_ID:-}" ] || exit 0
command -v hc >/dev/null 2>&1 && command -v jq >/dev/null 2>&1 || exit 0

payload=$(cat)
event=$(printf '%s' "$payload" | jq -r 'select((.agent_id // "") == "" and (.session_id // "") != "") | .hook_event_name' 2>/dev/null) || exit 0
case $event in SessionStart|UserPromptSubmit) ;; *) exit 0 ;; esac

# The agent running this hook: its pid, tty and command line, all empty if there's none.
owner='' owner_tty='' owner_command=''
# Fails when HC_TERMINAL_ID isn't this agent's own terminal: a nested agent (a tool call's `claude -p`) inherits it, and
# Codex's shared daemon has that of whichever terminal started it.
find_owner() {
  pid=$PPID
  while [ "${pid:-0}" -gt 1 ]; do
    row=$(ps -o ppid=,tty=,command= -p "$pid" 2>/dev/null | head -n 1)
    read -r ppid tty command <<EOF
$row
EOF
    program=${command%% *}
    case $harness/$command in codex/*"codex app-server"*) return 1 ;; esac
    case ${program##*/} in
      claude|codex)
        if [ -n "$owner" ]; then
          [ "$tty" = "$owner_tty" ] || return 1
        elif [ "${program##*/}" = "$harness" ]; then
          owner=$pid owner_tty=$tty owner_command=$command
        fi ;;
    esac
    pid=$ppid
  done
  case $owner/$owner_tty in /) ;; */\?*|*/-) return 1 ;; esac
}
find_owner || exit 0

# The flags a resume keeps, from the start of the agent's command line: ps doesn't show where a prompt's words begin.
flags_of() {
  set -f
  # shellcheck disable=SC2086
  set -- $1
  set +f
  [ $# -eq 0 ] || shift
  kept=
  while [ $# -gt 0 ]; do
    case "$harness $1 ${2:-}" in
      "claude --fork-session "*|"codex resume "*|"codex fork "*|"codex --no-daemon "*) shift; continue ;;
    esac
    [ $# -ge 2 ] || break
    case "$harness $1 $2" in
      "claude --resume "*) ;;
      "claude --model "*|"claude --effort "*|"claude --remote-control "*|"codex -m "*|"codex --model "*|"codex -c model_reasoning_effort="*)
        kept="$kept${kept:+ }$1 $2" ;;
      *) break ;;
    esac
    shift 2
  done
  printf '%s' "$kept"
}
flags=$(flags_of "$owner_command")

fields=$(printf '%s' "$payload" | jq -r '[.session_id, (.transcript_path // ""), (.cwd // "")] | join("\n")' 2>/dev/null) || exit 0
{ read -r session; read -r transcript; read -r cwd; } <<EOF
$fields
EOF

sha256() { if command -v sha256sum >/dev/null 2>&1; then sha256sum; else shasum -a 256; fi | cut -c1-64; }

# OSC 7577 (https://www.superlogical.com/rex/docs/build/program-resume), which Claude and Codex don't send themselves.
# hc drops the report once the agent exits, so there's nothing to clear. The token must not be printed.
report_resume() {
  [ -n "${OSC7577_TOKEN:-}" ] && [ -n "$owner" ] || return 0
  cwd=${CLAUDE_PROJECT_DIR:-$cwd}
  scripts=$(cd "$(dirname "$0")" && pwd) || return 0
  set -f
  # shellcheck disable=SC2086
  argv=$(printf '%s\n' /bin/sh "$scripts/resume_agent.sh" "$harness" "$session" "$transcript" $flags | jq -Rnr '[inputs | @base64] | join(",")') || return 0
  set +f
  body="pid=$owner:time=$(date +%s):argv=$argv"
  case $cwd in /*) body="$body:cwd=$(printf '%s' "$cwd" | jq -Rrs '@base64')" ;; esac
  # The spec's limit is 2048 bytes; the framing and mac take 80.
  [ ${#body} -le 1960 ] || return 0
  mac=$(printf '%s:%s' "$body" "$OSC7577_TOKEN" | sha256)
  { printf '\033]7577;%s:mac=%s\033\\' "$body" "$mac" > "/dev/$owner_tty"; } 2>/dev/null || true
}
report_resume

# A new prompt means John is looking again, so a clean finish no longer holds.
if [ "$event" = UserPromptSubmit ]; then
  hc label "$HC_TERMINAL_ID" "gb.clean=" >/dev/null 2>&1 || true
  exit 0
fi
[ -z "${OSC7577_TOKEN:-}" ] || [ -z "${CLAUDE_ENV_FILE:-}" ] || echo 'unset OSC7577_TOKEN' >> "$CLAUDE_ENV_FILE"
hc label "$HC_TERMINAL_ID" "gb.harness=$harness" "gb.session=$session" "gb.transcript=$transcript" "gb.flags=$flags" >/dev/null 2>&1 || true
exit 0
