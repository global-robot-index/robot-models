#!/bin/sh
# Install, remove, pause or inspect the nightly pipeline run (launchd user agent com.gri.models.nightly).
#   ops/nightly.sh install | uninstall | pause | resume | status | dry | run
# install renders ops/com.gri.models.nightly.plist for THIS checkout, so re-run it from the checkout the job
# should use (that checkout must be current with origin/main and hold the staged candidates).
set -e
LABEL=com.gri.models.nightly
HERE=$(cd "$(dirname "$0")/.." && pwd)
STATE="$HOME/.local/share/gri-models"
PLIST="$HOME/Library/LaunchAgents/$LABEL.plist"
PY=/Users/julieng/Projects/GRI/data/robot-models/.venv/bin/python
case "$1" in
  install)
    mkdir -p "$STATE" "$HOME/Library/LaunchAgents"
    sed -e "s|@PYTHON@|$PY|g" -e "s|@ROOT@|$HERE|g" -e "s|@HOME@|$HOME|g" "$HERE/ops/$LABEL.plist" > "$PLIST"
    plutil -lint "$PLIST"
    launchctl bootout "gui/$(id -u)/$LABEL" 2>/dev/null || true
    launchctl bootstrap "gui/$(id -u)" "$PLIST"
    echo "installed for $HERE; daily 03:30; status: $STATE/status.md" ;;
  uninstall)
    launchctl bootout "gui/$(id -u)/$LABEL" 2>/dev/null || true
    rm -f "$PLIST"
    echo "removed" ;;
  pause)
    mkdir -p "$STATE"; touch "$STATE/PAUSE"
    echo "paused: the job exits at once (a run in progress stops before its next stage)" ;;
  resume)
    rm -f "$STATE/PAUSE"
    echo "resumed" ;;
  status)
    launchctl print "gui/$(id -u)/$LABEL" 2>/dev/null | grep -E 'state|runs|last exit|path =' || echo "not loaded"
    [ -e "$STATE/PAUSE" ] && echo "PAUSED (PAUSE file present)"
    cat "$STATE/status.md" 2>/dev/null || echo "no run recorded yet" ;;
  dry)
    cd "$HERE" && PYTHONPATH=".:$HOME/Projects/GRI/data/pipeline" "$PY" -u ops/nightly.py --dry ;;
  run)
    launchctl kickstart "gui/$(id -u)/$LABEL" ;;
  *)
    echo "usage: $0 install|uninstall|pause|resume|status|dry|run"; exit 1 ;;
esac
