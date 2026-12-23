#!/bin/sh
# Start the desk in vault/agents/<agent_dir> on this machine unless Claude is already running live there.
# Usage: start_desk.sh <agent_dir>. ../systemd/gb-desk@.timer runs it at boot and every 5 minutes.
set -eu

PATH="$HOME/.local/bin:/usr/local/bin:/usr/bin:/bin:$PATH"

[ $# -eq 1 ] || { echo "usage: $0 <agent_dir>" >&2; exit 2; }
agent_dir=$1
here=$(cd "$(dirname "$0")/../../$agent_dir" && pwd -P)
terminals=$(hc ls)
for t in $(printf '%s' "$terminals" | jq -r --arg cwd "$here" '.terminals[] | select(.state == "live" and .cwd == $cwd) | .address'); do
  hc get "$t" | jq -e '.foreground.name == "claude"' >/dev/null 2>&1 && exit 0
done
# -n names the session in the Claude app's Remote Control list.
exec "$(dirname "$0")/launch_agent.sh" "$agent_dir" claude "$agent_dir" "Start up per AGENTS.md." --permission-mode auto -n "$agent_dir"
