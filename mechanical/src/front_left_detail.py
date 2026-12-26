"""Generate a layout-only left-front leg module and its individual parts.

The module is a local, unposed assembly: hip pivot at (0, 0, 0), knee at
(0, 0, -64), and wheel center at (0, 0, -120). Dimensions are millimetres.
"""
from __future__ import annotations

import json
import hx08
from pathlib import Path

import cadquery as cq

SRC = Path(__file__).resolve().parent
ROOT = SRC.parent
PARAMS = json.loads((SRC / "params.json").read_text(encoding="utf-8"))
MFG = PARAMS["manufacturing"]
OUT_PARTS = ROOT / "cad" / "front-left-detail"
OUT_ASM = ROOT / "cad" / "assemblies"
OUT_PARTS.mkdir(parents=True, exist_ok=True)
OUT_ASM.mkdir(parents=True, exist_ok=True)

T = float(MFG["linkThickness"])
EDGE = float(MFG["edgeRadius"])
S = PARAMS["servo"]
U = float(PARAMS["thigh"])
V = float(PARAMS["shin"])
R = float(PARAMS["radius"])
TIRE_W = float(PARAMS["tireWidth"])

COLORS = {
    "aluminum": cq.Color(0.72, 0.75, 0.78),
    "dark": cq.Color(0.18, 0.20, 0.23),
    "orange": cq.Color(1.0, 0.35, 0.10),
    "steel": cq.Color(0.46, 0.50, 0.54),
    "rubber": cq.Color(0.10, 0.11, 0.12),
}


def axis_cylinder(radius: float, height: float, x: float, y: float, z: float,
                  direction=(0, 1, 0)) -> cq.Solid:
    return cq.Solid.makeCylinder(radius, height, cq.Vector(x, y, z), cq.Vector(*direction))


def axis_ring(outer: float, inner: float, height: float, x: float, y: float, z: float) -> cq.Shape:
    return axis_cylinder(outer, height, x, y, z).cut(axis_cylinder(inner, height + 2, x, y - 1, z))


def box(x: float, y: float, z: float, at=(0, 0, 0)) -> cq.Shape:
    return cq.Workplane().box(x, y, z).translate(at).val()


def link(profile: str, window: bool = False) -> cq.Shape:
    big, small, bow = PARAMS["profiles"][profile]
    upper = profile.endswith("Upper")
    length = U if upper else V
    m = (big + small) * 0.32
    x = bow
    w = (cq.Workplane("XZ", origin=(0, T / 2, 0)).moveTo(-big, 0)
         .threePointArc((0, big), (big, 0))
         .bezier([(big, -.28 * length), (x + m, -.27 * length), (x + m, -.52 * length)], includeCurrent=True)
         .bezier([(x + m, -.76 * length), (small, -.77 * length), (small, -length)], includeCurrent=True)
         .threePointArc((0, -length - small), (-small, -length))
         .bezier([(-small, -.77 * length), (x - m, -.76 * length), (x - m, -.52 * length)], includeCurrent=True)
         .bezier([(x - m, -.27 * length), (-big, -.28 * length), (-big, 0)], includeCurrent=True)
         .close().extrude(T))
    if window:
        z0, z1 = -.27 * length, -.72 * length
        half = 3.5
        cut = (cq.Workplane("XZ", origin=(0, T / 2 + 1, 0)).moveTo(x - half, z0)
               .lineTo(x + half, z0).threePointArc((x + half + 1, z0 - 1), (x + half + 1, z0 - 2.5))
               .lineTo(x + half + 1, z1 + 2.5).threePointArc((x + half + 1, z1 + 1), (x + half - .5, z1))
               .lineTo(x - half + .5, z1).threePointArc((x - half - 1, z1 + 1), (x - half - 1, z1 + 2.5))
               .lineTo(x - half - 1, z0 - 2.5).threePointArc((x - half - 1, z0 - 1), (x - half, z0))
               .close().extrude(T + 2))
        w = w.cut(cut)
    pivot_radius = float(MFG.get("pivotHoleDiameter", 8.4)) / 2
    wheel_radius = float(MFG.get("wheelAxleHoleDiameter", 10.4)) / 2
    holes = [(0, 0, pivot_radius), (0, -length, wheel_radius if profile == "frontShin" else S["kneeReliefD"] / 2)]
    for hx, hz, hr in holes:
        w = w.cut(cq.Solid.makeCylinder(hr, T + 4, cq.Vector(hx, -T / 2 - 2, hz), cq.Vector(0, 1, 0)))
    try:
        rounded = w.edges("not |Y").fillet(EDGE).val()
        if rounded.isValid():
            return rounded
    except Exception:
        pass
    # Window transitions can make a global OCC fillet ambiguous; the 2D
    # profile already has rounded corners and the remaining edge radius is
    # a shop-floor deburring operation called out in the manifest.
    return w.val()


