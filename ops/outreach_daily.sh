#!/bin/sh
# Install, remove, pause or inspect the daily outreach handoff job (launchd user agent com.gri.models.outreach, 09:15).
#   ops/outreach_daily.sh install | uninstall | pause | resume | live | unlive | status | dry | run | ack <id|all> | watch
# install renders ops/com.gri.models.outreach.plist for THIS checkout. Installing never sends anything: the job only
# sends while the LIVE file exists (`live`), is not paused, and the other guards in ops/outreach_daily.py allow it.
set -e
LABEL=com.gri.models.outreach
HERE=$(cd "$(dirname "$0")/.." && pwd)
STATE="$HOME/.local/share/gri-models/outreach"
PLIST="$HOME/Library/LaunchAgents/$LABEL.plist"
PY=/Users/julieng/Projects/GRI/data/robot-models/.venv/bin/python
export PYTHONPATH="$HERE:$HOME/Projects/GRI/data/pipeline"
case "$1" in
  install)
    mkdir -p "$STATE" "$HOME/Library/LaunchAgents"
    sed -e "s|@PYTHON@|$PY|g" -e "s|@ROOT@|$HERE|g" -e "s|@HOME@|$HOME|g" "$HERE/ops/$LABEL.plist" > "$PLIST"
    plutil -lint "$PLIST"
    launchctl bootout "gui/$(id -u)/$LABEL" 2>/dev/null || true
    launchctl bootstrap "gui/$(id -u)" "$PLIST"
    if [ -e "$STATE/LIVE" ]; then echo "LIVE flag is PRESENT: the job will send"; else echo "no LIVE flag: the job plans and watches but never sends"; fi
    echo "installed for $HERE; daily 09:15; status: $STATE/status.md, inbox: $STATE/inbox.md" ;;
  uninstall)
    launchctl bootout "gui/$(id -u)/$LABEL" 2>/dev/null || true
    rm -f "$PLIST"
    echo "removed (state kept in $STATE)" ;;
  pause)
    mkdir -p "$STATE"; touch "$STATE/PAUSE"
    echo "paused: the job exits at once; a batch in progress stops before its next email" ;;
  resume)
    rm -f "$STATE/PAUSE"
    echo "resumed (still sends only if the LIVE flag exists)" ;;
  live)
    mkdir -p "$STATE"; touch "$STATE/LIVE"
    echo "LIVE flag created: the next run (weekdays from 09:15) may send up to 20 new + due follow-ups" ;;
  unlive)
    rm -f "$STATE/LIVE"
    echo "LIVE flag removed: the job only plans and watches" ;;
  status)
    launchctl print "gui/$(id -u)/$LABEL" 2>/dev/null | grep -E 'state|runs|last exit|path =' || echo "not loaded"
    [ -e "$STATE/PAUSE" ] && echo "PAUSED (PAUSE file present)"
    if [ -e "$STATE/LIVE" ]; then echo "LIVE flag: PRESENT (sending enabled)"; else echo "LIVE flag: absent (never sends)"; fi
    cat "$STATE/status.md" 2>/dev/null || echo "no run recorded yet" ;;
  dry)
    cd "$HERE" && "$PY" -u ops/outreach_daily.py --dry ;;
  run)
    launchctl kickstart "gui/$(id -u)/$LABEL" ;;
  watch)
    cd "$HERE" && "$PY" -u ops/outreach_daily.py --stages d --force-watch ;;
  ack)
    shift; cd "$HERE" && "$PY" ops/outreach_daily.py --ack "$@" ;;
  *)
    echo "usage: $0 install|uninstall|pause|resume|live|unlive|status|dry|run|watch|ack <id|all>"; exit 1 ;;
esac
