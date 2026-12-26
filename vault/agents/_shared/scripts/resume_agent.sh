#!/bin/sh
# Resume a Claude or Codex session in this terminal, in its original working directory.
# Usage: resume_agent.sh <claude|codex> <session> <transcript or ""> [agent args...]
# hc runs it to recover a lost terminal (reported by hc_session_label.sh), and the Herdr sidebar's ↻ types it.
# A session whose transcript was never written can't be resumed, so the agent starts fresh.
set -eu

[ $# -ge 3 ] || { echo "usage: $0 <claude|codex> <session> <transcript> [agent args...]" >&2; exit 2; }
harness=$1 session=$2 transcript=$3
shift 3
PATH="$PATH:$HOME/.local/bin:/opt/homebrew/bin:/usr/local/bin"
export PATH

if [ -n "$transcript" ] && [ ! -f "$transcript" ]; then
  echo "No transcript for $harness session $session, starting fresh"
  resume=
else
  resume=1
fi
case $harness in
  claude) if [ "$resume" ]; then set -- --resume "$session" "$@"; fi ;;
  codex) if [ "$resume" ]; then set -- resume --no-daemon "$@" "$session"; else set -- --no-daemon "$@"; fi ;;
  *) echo "harness must be claude or codex: $harness" >&2; exit 2 ;;
esac

# The same environment as launch_agent.sh's.
clean='for v in $(env | sed -n "s/^\(CLAUDE[A-Za-z0-9_]*\)=.*/\1/p"); do unset "$v"; done; f=$HOME/.config/galaxy-brain/agent_env/${PWD##*/}.env; if [ -r "$f" ]; then set -a; . "$f"; set +a; fi; exec "$@"'
exec sh -c "$clean" sh "$harness" "$@"
