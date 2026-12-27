"""Verify consistency between Fenrir-V3 authoritative hardware spec, params.json,
official GO-M8010-6.stp SHA256, and required V3 engineering documentation."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

SRC = Path(__file__).resolve().parent
REPO = SRC.parent.parent
SPEC_PATH = REPO / "docs" / "agent" / "v3-hardware-spec.json"
PARAMS_PATH = SRC / "params.json"


def run_checks() -> dict:
    checks = []

    req_docs = [
        SPEC_PATH,
        PARAMS_PATH,
        REPO / "docs" / "design" / "v3-gom8010-wheel-legged-architecture.md",
        REPO / "docs" / "design" / "v3-hardware-measurement-gaps.md",
        REPO / "docs" / "design" / "v3-manufacturing-roadmap-checklist.md",
    ]
    missing = [str(p.relative_to(REPO)) for p in req_docs if not p.exists()]
    checks.append({
        "name": "v3_required_docs_exist",
        "pass": not missing,
        "detail": "all V3 spec, gaps, roadmap & architecture docs present" if not missing else f"missing: {missing}",
    })

    spec = json.loads(SPEC_PATH.read_text(encoding="utf-8"))
    params = json.loads(PARAMS_PATH.read_text(encoding="utf-8"))

    # 1) Official GO-M8010-6 STEP SHA256
    m_spec = spec["actuators"]["goM8010_6"]
    m_par = params["motor"]
    step_file = REPO / m_spec["stepPath"]
    sha = hashlib.sha256(step_file.read_bytes()).hexdigest() if step_file.exists() else ""
    sha_ok = (sha == m_spec["stepSha256"] == m_par["stepSha256"])
    checks.append({
        "name": "go_m8010_step_sha256",
        "pass": sha_ok,
        "detail": f"{m_spec['stepPath']} sha256={sha[:16]}..." if sha_ok else f"mismatch: disk={sha} spec={m_spec['stepSha256']} params={m_par['stepSha256']}",
    })

    # 2) Motor dimensional & mounting interface consistency
    mismatches = []
    for sk, pk in [
        ("outerDiameter", "outerDiameter"),
        ("thickness", "thickness"),
        ("outputFlangeDiameter", "outputFlangeDiameter"),
        ("quantity", "quantity"),
    ]:
        if m_spec[sk] != m_par[pk]:
            mismatches.append(f"motor.{pk}: spec={m_spec[sk]} params={m_par[pk]}")
    if m_spec["statorBolts"]["pcd"] != m_par["statorPCD"] or m_spec["statorBolts"]["count"] != m_par["statorBolts"]:
        mismatches.append("motor.statorBolts mismatch")
    if m_spec["outputBolts"]["pcd"] != m_par["outputPCD"] or m_spec["outputBolts"]["count"] != m_par["outputBolts"]:
        mismatches.append("motor.outputBolts mismatch")
    if m_spec["rearConnectors"]["requiredRearPlugAndBendClearanceMm"] != m_par["rearConnectorTunnelMinMm"]:
        mismatches.append("motor.rearConnectorTunnelMinMm mismatch")
    checks.append({
        "name": "go_m8010_interfaces_match",
        "pass": not mismatches,
        "detail": "all GO-M8010-6 dimensions, 8xM3@92, 6xM4@28.8 & XT30(2+2) tunnel specs match" if not mismatches else "; ".join(mismatches),
    })

    # 3) Kinematics & DFM stackup baseline consistency
    k_spec = spec["kinematicsBaseline"]
    k_mis = []
    for k in ("hipX", "rollY", "offset", "dualMotorRearTunnelGap", "thigh", "shin", "legThickness", "legHalfSpan", "wheelCenterYOffset"):
        if k_spec[k] != params[k]:
            k_mis.append(f"{k}: spec={k_spec[k]} params={params[k]}")
    if k_spec["fourBar"] != params["fourBar"]:
        k_mis.append(f"fourBar mismatch: spec={k_spec['fourBar']} params={params['fourBar']}")
    checks.append({
        "name": "kinematics_and_stackup_match",
        "pass": not k_mis,
        "detail": "all 10 kinematic & coaxial dual-motor stackup fields match" if not k_mis else "; ".join(k_mis),
    })

    # 4) Wheel & split CNC rim dimensions
    w_spec = spec["hardware"]["wheelTire"]
    w_par = params["wheel"]
    w_mis = []
    for k in ("diameter", "radius", "tireWidth", "rimOuterDiameter", "rimInnerDiameter", "quantity"):
        if w_spec[k] != w_par[k]:
            w_mis.append(f"wheel.{k}: spec={w_spec[k]} params={w_par[k]}")
    if w_spec["splitBolts"]["pcd"] != w_par["splitBoltPCD"] or w_spec["splitBolts"]["count"] != w_par["splitBoltCount"]:
        w_mis.append("wheel.splitBolts mismatch")
    checks.append({
        "name": "wheel_and_split_rim_match",
        "pass": not w_mis,
        "detail": "7-inch pneumatic tire & 2-piece split CNC 7075 rim specs match" if not w_mis else "; ".join(w_mis),
    })

    # 5) All electronics & head sensors envelopes match
    e_mis = []
    for key in ("orinNano", "battery", "stm32h7", "pdbDump", "camera"):
        if spec["hardware"][key]["size"] != params["electronics"][key]["size"]:
            e_mis.append(f"{key}.size mismatch")
        if spec["hardware"][key]["position"] != params["electronics"][key]["position"]:
            e_mis.append(f"{key}.position mismatch")
    for key in ("lidar",):
        for f in ("diameter", "height", "position", "tiltDeg"):
            if spec["hardware"][key][f] != params["electronics"][key][f]:
                e_mis.append(f"{key}.{f} mismatch")
    if spec["hardware"]["estop"]["position"] != params["electronics"]["estop"]["position"]:
        e_mis.append("estop.position mismatch")
    checks.append({
        "name": "electronics_and_sensors_match",
        "pass": not e_mis,
        "detail": "all 7 electronics/sensor envelopes (Orin, 6S, STM32H7, PDB, E-Stop, L1/L2, D435i) match" if not e_mis else "; ".join(e_mis),
    })

    # 6) Review-only governance guard
    gov_ok = (spec["status"] == "PRE_PRODUCTION_REVIEW_ONLY" and params["status"] == "PRE_PRODUCTION_REVIEW_ONLY")
    checks.append({
        "name": "pre_production_governance_status",
        "pass": gov_ok,
        "detail": "both spec and params explicitly marked PRE_PRODUCTION_REVIEW_ONLY pending caliper checks",
    })

    overall = all(c["pass"] for c in checks)
    return {
        "spec": str(SPEC_PATH.relative_to(REPO)),
        "params": str(PARAMS_PATH.relative_to(REPO)),
        "overall": overall,
        "checks": checks,
    }


if __name__ == "__main__":
    res = run_checks()
    print(json.dumps(res, ensure_ascii=False, indent=2))
    sys.exit(0 if res["overall"] else 1)
