#!/bin/bash
# Keeps the main evolution (evolve2.py) and the Branched Bnuy (branch.py) running while Da Boss is away (12-15: "this
# should ideally be an autonomous process so I don't need to be here for hours"). Each resumes from its saved state.
# The main run is not restarted if it ended on its own (a wall: its log's last line is its final "best"); a branch
# adoption stops and restarts it within seconds, so it is restarted only after two missed checks in a row.
# Run from the repo root: nohup setsid bash scripts/evolve/supervise.sh > out/evolve/supervise.log 2>&1 < /dev/null &
cd "$(dirname "$0")/../.." || exit 1
source .venv/bin/activate
miss=0
while true; do
  if ! pgrep -f "scripts/evolve/branch.py" > /dev/null; then
    echo "$(date -u +%H:%M) branch.py not running: restarting"
    echo "--- $(date -u +%H:%M) restarted by the supervisor" >> out/evolve/branch_run.log
    WORKERS=2 nohup setsid python scripts/evolve/branch.py >> out/evolve/branch_run.log 2>&1 < /dev/null &
  fi
  if pgrep -f "scripts/evolve/evolve2.py" > /dev/null; then
    miss=0
  elif tail -1 out/evolve/phrase1id_run.log | grep -q "^best "; then
    miss=0          # ended on its own (a wall): left for the branches
  else
    miss=$((miss + 1))
    if [ $miss -ge 2 ]; then
      echo "$(date -u +%H:%M) evolve2.py not running: restarting (RESUME=1)"
      RESUME=1 WORKERS=4 nohup setsid python scripts/evolve/evolve2.py >> out/evolve/phrase1id_run.log 2>&1 < /dev/null &
      miss=0
    fi
  fi
  sleep 60
done
