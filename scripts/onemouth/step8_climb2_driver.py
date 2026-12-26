"""Rung 2 in order, one stage at a time on all processors (Da Boss 12-26, "Climb with mouth 35"), each gated on the
one before (WORKPLAN, 12-26):
  1. the fake's true mouth on rung 2 (step8_rungs fake2_test truth), if not done: it must pass rungs 1 and 2;
  2. step8_rung_checks on mouth 35's ũ against step8_leader_checks' record: the same numbers;
  3. step8_rung_checks on the fake's rung-2 result: its true mouth must pass with its checks;
  4. mouth 35 on rung 2 of his clip (step8_rungs climb2 his 35);
  5. its checks on every sound of rungs 1-2 (step8_rung_checks his r2_35 2);
then it stops for the report. A gate that fails stops it there, for a look.

    python scripts/onemouth/step8_climb2_driver.py      (log: out/onemouth/step8_climb2.log)
"""
import json
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "analysis/onemouth"
SCR = ROOT / "out/onemouth"
PY = sys.executable
LOG = SCR / "step8_climb2.log"


def log(s):
    with open(LOG, "a") as fh:
        fh.write(time.strftime("%m-%d %H:%M ") + s + "\n")


def stage(name, args, logfile):
    log(f"{name}: started")
    with open(SCR / logfile, "a") as fh:
        r = subprocess.run([PY, "-u"] + [str(ROOT / a) if a.endswith(".py") else a for a in args], stdout=fh,
                           stderr=subprocess.STDOUT, cwd=ROOT)
    log(f"{name}: ended ({r.returncode})")
    return r.returncode == 0


def main():
    f1 = OUT / "step8_round2_fake_truth.json"
    lf = SCR / "step8_round2_fake_truth.log"           # stage 1 already started on its own (12-26 04:55)
    while lf.exists() and "R2 FAKE DONE" not in lf.read_text():
        time.sleep(60)
    if not f1.exists():
        stage("1 fake rung 2", ["scripts/onemouth/step8_rungs.py", "fake2_test", "truth"], "step8_round2_fake_truth.log")
    r1 = json.loads(f1.read_text()) if f1.exists() else {}
    rr = r1.get("after", {}).get("judge", {}).get("rungs", {})
    log(f"1 fake rung 2: {json.dumps({k: (v.get('chi2'), v.get('bound'), v.get('within')) for k, v in rr.items()}, default=float)}")
    if not r1.get("passes"):
        log("STOP: the fake's true mouth does not pass rung 2"); return
    f2 = OUT / "step8_climb_his_same35_checks.json"
    if not (f2.exists() and json.loads(f2.read_text()).get("against_leader_checks", {}).get("same")):
        stage("2 same35", ["scripts/onemouth/step8_rung_checks.py", "same35"], "step8_rung_checks_same35.log")
    r2 = json.loads(f2.read_text())
    log(f"2 same35: {json.dumps(r2.get('against_leader_checks'), default=float)}")
    if not r2.get("against_leader_checks", {}).get("same"):
        log("STOP: the rung checks do not reproduce the leader checks on mouth 35's ũ"); return
    f3 = OUT / "step8_climb_fake_r2_truth_checks.json"
    if not (f3.exists() and json.loads(f3.read_text()).get("passes")):
        if not stage("3 fake checks", ["scripts/onemouth/step8_rung_checks.py", "fake", "r2_truth", "2"],
                     "step8_rung_checks_fake.log"):
            log("STOP: the fake's rung checks failed to run"); return
    r3 = json.loads((OUT / "step8_climb_fake_r2_truth_checks.json").read_text())
    log(f"3 fake checks: {json.dumps({k: (v['chi2_checked'], v['bound'], v['within']) for k, v in r3['rungs'].items()}, default=float)}; "
        f"chosen {json.dumps({st: v['chosen'] for st, v in r3['stretches'].items()})}")
    if not r3.get("passes"):
        log("STOP: the fake's true mouth fails its rung checks"); return
    stage("4 mouth 35 rung 2", ["scripts/onemouth/step8_rungs.py", "climb2", "his", "35"], "step8_climb2_his_35.log")
    if not (SCR / "step8_climb_raw/his_r2_35_final.pkl").exists():
        log("STOP: mouth 35's rung 2 did not finish"); return
    if not stage("5 mouth 35 checks", ["scripts/onemouth/step8_rung_checks.py", "his", "r2_35", "2"],
                 "step8_rung_checks_his_35.log"):
        log("STOP: mouth 35's rung checks failed to run"); return
    r5 = json.loads((OUT / "step8_climb_his_r2_35_checks.json").read_text())
    log(f"5 mouth 35 checks: {json.dumps({k: (v['chi2_checked'], v['bound'], v['within']) for k, v in r5['rungs'].items()}, default=float)}; "
        f"passes {r5['passes']}")
    log("CLIMB2 DONE")


if __name__ == "__main__":
    main()
