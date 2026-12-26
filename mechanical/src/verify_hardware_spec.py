"""Standalone consistency validator between docs/agent/hardware-spec.json,
mechanical/src/params.json, bundled OEM STEP assets, and required docs.

Run manually after any hardware parameter update:
  Linux/macOS: .venv/bin/python mechanical/src/verify_hardware_spec.py
  Windows:     .\\.venv\\Scripts\\python.exe mechanical\\src\\verify_hardware_spec.py
"""
from __future__ import annotations

import hashlib
import json
import math
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

SRC = Path(__file__).resolve().parent
REPO = SRC.parent.parent
SPEC_PATH = REPO / "docs" / "agent" / "hardware-spec.json"
PARAMS_PATH = SRC / "params.json"


def _close(a, b, tol: float = 1e-6) -> bool:
    if isinstance(a, (list, tuple)) and isinstance(b, (list, tuple)):
        return len(a) == len(b) and all(_close(x, y, tol) for x, y in zip(a, b))
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return math.isclose(float(a), float(b), rel_tol=0.0, abs_tol=tol)
    return a == b


def main() -> None:
    checks: list[dict] = []

    def expect(name: str, passed: bool, detail: str) -> None:
        checks.append({"name": name, "pass": bool(passed), "detail": detail})

    # 1. Required documentation files exist
    required_docs = [
        "AGENTS.md",
        "docs/agent/hardware-spec.json",
        "docs/agent/hardware-modeling-guide.md",
        "docs/design/hardware.md",
        "docs/design/hardware-measurement-gaps.md",
        "docs/design/hardware-layout.md",
        "docs/design/manufacturing-and-assembly-spec.md",
        "docs/design/manufacturing-roadmap-checklist.md",
    ]
    missing_docs = [p for p in required_docs if not (REPO / p).is_file()]
    expect("required_docs_exist", not missing_docs, "all hardware & agent docs present" if not missing_docs else f"missing: {missing_docs}")

    spec = json.loads(SPEC_PATH.read_text(encoding="utf-8"))
    params = json.loads(PARAMS_PATH.read_text(encoding="utf-8"))

    # 2. Bundled HX-08LCM OEM STEP exists & SHA256 matches
    asset = spec["bundledAssets"]["hx08lcmStep"]
    step_path = REPO / asset["repoPath"]
    step_ok = step_path.is_file()
    digest = hashlib.sha256(step_path.read_bytes()).hexdigest() if step_ok else ""
    expect("bundled_hx08_step_sha256", step_ok and digest == asset["sha256"],
           f"{asset['repoPath']} sha256={digest[:16]}..." if step_ok else f"missing {asset['repoPath']}")

    # 3. HX-08LCM servo geometry, connector & fasteners match params.json
    s_spec = spec["hardware"]["hx08lcm_servo"]
    s_param = params["servo"]
    servo_fields = [
        "length", "width", "bodyWidth", "caseHeight", "span", "axisOffset",
        "faceOffset", "mainTip", "assistantTip", "bossD", "earOffset",
        "earThickness", "earPitch", "hornD", "hornPCD", "hornHoleD",
        "mainHornThickness", "assistantHornThickness", "pilotD", "plateGap", "kneeReliefD",
    ]
    servo_diffs = [k for k in servo_fields if not _close(s_spec["mechanical"][k], s_param[k])]
    expect("servo_dimensions_match", not servo_diffs,
           "all 21 HX-08LCM dimensional fields match params.json" if not servo_diffs else f"mismatches: {servo_diffs}")

    conn_spec = s_spec["connector"]
    conn_param = s_param["connector"]
    conn_ok = (
        conn_spec["model"] == conn_param["model"]
        and _close(conn_spec["ports"], conn_param["ports"])
        and _close(conn_spec["opening"], conn_param["opening"])
        and _close(conn_spec["plugBendProjectionMm"], conn_param["plugBendProjectionMm"])
        and _close(conn_spec["suppliedCableLengthMm"], s_param["cableLengthMm"])
    )
    expect("servo_connector_match", conn_ok, "dual ±Y MX1.25 3P ports, opening, projection and 85 mm cable length match")

    fast_spec = s_spec["fasteners"]
    fast_param = s_param["fasteners"]
    fast_ok = (
        fast_spec["earThread"] == fast_param["earThread"]
        and fast_spec["hornThread"] == fast_param["hornThread"]
        and fast_spec["centerLockScrew"] == fast_param["centerLockScrew"]
        and s_spec["mechanical"]["splineTeeth"] == fast_param["splineTeeth"]
    )
    expect("servo_fasteners_match", fast_ok, "M2 ear/horn threads, M2.3x4 center lock screw and 25T spline match")

    # 4. Peripheral hardware envelopes, positions, masses, mounting holes & FOVs match params.json
    h_spec = spec["hardware"]
    h_param = params["hardware"]
    mapping = [
        ("battery", "battery", ["size", "position", "massKg"]),
        ("controller_stack", "controller", ["size", "position", "mountingHolePitch", "mountingHoleDiameter", "massKg"]),
        ("power_board", "powerBoard", ["size", "position", "massKg"]),
        ("camera", "camera", ["size", "position", "mountingHolePitchY", "mountingHoleZ", "mountingHoleDiameter", "massKg"]),
        ("tof8x8", "tof8x8", ["size", "position", "mountingHolePitchY", "mountingHoleDiameter", "massKg"]),
        ("speaker", "speaker", ["size", "massKg"]),
    ]
    hw_diffs = []
    for sk, pk, fields in mapping:
        for f in fields:
            if not _close(h_spec[sk]["mechanical"][f], h_param[pk][f]):
                hw_diffs.append(f"{pk}.{f}: spec={h_spec[sk]['mechanical'][f]} vs params={h_param[pk][f]}")
    # Optical fields for camera & ToF
    for sk, pk, fields in [
        ("camera", "camera", ["fovDeg", "rangeMm"]),
        ("tof8x8", "tof8x8", ["fovDeg", "rangeMm", "maxSpecRangeMm"]),
    ]:
        for f in fields:
            if not _close(h_spec[sk]["optical"][f], h_param[pk][f]):
                hw_diffs.append(f"{pk}.{f}: spec={h_spec[sk]['optical'][f]} vs params={h_param[pk][f]}")
    # Wheel motor placeholder
    if not _close(h_spec["wheel_motor"]["mechanical"]["size"], h_param["wheelMotor"]["size"]):
        hw_diffs.append("wheelMotor.size mismatch")
    if not _close(h_spec["wheel_motor"]["mechanical"]["unitMassKg"], h_param["wheelMotor"]["massKg"]):
        hw_diffs.append("wheelMotor.massKg mismatch")
    expect("peripherals_match_params", not hw_diffs,
           "all WonderDuck peripherals & wheelMotor placeholder match params.json" if not hw_diffs else "; ".join(hw_diffs))

    # 5. Fixture baseline parameters match params.json
    f_spec = spec["fixtureBaseline"]
    f_diffs = []
    for k in ("hipX", "offset", "thigh", "shin"):
        if not _close(f_spec[k], params[k]):
            f_diffs.append(f"params.{k}")
    for k in ("rollY", "minHipWheel", "hindPitchMax", "headMargin", "neckBase",
              "neckSpacing", "headExtension", "earSeat", "through", "headD", "headH", "relief",
              "chassisPlateThickness", "chassisPlateCenterY"):
        if not _close(f_spec[k], params["fixture"][k]):
            f_diffs.append(f"fixture.{k}")
    expect("fixture_baseline_match", not f_diffs,
           "all 18 fixture, chassis & kinematic baseline fields match params.json" if not f_diffs else f"mismatches: {f_diffs}")

    # 6. Mass subtotal arithmetic check
    mb = spec["massBudgetKg"]["confirmedElectronicsAndServos"]
    computed = round(mb["servos_19x"] + mb["battery"] + mb["controller_stack"] + mb["power_board"] + mb["camera"] + mb["tof8x8"], 6)
    expect("mass_budget_subtotal", _close(computed, mb["subtotalKg"]),
           f"confirmed electronics + 19x servos = {computed} kg")

    failed = [c for c in checks if not c["pass"]]
    result = {
        "spec": str(SPEC_PATH.relative_to(REPO)),
        "params": str(PARAMS_PATH.relative_to(REPO)),
        "overall": not failed,
        "checks": checks,
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))
    raise SystemExit(1 if failed else 0)


if __name__ == "__main__":
    main()
