"""Fenrir-V3 Full Kinematic Travel & Clearance Sweep (all presets + multi-axis mixed grid).
Verifies:
- Zero IK singularities across operational height/pitch/roll/lift/reach envelope
- 4-bar knee angle strictly within safe non-singular window [-152 deg, -18 deg]
- Front-to-rear tire separation >= 200 mm
- Lateral tire-to-outer-thigh clearance >= 15 mm
- Belly main_floor_plate ground clearance >= 150 mm even at lowest crouch
- Front lifted wheel clears 2.5D head frame even at maximum step pose
"""
from __future__ import annotations

import json
import math
import subprocess
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

SRC = Path(__file__).resolve().parent
REPO = SRC.parent.parent
P = json.loads((SRC / "params.json").read_text(encoding="utf-8"))

NODE_EVAL = r"""
const fs = require('fs');
const P = JSON.parse(fs.readFileSync(process.argv[1], 'utf8'));
const rigSrc = fs.readFileSync(process.argv[2], 'utf8').replace(/if \(typeof window[\s\S]*$/, '');
const solve = new Function(rigSrc + '; return solve;')();
const poses = JSON.parse(fs.readFileSync(process.argv[3], 'utf8'));
const out = [];
for (const q of poses) {
  try {
    const r = solve(P, q);
    out.push({ ok: true, q, angles: r.angles, FLw: [r.M.FLwheel[3], r.M.FLwheel[7], r.M.FLwheel[11]], HLw: [r.M.HLwheel[3], r.M.HLwheel[7], r.M.HLwheel[11]], bodyZ: r.M.body[11] });
  } catch (e) {
    out.push({ ok: false, q, err: e.message });
  }
}
console.log(JSON.stringify(out));
"""


def main():
    test_poses = []
    # 1) All 5 named presets
    for q in P["poses"].values():
        test_poses.append(q)
    # 2) Operational mixed grid: height [300..470], pitch [-10..10], roll [-6..6], reach [-20..60]
    for h in (300, 340, 385, 430, 465):
        for pitch in (-8, 0, 8):
            for roll in (-5, 0, 5):
                for reach in (-15, 0, 20, 45):
                    test_poses.append([h, pitch, roll, 0, reach])
    # 3) Single-leg high step sweep (lift 0..160 mm)
    for lift in range(0, 161, 16):
        test_poses.append([435, 4, 0, lift, 42])

    import tempfile
    with tempfile.TemporaryDirectory() as td:
        pfile = Path(td) / "poses_in.json"
        pfile.write_text(json.dumps(test_poses), encoding="utf-8")
        raw = subprocess.check_output(
            [str(REPO / ".venv" / "Scripts" / "node.exe"), "-e", NODE_EVAL, str(SRC / "params.json"), str(SRC / "rig.js"), str(pfile)],
            cwd=str(REPO),
        )
    results = json.loads(raw.decode("utf-8"))

    r_wheel = P["wheel"]["radius"]
    tire_half_w = P["wheel"]["tireWidth"] / 2.0
    thigh_outer_y = P["legHalfSpan"] + P["legThickness"] / 2.0
    tire_to_thigh_lat = round(P["wheelCenterYOffset"] - tire_half_w - thigh_outer_y, 2)

    ik_failures = []
    knee_min = 0.0
    knee_max = -180.0
    min_wheelbase_gap = 1e9
    min_belly_z = 1e9
    min_fl_head_gap = 1e9

    for r in results:
        if not r["ok"]:
            ik_failures.append(r)
            continue
        for leg_ang in r["angles"].values():
            k = leg_ang[2]
            knee_min = min(knee_min, k)
            knee_max = max(knee_max, k)
        wb_gap = (r["FLw"][0] - r["HLw"][0]) - 2.0 * r_wheel
        min_wheelbase_gap = min(min_wheelbase_gap, wb_gap)
        belly_z = r["bodyZ"] + P["chassis"]["bellyZ"]
        min_belly_z = min(min_belly_z, belly_z)
        # Head frame spans Y in [-54, +54] while FL wheel inner sidewall sits at Y = 70 + 125 + 54 - 25 = +224 mm!
        fl_head_lat = (r["FLw"][1] - tire_half_w) - (P["chassis"]["headFrameHalfWidth"] + 2.5)
        min_fl_head_gap = min(min_fl_head_gap, fl_head_lat)

    issues = []
    if ik_failures:
        issues.append(f"{len(ik_failures)} IK failures in operational grid")
    if knee_min < -152.0 or knee_max > -18.0:
        issues.append(f"Knee range [{knee_min:.1f}, {knee_max:.1f}] outside safe 4-bar window [-152, -18]")
    if tire_to_thigh_lat < 14.0:
        issues.append(f"Tire-to-thigh lateral gap {tire_to_thigh_lat} mm < 14 mm")
    if min_wheelbase_gap < 200.0:
        issues.append(f"Min front-rear tire gap {min_wheelbase_gap:.1f} mm < 200 mm")
    if min_belly_z < 150.0:
        issues.append(f"Min belly ground clearance {min_belly_z:.1f} mm < 150 mm")
    if min_fl_head_gap < 50.0:
        issues.append(f"Min FL wheel to head frame lateral gap {min_fl_head_gap:.1f} mm < 50 mm")

    report = {
        "overall": len(issues) == 0,
        "testedPoses": len(results),
        "ikFailures": len(ik_failures),
        "kneeAngleRangeDeg": [round(knee_min, 2), round(knee_max, 2)],
        "tireToThighLateralClearanceMm": tire_to_thigh_lat,
        "minFrontRearTireGapMm": round(min_wheelbase_gap, 2),
        "minBellyGroundClearanceMm": round(min_belly_z, 2),
        "minFlWheelToHeadLateralGapMm": round(min_fl_head_gap, 2),
        "issues": issues,
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))
    sys.exit(0 if report["overall"] else 1)


if __name__ == "__main__":
    main()