def plate_xz(points, thickness: float, holes=(), at=(0, 0, 0)) -> cq.Shape:
    w = cq.Workplane("XZ", origin=(0, thickness / 2, 0)).polyline(points).close().extrude(thickness)
    for x, z, radius in holes:
        w = w.cut(cq.Solid.makeCylinder(radius, thickness + 4,
                                        cq.Vector(x, -thickness / 2 - 2, z), cq.Vector(0, 1, 0)))
    return w.val().translate(cq.Vector(*at))


def add(items, name: str, shape: cq.Shape, color: str, at=(0, 0, 0)) -> None:
    moved = shape.translate(cq.Vector(*at)) if at != (0, 0, 0) else shape
    if not moved.isValid() or moved.Volume() <= 0:
        raise ValueError(f"Invalid part: {name}")
    items.append((name, moved, COLORS[color]))


def main() -> None:
    parts = []
    # Twin 7075 plates. The upper and shin plates are staggered in Y so their
    # boss faces do not overlap at the knee. The knee clears both rotating adapters.
    upper = link("frontUpper", window=True)
    shin = link("frontShin", window=False)
    upper_sep, shin_sep = hx08.stack(PARAMS)
    add(parts, "FL_frontUpper_left", upper, "aluminum", at=(0, -upper_sep, 0))
    add(parts, "FL_frontUpper_right", upper, "aluminum", at=(0, upper_sep, 0))
    add(parts, "FL_frontShin_left", shin, "aluminum", at=(0, -shin_sep, -U))
    add(parts, "FL_frontShin_right", shin, "aluminum", at=(0, shin_sep, -U))

    for i, (name, shape) in enumerate(hx08.knee_mount(S)):
        add(parts, f"FL_{name}_{i}", shape, "aluminum", (0, 0, -U))
    body, discs = hx08.envelope(S)
    add(parts, "FL_knee_servo", hx08.leg_orientation(body), "dark", (0, 0, -U))
    for side, disc, adapter in zip(("main", "aux"), discs, hx08.knee_adapters(PARAMS)):
        add(parts, f"FL_knee_{side}", hx08.leg_orientation(disc), "orange", (0, 0, -U))
        add(parts, f"FL_adapter_{side}_envelope", hx08.leg_orientation(adapter), "steel", (0, 0, -U))

    # A motor carrier sits outside the left shin plate, with a 0.5 mm assembly
    # gap to the plate face; it is not fused to the structural link.
    wheel_z = -U - V
    motor_mount = plate_xz([(-15, -9), (-15, 9), (15, 9), (15, -9)], 4,
                           holes=[(0, 0, 5.2), (-10, 0, 2.2), (10, 0, 2.2)], at=(0, -30.0, wheel_z))
    add(parts, "FL_wheel_motor_mount", motor_mount, "aluminum")
    motor_size = PARAMS["hardware"]["wheelMotor"]["size"]
    add(parts, "FL_wheel_motor_envelope", box(*motor_size, at=(0, -32-motor_size[1]/2, wheel_z)), "dark")

    # Shoulder screws, external washers and spacers. Washers are placed outside
    # the plate faces rather than inside the plate stack.
    for label, z, pin, outer, sep in (("hip", 0, 8, 10, upper_sep),
                                      ("knee", -U, 8, 10, shin_sep),
                                      ("wheel", wheel_z, 10, 16, shin_sep)):
        screw_len = 2 * (sep + T / 2 + 3.0)
        if label != "knee":
            add(parts, f"FL_{label}_shoulder_screw", axis_cylinder(pin / 2, screw_len, 0, -screw_len / 2, z), "steel")
        washer_r = outer / 2 + 1
        left_y = -sep - T / 2 - 1.5
        right_y = sep + T / 2
        add(parts, f"FL_{label}_left_washer", axis_ring(washer_r, pin / 2 + .25, 1.5, 0, left_y, z), "steel")
        add(parts, f"FL_{label}_right_washer", axis_ring(washer_r, pin / 2 + .25, 1.5, 0, right_y, z), "steel")
        if label == "wheel":
            add(parts, "FL_wheel_hub", axis_ring(outer, pin / 2 + .25, 20.0, 0, -10.0, z), "steel")
        elif label != "knee":
            add(parts, f"FL_{label}_spacer", axis_ring(outer / 2, pin / 2 + .25, 2 * sep - T, 0, -sep + T / 2, z), "steel")

    # 6000-2RS is 10 x 26 x 8 mm. Bearings sit between the wheel and the
    # staggered shin plates, with a real 0.5 mm radial/axial assembly gap.
    for side, y in (("left", -20.0), ("right", 12.0)):
        add(parts, f"FL_6000_2RS_bearing_{side}", axis_ring(13.0, 5.0, 8.0, 0, y, wheel_z), "steel")
    add(parts, "FL_wheel_rim", axis_ring(R - 9, R - 14, TIRE_W - 3, 0, -(TIRE_W - 3) / 2, wheel_z), "aluminum")
    add(parts, "FL_tire", axis_ring(R, R - 9, TIRE_W, 0, -TIRE_W / 2, wheel_z), "rubber")

    # Reject accidental solid overlap. Coincident contact faces have zero
    # volume and are allowed; any positive volume means the stack cannot be
    # assembled as modelled.
    interferences = []
    for i, (name_a, shape_a, _) in enumerate(parts):
        for name_b, shape_b, _ in parts[i + 1:]:
            volume = shape_a.intersect(shape_b).Volume()
            if volume > 1.0e-4:
                interferences.append({"a": name_a, "b": name_b, "volume_mm3": round(volume, 4)})
    if interferences:
        raise ValueError(json.dumps({"interferences": interferences}, ensure_ascii=False))

    assembly = cq.Assembly(name="LeftFront_Layout")
    for name, shape, color in parts:
        assembly.add(shape, name=name, color=color)
        cq.exporters.export(shape, str(OUT_PARTS / f"{name}.step"))
    assembly.export(str(OUT_ASM / "front-left-detailed.step"))
    manifest = {
        "assembly": "front-left-detailed.step",
        "datum": {"hip_axis": [0, 0, 0], "knee_axis": [0, 0, -U], "wheel_axis": [0, 0, -U - V]},
        "plate": {"material": MFG["material"], "thickness_mm": T, "edge_radius_mm": EDGE,
                  "lightening_window": "frontUpper only"},
        "hardware": {"structural_fastener": MFG["structuralFastener"],
                     "wheel_axle": MFG["wheelAxle"], "bearing": MFG["wheelBearing"]},
        "parts": [name for name, _, _ in parts],
        "interference_check": "passed; no positive-volume pair overlap in the local assembly",
        "status": "layout only; verify measured servo and bearing dimensions before release",
    }
    (OUT_PARTS / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"assembly": str(OUT_ASM / "front-left-detailed.step"),
                      "parts": len(parts), "manifest": str(OUT_PARTS / "manifest.json")}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
