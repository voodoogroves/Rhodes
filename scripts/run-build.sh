#!/bin/bash
# run-build.sh: run one long build with limits, a heartbeat and a clear last line.
#
#   run-build.sh [-n NAME] [-t SECONDS] [-m MEGABYTES] [-i HEARTBEAT] -- command args...
#
# Use for: model builds and anything else that can loop, eat memory or run
# longer than a few minutes (python writeframe.py, a whole-set build).
# Skip for: quick commands, anything interactive, installs (those have their
# own game-closed check), and xEdit runs (they run inside MO2).
#
# What it does: one build at a time (lock), a memory cap (ulimit -v), a hard
# timeout, all output to a log, a short line every HEARTBEAT seconds, and a
# final line starting BUILD OK / BUILD FAILED / BUILD TIMED OUT / BUILD REFUSED.
# Exit code: the command's own; 124 timeout; 3 refused (another build running).
# Run it in the background and watch the log or the heartbeat lines.

T=1800; M=8192; N=build; HB=60
while getopts "t:m:n:i:" o; do
  case $o in t) T=$OPTARG;; m) M=$OPTARG;; n) N=$OPTARG;; i) HB=$OPTARG;; *) exit 2;; esac
done
shift $((OPTIND - 1))
[ "${1:-}" = "--" ] && shift
[ $# -gt 0 ] || { echo "usage: run-build.sh [-n name] [-t secs] [-m MB] [-i secs] -- command..."; exit 2; }

DIR=${XDG_CACHE_HOME:-$HOME/.cache}/run-build; mkdir -p "$DIR"
LOCK=$DIR/lock
exec 9>"$LOCK"
if ! flock -n 9; then
  echo "BUILD REFUSED: another build is running ($(cat "$LOCK.info" 2>/dev/null))"
  exit 3
fi
LOG=$DIR/$N-$(date +%m%d-%H%M%S).log
echo "$N pid $$ since $(date +%H:%M), log $LOG" > "$LOCK.info"

echo "[run-build] $N: limit ${M}MB, timeout ${T}s, log $LOG"
( ulimit -v $((M * 1024)); exec timeout -k 10 "$T" "$@" ) > "$LOG" 2>&1 &
PID=$!

SECONDS=0; last=0; quiet=0
while kill -0 "$PID" 2>/dev/null; do
  sleep 1
  if (( SECONDS - last >= HB )); then
    last=$SECONDS
    sz=$(stat -c %s "$LOG")
    if [ "$sz" = "${prev:-}" ]; then quiet=$((quiet + 1)); else quiet=0; fi
    prev=$sz
    free=$(awk '/MemAvailable/ {printf "%d", $2/1024}' /proc/meminfo)
    tail1=$(tail -n 1 "$LOG" | cut -c1-60)
    note=""; (( quiet >= 3 )) && note=" QUIET ${quiet}m"
    printf '[run-build] %02d:%02d free %sMB%s | %s\n' $((SECONDS/60)) $((SECONDS%60)) "$free" "$note" "$tail1"
  fi
done
wait "$PID"; rc=$?
el=$(printf '%dm%02ds' $((SECONDS/60)) $((SECONDS%60)))

if [ $rc -eq 0 ]; then
  echo "BUILD OK: $N in $el. Log: $LOG"
else
  if [ $rc -eq 124 ]; then why="TIMED OUT after ${T}s"
  elif [ $rc -eq 137 ] || [ $rc -eq 143 ] || grep -q "MemoryError\|Cannot allocate\|std::bad_alloc" "$LOG"; then
    why="FAILED, out of memory or killed (cap ${M}MB)"
  else why="FAILED rc=$rc"; fi
  echo "--- last lines of the log ---"; tail -n 5 "$LOG" | cut -c1-100
  echo "BUILD $why: $N after $el. Log: $LOG"
fi
rm -f "$LOCK.info"
exit $rc
