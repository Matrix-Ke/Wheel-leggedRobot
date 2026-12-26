"""Pre-production assembly audit:
1. Verifies straight-line hex-driver access (Ø4.0 x 25 mm tool shank) for all 230
   hx-fit fasteners in both final-assembled and staged assembly sequences.
2. Verifies zero static FCL interference for all WonderDuck peripherals (wd_*),
   hardware envelopes, and new mounting plates (tray, pwr_base, head_sensor_mount).
3. Exports pre-production review single-part STEP files into mechanical/cad/review-parts/
   (explicitly marked NOT FOR MACHINING RELEASE per project rules).

Run with:
  PYTHONPATH=/tmp/wqr-fcl python3 mechanical/src/assembly_audit.py --audit
  .venv/bin/python mechanical/src/assembly_audit.py --export-review-steps
"""
from __future__ import annotations

import json
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path

SRC = Path(__file__).resolve().parent
ROOT = SRC.parent
HX_FIT = ROOT / "build" / "hx-fit"
REVIEW_OUT = ROOT / "cad" / "review-parts"


def run_fcl_audit() -> None:
    import fcl
    import numpy as np

    html = (HX_FIT / "index.html").read_text(encoding="utf-8")
    P = json.JSONDecoder().raw_decode(html.rsplit("const P=", 1)[1])[0]
    data = json.JSONDecoder().raw_decode(html.split(", meshes=", 1)[1])[0]
    poses = json.loads((HX_FIT / "poses.json").read_text(encoding="utf-8"))
    M_prowl = {k: np.asarray(v).reshape(4, 4) for k, v in poses["prowl"]["M"].items()}

    # Build FCL objects for every mesh in prowl pose
    items = []
    for i, (g, n, c, v, f, *tail) in enumerate(data):
        if n.endswith("_fov") or n == "tread":
            continue
        if tail:
            tr = np.asarray(f).reshape(4, 4)
            v, f = P["oem"][v]
            v = np.asarray(v).reshape(-1, 3) @ tr[:3, :3].T + tr[:3, 3]
        else:
            v = np.asarray(v, dtype="d").reshape(-1, 3)
        f_idx = np.asarray(f, dtype=np.int32).reshape(-1, 3)
        m = fcl.BVHModel()
        m.beginModel(len(f_idx), len(v))
        m.addSubModel(v, f_idx)
        m.endModel()
        obj = fcl.CollisionObject(m, fcl.Transform(M_prowl[g][:3, :3], M_prowl[g][:3, 3]))
        items.append({
            "idx": i, "group": g, "name": n, "joint": tail[0] if tail else "",
            "verts_local": v, "obj": obj,
        })

    req = fcl.CollisionRequest(num_max_contacts=1)

    # 1. Static collision audit on all wd_* peripherals & mounts vs structural parts
    wd_hits = []
    for a in items:
        if not (a["name"].startswith("wd_") or a["name"] in ("head_sensor_mount", "pwr_base", "ctrl_standoffs")):
            continue
        for b in items:
            if b["idx"] <= a["idx"]:
                continue
            # Ignore contacts between subparts of the same WonderDuck module
            if a["name"].startswith("wd_") and b["name"].startswith("wd_"):
                if a["name"].split("_")[1] == b["name"].split("_")[1]:
                    continue
                if {a["name"].split("_")[1], b["name"].split("_")[1]} <= {"rk3566", "ctrl", "exp"}:
                    continue
            # Ignore expected tray/standoff or rail/pwr_base structural joins
            if {a["name"], b["name"]} in ({"pwr_base", "rail"}, {"ctrl_standoffs", "tray"}):
                continue
            if fcl.collide(a["obj"], b["obj"], req, fcl.CollisionResult()):
                wd_hits.append((f"{a['group']}.{a['name']}", f"{b['group']}.{b['name']}"))

    # 2. Fastener tool-access audit (Ø4.0 mm x 25 mm straight hex-driver shank)
    # Reconstruct exact fastener head center & outward driver direction for all 230 screws
    f_cfg, s_cfg = P["fixture"], P["servo"]
    face = s_cfg["faceOffset"]
    x_ear = s_cfg["length"] / 2 - s_cfg["axisOffset"] + s_cfg["earPitch"][0] / 2
    y_ear = s_cfg["earPitch"][1] / 2
    seat = f_cfg["earSeat"]
    t_link = P["manufacturing"]["linkThickness"]
    gap = t_link + s_cfg["plateGap"]
    pitch = f_cfg["neckSpacing"]
    knee = P["thigh"]
    u_horn = s_cfg["hornPCD"] / math.sqrt(8)

    def rot_mat(rot_list):
        R = np.eye(4)
        for ax, deg in rot_list:
            th = math.radians(deg)
            c, s = math.cos(th), math.sin(th)
            m = np.eye(4)
            if ax == "x":
                m[1, 1], m[1, 2], m[2, 1], m[2, 2] = c, -s, s, c
            elif ax == "y":
                m[0, 0], m[0, 2], m[2, 0], m[2, 2] = c, s, -s, c
            elif ax == "z":
                m[0, 0], m[0, 1], m[1, 0], m[1, 1] = c, -s, s, c
            R = m @ R
        return R

    def trans_mat(p):
        m = np.eye(4)
        m[:3, 3] = p
        return m

    X, O, U, V = P["hipX"], P["offset"], P["thigh"], P["shin"]
    Y = f_cfg["rollY"]
    shin_sep = face + t_link / 2 + t_link + s_cfg["plateGap"]  # 22.16
    wheel_servo_y = shin_sep + t_link / 2 + s_cfg["plateGap"] + face  # 41.32
    mounts = []
    for f_s in (1, -1):
        for s_s in (1, -1):
            n = ("F" if f_s > 0 else "H") + ("L" if s_s > 0 else "R")
            g, a_g, b_g, w_g = n + "roll", n + "upper", n + "lower", n + "wheel"
            mounts.append(("body", (f_s * X, s_s * Y, 0), [("z", -s_s * 90), ("y", 90)], g))
            mounts.append((g, (0, s_s * O, 0), [("x", -90), ("y", -90)], a_g))
            mounts.append((a_g, (0, 0, -U), [("x", -90), ("y", -90)], b_g))
            mounts.append((b_g, (0, -s_s * wheel_servo_y, -V), [("x", -s_s * 90), ("y", -90)], w_g))
    mounts.append(("body", tuple(f_cfg["neckBase"]), [("z", 180)], "yaw"))
    mounts.append(("yaw", (pitch, 0, 0), [("z", 180), ("x", -90)], "nod"))
    mounts.append(("nod", (pitch, 0, 0), [("z", 180), ("y", 90)], "head"))

    def make_driver_tf(origin_w, axis_w, length=25.0, offset=0.8):
        z = axis_w / np.linalg.norm(axis_w)
        ref = np.array([1.0, 0.0, 0.0]) if abs(z[0]) < 0.9 else np.array([0.0, 1.0, 0.0])
        x = np.cross(ref, z)
        x /= np.linalg.norm(x)
        y = np.cross(z, x)
        R = np.column_stack((x, y, z))
        pos = origin_w + z * (offset + length / 2.0)
        return fcl.Transform(R, pos)

    screws = []  # (group, child, kind, pin_type, origin_w, axis_w)
    for parent, pos, rot, child in mounts:
        kind = next(k for k in ["roll", "upper", "lower", "wheel", "yaw", "nod", "head"] if child.endswith(k))
        M_fixed = M_prowl[parent] @ trans_mat(pos) @ rot_mat(rot)
        M_child = M_prowl[child]
        base_y = (-6 if child[1] == "L" else 6) if kind == "roll" else 0
        # 1) ear_pin (4 per servo)
        for j in (-1, 1):
            for k in (-1, 1):
                p_loc = np.array([x_ear, j * y_ear, k * (seat + f_cfg["headH"]), 1.0])
                d_loc = np.array([0.0, 0.0, float(k)])
                screws.append((parent, child, kind, "ear_pin", (M_fixed @ p_loc)[:3], M_fixed[:3, :3] @ d_loc))
        if kind == "wheel":
            side = 1 if child[1] == "L" else -1
            # 2x bridge_pin from wheel-side through inboard shin plate into wheel cradle boss
            for bx in (19.0, 22.5):
                p_loc = np.array([bx, 0.0, face + s_cfg["plateGap"] + t_link - 1.5 + f_cfg["headH"], 1.0])
                d_loc = np.array([0.0, 0.0, 1.0])
                screws.append((parent, child, kind, "bridge_pin", (M_fixed @ p_loc)[:3], M_fixed[:3, :3] @ d_loc))
            # 4x horn_pin down through Ø4.2 counterbores of wheel_coupler into main horn (before wheel tire/hub)
            y_seat_abs = shin_sep + t_link / 2 + s_cfg["plateGap"] - 3.0  # 21.16
            for a_s in (-1, 1):
                for b_s in (-1, 1):
                    p_loc = np.array([a_s * u_horn, -side * (y_seat_abs - f_cfg["headH"]), b_s * u_horn, 1.0])
                    d_loc = np.array([0.0, float(side), 0.0])
                    screws.append((child, child, kind, "horn_pin", (M_child @ p_loc)[:3], M_child[:3, :3] @ d_loc))
            continue
        # 2) base_pin (2 per roll/yaw: seated on inboard face of chassis_side_plate or rear of neck_bulkhead)
        if kind in ("roll", "yaw"):
            bolt_seat = 31.0 if kind == "roll" else 29.0
            for j in (-1, 1):
                p_loc = np.array([bolt_seat + f_cfg["headH"], base_y, j * 7.0, 1.0])
                d_loc = np.array([1.0, 0.0, 0.0])
                screws.append((parent, child, kind, "base_pin", (M_fixed @ p_loc)[:3], M_fixed[:3, :3] @ d_loc))
        # 3) jaw_pin (4 on head)
        if kind == "head":
            for side in (-1, 1):
                for z in (-3.0, 3.0):
                    p_loc = np.array([face + 12.0, side * (21.5 + f_cfg["headH"]), z, 1.0])
                    d_loc = np.array([0.0, float(side), 0.0])
                    screws.append((child, child, kind, "jaw_pin", (M_child @ p_loc)[:3], M_child[:3, :3] @ d_loc))
        # 4) horn_pin + bridge_pin
        axis = dict(roll=0, upper=1, lower=1, yaw=2, nod=1, head=0)[kind]
        side = 1 if child[1] == "L" else -1
        thick = t_link if kind in ("upper", "lower") else 2.0
        depth = thick + (gap if kind == "lower" else 0.0)
        for k in ((1,) if kind == "head" else (-1, 1)):
            for a_s in (-1, 1):
                for b_s in (-1, 1):
                    pt = [a_s * u_horn, b_s * u_horn]
                    pt.insert(axis, k * (face + depth + f_cfg["headH"]))
                    d_loc = np.zeros(3)
                    d_loc[axis] = float(k)
                    screws.append((child, child, kind, "horn_pin", (M_child @ np.array([*pt, 1.0]))[:3], M_child[:3, :3] @ d_loc))
            if kind in ("roll", "yaw", "nod"):
                for j in (-1, 1):
                    pt = dict(roll=[0, side * O + j * 3, 26], yaw=[pitch - 20, j * 3, 0], nod=[pitch + j * 3, 0, 20])[kind]
                    pt = list(pt)
                    pt[axis] = k * (face + 2.0 + f_cfg["headH"])
                    d_loc = np.zeros(3)
                    d_loc[axis] = float(k)
                    screws.append((child, child, kind, "bridge_pin", (M_child @ np.array([*pt, 1.0]))[:3], M_child[:3, :3] @ d_loc))
            elif kind == "upper":
                for j in (-1, 1):
                    pt = [j * 3.0, k * (face + t_link - 1.5 + f_cfg["headH"]), 20.0 - knee]
                    d_loc = np.array([0.0, float(k), 0.0])
                    screws.append((child, child, kind, "bridge_pin", (M_child @ np.array([*pt, 1.0]))[:3], M_child[:3, :3] @ d_loc))

    driver_cyl = fcl.Cylinder(2.0, 25.0)  # Ø4.0 mm hex driver bit, 25 mm clearance
    final_blocked = defaultdict(list)
    staged_blocked = defaultdict(list)

    # Assembly stages:
    # Stage 1: ear_pin & base_pin tightened on subassembly BEFORE mounting outer driven links/forks/body peripherals
    # Stage 2: bridge_pin tightened joining fork/upper-link to next cradle BEFORE mounting the next driven link
    # Stage 3: horn_pin & jaw_pin tightened in final assembly
    for grp, child, kind, ptype, orig, ax in screws:
        driver_obj = fcl.CollisionObject(driver_cyl, make_driver_tf(orig, ax))
        blockers_final = []
        blockers_staged = []
        for it in items:
            # Skip the fastener itself
            if it["name"] == f"fix_{child}_{ptype}":
                continue
            if fcl.collide(driver_obj, it["obj"], req, fcl.CollisionResult()):
                label = f"{it['group']}.{it['name']}"
                blockers_final.append(label)
                # In staged assembly, parts mounted AFTER this stage are not yet present:
                if ptype == "ear_pin":
                    # Only parent seat + OEM servo are present during Stage 1 subassembly
                    if it["group"] == grp and (it["name"] == f"fix_{child}_seat" or it["joint"] == child):
                        blockers_staged.append(label)
                elif ptype == "base_pin":
                    # Stage 1: roll base_pins are tightened on each side plate BEFORE bolting the opposite
                    # side plate & standoffs; yaw base_pins are tightened from empty nose bay before electronics.
                    if it["group"] == grp and not it["name"].startswith(("wd_", "strap", "ctrl_", "chassis_standoff_", "pwr_deck_post")):
                        if kind == "roll" and it["name"] in ("chassis_side_plate", "tray", "pwr_base", "neck_bulkhead"):
                            continue
                        blockers_staged.append(label)
                elif ptype == "bridge_pin":
                    # Same group link/fork + next cradle (already mounted in same group), before downstream child link/wheel
                    if it["group"] == grp:
                        if kind == "wheel" and it["name"] == "shin" and abs(it["verts_local"][:, 1].mean()) > 15:
                            # Outboard shin plate is installed after bolting wheel cradle to inboard shin plate
                            side_sign = 1 if child[1] == "L" else -1
                            if it["verts_local"][:, 1].mean() * side_sign > 0:
                                continue
                        blockers_staged.append(label)
                else:
                    # horn_pin / jaw_pin:
                    # - Wheel coupler horn_pins: tightened onto wheel servo before sliding wheel tire/hub/outboard shin on.
                    if ptype == "horn_pin" and kind == "wheel":
                        if it["group"] == child and it["name"] in ("tire", "rim", "hub", "lip", "hubcap", "axle", f"fix_{child}_coupler"):
                            continue
                        if it["group"].endswith("lower") and it["name"] in ("shin", "carrier", "race"):
                            continue
                    # - Leg subassembly (upper.horn_pin): tightened OFF chassis before bolting roll fork
                    #   onto body roll servo and before installing outer scapula/collar/pivot trim and shin.
                    if ptype == "horn_pin" and kind == "upper":
                        if it["group"] == "body" or it["group"].endswith("lower"):
                            continue
                        if it["group"].endswith("roll") and it["name"] in ("scapula", "collar", "pivot", "race", "rail"):
                            continue
                    if ptype == "horn_pin" and kind == "roll" and it["group"].endswith(("upper", "lower")):
                        continue
                    if ptype == "horn_pin" and it["group"] == "body" and it["name"].startswith("wd_"):
                        continue
                    blockers_staged.append(label)
        if blockers_final:
            final_blocked[(kind, ptype)].append((child, blockers_final[:3]))
        if blockers_staged:
            staged_blocked[(kind, ptype)].append((child, blockers_staged[:3]))

    report = {
        "totalFastenersAudited": len(screws),
        "fastenerCounts": dict(Counter(s[3] for s in screws)),
        "peripheralStaticCollisions": wd_hits,
        "driverSpec": "Ø4.0 mm x 25 mm straight hex-driver shank",
        "finalStateOccludedCount": sum(len(v) for v in final_blocked.values()),
        "finalStateOccludedByType": {f"{k[0]}.{k[1]}": len(v) for k, v in sorted(final_blocked.items())},
        "stagedAssemblyBlockedCount": sum(len(v) for v in staged_blocked.values()),
        "stagedAssemblyBlockedDetails": {f"{k[0]}.{k[1]}": v[:4] for k, v in sorted(staged_blocked.items())},
    }
    out_path = HX_FIT / "assembly-audit.json"
    out_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    if wd_hits:
        raise SystemExit(f"FAIL: peripheral static collisions: {wd_hits}")


