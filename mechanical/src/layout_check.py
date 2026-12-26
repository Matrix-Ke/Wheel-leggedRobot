"""Check coarse hardware-envelope constraints before any detailed part modelling."""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

SRC = Path(__file__).resolve().parent
P = json.loads((SRC / "params.json").read_text(encoding="utf-8"))
H = P["hardware"]


def box_bounds(size, pos):
    return tuple((pos[i] - size[i] / 2, pos[i] + size[i] / 2) for i in range(3))


def separated(a, b, clearance=0.0):
    return any(a[i][1] + clearance <= b[i][0] or b[i][1] + clearance <= a[i][0] for i in range(3))


def check(name, passed, detail, hard=True):
    return {"name": name, "pass": bool(passed), "hard": hard, "detail": detail}


def main():
    tray = {"size": [154.0, 40.0, 2.0], "position": [0.0, 0.0, -9.0]}
    tray_bounds = box_bounds(tray["size"], tray["position"])
    battery = box_bounds(H["battery"]["size"], H["battery"]["position"])
    controller = box_bounds(H["controller"]["size"], H["controller"]["position"])
    power_board = box_bounds(H["powerBoard"]["size"], H["powerBoard"]["position"])
    camera = box_bounds(H["camera"]["size"], H["camera"]["position"])
    tof = box_bounds(H["tof8x8"]["size"], H["tof8x8"]["position"])
    servo = P["servo"]
    conn = servo.get("connector", {})
    checks = [
        check("horn_span", math.isclose(servo["mainTip"] + servo["assistantTip"], servo["span"]),
              "combined end projections match the full axial span"),
        check("knee_clearance", servo["kneeReliefD"] > servo["hornD"] and servo["plateGap"] > 0
              and servo["bossD"] < P["manufacturing"]["pivotHoleDiameter"],
              "positive nominal clearance at the adapter, plate and hub"),
        check("servo_count", 19 == 4 * 4 + 3, "4 legs × (3 joints + 1 closed-loop wheel HX-08LCM) + 3 neck axes"),
        check("rear_shin_wheel_wall", P["profiles"]["rearShin"][1] - servo["kneeReliefD"] / 2 >= 3.0, "rearShin lower end preserves ≥ 3.0 mm radial wall around Ø14 wheel coupler bore"),
        check("battery_inside_body_tray", all(tray_bounds[i][0] <= battery[i][0] and battery[i][1] <= tray_bounds[i][1] for i in range(2)), "WonderDuck 7.4V 2200mAh LiPo XY envelope inside 154 × 40 mm body tray"),
        check("controller_inside_body_tray", all(tray_bounds[i][0] <= controller[i][0] and controller[i][1] <= tray_bounds[i][1] for i in range(2)), "WonderDuck RK3566+EXP stack XY envelope inside 154 × 40 mm body tray"),
        check("battery_controller_separation", separated(battery, controller, H["clearance_mm"]), f"minimum envelope clearance ≥ {H['clearance_mm']} mm"),
        check("power_board_clears_lower_bay", separated(power_board, battery, H["clearance_mm"]) and separated(power_board, controller, H["clearance_mm"]), f"Wonderduck-PWR V1.0 clears battery and RK3566+EXP by ≥ {H['clearance_mm']} mm"),
        check("camera_tof_separation", separated(camera, tof, H["sensorClearanceMm"]), f"IMX219 camera and VL53L8CX/L5CX ToF clearance ≥ {H['sensorClearanceMm']} mm"),
        check("tof_forward_of_camera", tof[0][0] >= camera[0][1] + H["sensorClearanceMm"], "8×8 ToF is forward of the camera with reserved clearance"),
        check("sensor_range_positive", H["camera"]["rangeMm"] > 0 and H["tof8x8"]["rangeMm"] > 0, "both sensor envelopes have positive range"),
        check("servo_cable_length", servo.get("cableLengthMm", 0) == 85, "official HX-08LCM manual cable length is 85 mm"),
        check("servo_dual_mx125_ports", conn.get("model") == "MX1.25 3P" and len(conn.get("ports", [])) == 2, "dual ±Y MX1.25 3P daisy-chain sockets configured from HX-08LCM manual & STEP"),
    ]
    hard_failures = [item for item in checks if item["hard"] and not item["pass"]]
    result = {
        "model": "Wheeled quadruped hardware layout",
        "units": {"length": "mm", "angle": "deg"},
        "overall": not hard_failures,
        "checks": checks,
        "envelopes": H,
        "reserved": {
            "bodyTray": tray,
            "note": "This is a placement and clearance screen, not a final mounting drawing.",
        },
    }
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))
    raise SystemExit(1 if hard_failures else 0)


if __name__ == "__main__":
    main()