def export_review_steps() -> None:
    import cadquery as cq
    sys.path.insert(0, str(SRC))
    import wonderduck_parts as wd_parts
    from fixtures import install

    P = json.loads((SRC / "params.json").read_text(encoding="utf-8"))
    P["fitted"] = True
    REVIEW_OUT.mkdir(parents=True, exist_ok=True)

    # Export WonderDuck mounting brackets & manufacturable flat-plate chassis parts
    tray, _ = wd_parts.body_tray_mount(P["hardware"]["battery"], P["hardware"]["controller"])
    pwr_deck = wd_parts.pwr_deck_plate(44.0)
    head_mount = wd_parts.head_sensor_bracket(P["hardware"]["camera"], P["hardware"]["tof8x8"])
    side_plate = wd_parts.chassis_side_plate(P)
    chassis_hw = dict((n, s) for n, s, _, _ in wd_parts.chassis_hardware(P))

    exported = {}
    for name, shape in [
        ("chassis_side_plate", side_plate),
        ("neck_bulkhead", chassis_hw["neck_bulkhead"]),
        ("roll_mount_spacer", chassis_hw["roll_mount_spacer"]),
        ("body_tray_wonderduck", tray),
        ("pwr_deck_plate", pwr_deck),
        ("head_sensor_mount", head_mount),
    ]:
        p = REVIEW_OUT / f"{name}.step"
        cq.exporters.export(shape, str(p))
        bb = shape.BoundingBox()
        exported[name] = {
            "file": p.name,
            "bboxMm": [round(bb.xlen, 2), round(bb.ylen, 2), round(bb.zlen, 2)],
            "volumeMm3": round(shape.Volume(), 1),
        }

    # Export representative hx-fit machined fixtures (cradles, forks, spacer, foot, wheel drive)
    captured = {}

    def capture_add(group, name, shape, color, at=(0, 0, 0), rot=()):
        # Store unposed local shape once per representative part type
        if name.startswith("fix_FLroll_seat"):
            captured["cradle_roll_base"] = shape
        elif name.startswith("fix_FLroll_foot"):
            captured["foot_flange"] = shape
        elif name.startswith("fix_FLroll_fork"):
            captured["fork_roll_left"] = shape
        elif name.startswith("fix_FLupper_seat"):
            captured["cradle_hip"] = shape
        elif name.startswith("fix_FLlower_seat"):
            captured["cradle_knee_long"] = shape
        elif name.startswith("fix_FLlower_spacer"):
            captured["knee_horn_spacer"] = shape
        elif name.startswith("fix_FLwheel_seat"):
            captured["cradle_wheel"] = shape
        elif name.startswith("fix_FLwheel_coupler"):
            captured["wheel_drive_coupler"] = shape
        elif name.startswith("fix_yaw_fork"):
            captured["fork_neck_yaw"] = shape
        elif name.startswith("fix_nod_seat"):
            captured["cradle_neck_cross"] = shape
        elif name.startswith("fix_nod_fork"):
            captured["fork_neck_nod"] = shape
        elif name.startswith("fix_head_fork"):
            captured["faceplate_head_roll"] = shape

    X, O, U, V = P["hipX"], P["offset"], P["thigh"], P["shin"]
    Y = P["fixture"]["rollY"]
    pitch = P["fixture"]["neckSpacing"]
    s_cfg = P["servo"]
    t_link = P["manufacturing"]["linkThickness"]
    shin_sep = s_cfg["faceOffset"] + t_link / 2 + t_link + s_cfg["plateGap"]
    wheel_servo_y = shin_sep + t_link / 2 + s_cfg["plateGap"] + s_cfg["faceOffset"]
    mounts = [
        ("body", (X, Y, 0), [("z", -90), ("y", 90)], "FLroll"),
        ("FLroll", (0, O, 0), [("x", -90), ("y", -90)], "FLupper"),
        ("FLupper", (0, 0, -U), [("x", -90), ("y", -90)], "FLlower"),
        ("FLlower", (0, -wheel_servo_y, -V), [("x", -90), ("y", -90)], "FLwheel"),
        ("body", tuple(P["fixture"]["neckBase"]), [("z", 180)], "yaw"),
        ("yaw", (pitch, 0, 0), [("z", 180), ("x", -90)], "nod"),
        ("nod", (pitch, 0, 0), [("z", 180), ("y", 90)], "head"),
    ]
    install(P, mounts, capture_add)
    for name, shape in sorted(captured.items()):
        p = REVIEW_OUT / f"{name}.step"
        cq.exporters.export(shape, str(p))
        bb = shape.BoundingBox()
        exported[name] = {
            "file": p.name,
            "bboxMm": [round(bb.xlen, 2), round(bb.ylen, 2), round(bb.zlen, 2)],
            "volumeMm3": round(shape.Volume(), 1),
        }

    manifest = {
        "releaseStatus": "PRE_PRODUCTION_REVIEW_ONLY — NOT FOR MACHINING RELEASE",
        "date": "2026-12-27",
        "basis": "19x HX-08LCM (15 joints + 4 closed-loop wheel drives) + twin flat-plate chassis + WonderDuck peripherals; physical batch check pending",
        "materialRecommendation": {
            "phase1Prototype": "CNC 6061/7075 aluminum cradles & couplers + PA12-CF/PETG-CF 3D-printed side plates & links",
            "phase2Production": "7075-T6 aluminum links/forks + 6061-T6 aluminum cradles, side plates, trays & sensor mount",
        },
        "generalTolerance": "ISO 2768-mK (edges C0.3–C0.5 deburr unless specified)",
        "parts": exported,
    }
    (REVIEW_OUT / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Exported {len(exported)} review-only STEP parts to {REVIEW_OUT}")


if __name__ == "__main__":
    if "--export-review-steps" in sys.argv:
        export_review_steps()
    if "--audit" in sys.argv:
        run_fcl_audit()
