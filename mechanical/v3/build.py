"""Build Fenrir-V3 (16-DOF QDD Wheel-Legged Robot · 100% 3-Axis 2.5D CNC DFM)
- 16× official Unitree GO-M8010-6 STEP (4 roll + 4 pitch + 4 coaxial knee + 4 wheel hub)
- 580 mm Ø14×12 / Ø10×8 3K carbon-tube truss with bolted 2.5D CNC 6061 split-clamp node blocks
- Integrated 7075-T6 CNC front/rear hip bulkheads & 4 mm single-deck bolted floor plate
  (longitudinal inline: Orin Nano DevKit -> 6S LiPo -> STM32H7 -> PDB+28V Brake Dump + E-Stop)
- True Unitree Go2-style coaxial dual-motor hip (hip_pitch -> 20 mm XT30(2+2) cable-tunnel CNC housing ->
  coaxial knee motor -> zero-cantilever coplanar inboard 4-bar hex-turnbuckle linkage)
- Silky G2 single-arc 232 mm double-shear 7075 aluminum legs with 6804-2RS knee bearings
- 2-piece split CNC 7075 wheel rim + 7-inch pneumatic tire (single-sided cantilever direct drive)
- Rigid adjustable parallel turnbuckle neck + 2.5D CNC dual-side-plate head frame (Unitree L1/L2 + D435i)
"""
from __future__ import annotations

import json
import math
import shutil
import subprocess
import tempfile
from functools import lru_cache
from pathlib import Path

import cadquery as cq

SRC = Path(__file__).resolve().parent
MECH = SRC.parent
REPO = MECH.parent
VIEWER_VENDOR = MECH / "viewer" / "vendor"
OUT = MECH / "build" / "v3"
OUT.mkdir(parents=True, exist_ok=True)

P = json.loads((SRC / "params.json").read_text(encoding="utf-8"))
states = json.loads(
    subprocess.check_output(
        [str(REPO / ".venv" / "Scripts" / "node.exe"), str(SRC / "rig.js")],
        cwd=str(REPO),
    )
)

# Fenrir-V3 Industrial CNC Palette
SILVER = "d8d5cf"    # bead-blasted 7075-T6 / 6061-T6 CNC aluminum
ALU_6061 = "c9c6bf"  # 6061-T6 split-clamp nodes & floor plate
BLACK = "2a2e36"     # 3K matte carbon fiber tubes & motor stators
DARK = "1c2026"      # pneumatic tire rubber & optical housings
ORANGE = "ff7628"    # anodized signal-orange rings, 4-bar rods & lock straps
CYAN = "23cee9"      # optical lenses & LiDAR ring
PCB_GRN = "1f6b53"   # Jetson Orin Nano carrier
PCB_BLU = "234a8a"   # STM32H7 cerebellum
AMBER = "d97706"     # PDB + 28V active brake dump
RED = "dc2626"       # NC mushroom E-stop
GUNMETAL = "64748b"  # 6804-2RS bearings, fasteners & CNC hubs

parts: list[tuple[str, str, cq.Shape, str]] = []
inst_placements: list[tuple[str, str, str, list[float]]] = []


def _rot_mat(rot_list: list[tuple[str, float]], trans: tuple[float, float, float]) -> list[float]:
    m = [[1.0, 0.0, 0.0, 0.0],
         [0.0, 1.0, 0.0, 0.0],
         [0.0, 0.0, 1.0, 0.0],
         [0.0, 0.0, 0.0, 1.0]]

    def mm(a, b):
        return [[sum(a[i][k] * b[k][j] for k in range(4)) for j in range(4)] for i in range(4)]

    for axis, deg in rot_list:
        r = math.radians(deg)
        c, s = math.cos(r), math.sin(r)
        if axis == "x":
            rm = [[1, 0, 0, 0], [0, c, -s, 0], [0, s, c, 0], [0, 0, 0, 1]]
        elif axis == "y":
            rm = [[c, 0, s, 0], [0, 1, 0, 0], [-s, 0, c, 0], [0, 0, 0, 1]]
        else:
            rm = [[c, -s, 0, 0], [s, c, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]]
        m = mm(rm, m)

    tm = [[1, 0, 0, trans[0]],
          [0, 1, 0, trans[1]],
          [0, 0, 1, trans[2]],
          [0, 0, 0, 1]]
    m = mm(tm, m)
    return [round(m[i][j], 5) for i in range(4) for j in range(4)]


def add(group: str, name: str, shape: cq.Shape, color: str, at=(0.0, 0.0, 0.0), rot=()):
    for axis, deg in rot:
        shape = shape.rotate((0, 0, 0), {"x": (1, 0, 0), "y": (0, 1, 0), "z": (0, 0, 1)}[axis], deg)
    if at != (0.0, 0.0, 0.0):
        shape = shape.translate(at)
    if not shape.isValid() or shape.Volume() <= 0:
        raise ValueError(f"Invalid solid: {group}/{name}")
    parts.append((group, name, shape, color))


def box(x: float, y: float, z: float, fillet: float = 1.2) -> cq.Shape:
    w = cq.Workplane().box(x, y, z)
    if fillet > 0:
        w = w.edges().fillet(min(fillet, min(x, y, z) * 0.22))
    return w.val()


def ring(r: float, h: float, b: float = 0.0) -> cq.Shape:
    w = cq.Workplane("XY", origin=(0, 0, -h / 2)).circle(r)
    return (w.circle(b) if b > 0 else w).extrude(h).val()


def disk(g: str, n: str, r: float, h: float, color: str, at, b: float = 0.0):
    add(g, n, ring(r, h, b), color, at, [("x", -90)])


def rail(g: str, a, b, r: float, color: str, name: str = "rail"):
    v = cq.Vector(*b) - cq.Vector(*a)
    if v.Length < 1e-3:
        return
    add(g, name, cq.Solid.makeCylinder(r, v.Length, cq.Vector(*a), v.normalized()), color)


def beam(g: str, pts, r: float, color: str, name: str = "rail"):
    for u, v in zip(pts, pts[1:]):
        rail(g, u, v, r, color, name)


def pivot(g: str, x: float, y: float, z: float, r: float, s: int):
    layers = [
        (1.00, BLACK),
        (0.86, SILVER),
        (0.66, ORANGE),
        (0.50, SILVER),
        (0.32, BLACK),
    ]
    for i, (fac, col) in enumerate(layers):
        disk(g, "race", fac * r, 2.0, col, (x, y + s * i * 1.4, z))


def bolt_circle(g: str, name: str, center, axis: str, pcd: float, count: int, r_head: float, h_head: float, color=GUNMETAL, phase_deg=0.0):
    """Add real socket-head bolt heads along a PCD circle (axis in 'x', 'y', 'z')."""
    rad_p = pcd / 2.0
    cx, cy, cz = center
    rot = [("y", 90)] if axis == "x" else ([("x", -90)] if axis == "y" else [])
    head = ring(r_head, h_head)
    for j in range(count):
        a = math.radians(phase_deg + j * (360.0 / count))
        if axis == "x":
            pt = (cx, cy + rad_p * math.cos(a), cz + rad_p * math.sin(a))
        elif axis == "y":
            pt = (cx + rad_p * math.cos(a), cy, cz + rad_p * math.sin(a))
        else:
            pt = (cx + rad_p * math.cos(a), cy + rad_p * math.sin(a), cz)
        add(g, name, head, color, pt, rot)


def load_step_template(rel_path: str, shift: tuple[float, float, float], rot: list[tuple[str, float]], color_fn):
    src_path = REPO / rel_path
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td) / src_path.name
        shutil.copy2(src_path, tmp)
        shape = cq.importers.importStep(str(tmp)).val()

    submeshes = []
    for idx, solid in enumerate(shape.Solids()):
        s = solid.translate(shift)
        for axis, deg in rot:
            s = s.rotate((0, 0, 0), {"x": (1, 0, 0), "y": (0, 1, 0), "z": (0, 0, 1)}[axis], deg)
        bb = s.BoundingBox()
        col = color_fn(idx, bb)
        if col is None:
            continue
        pts, tris = s.tessellate(0.55, 0.38)
        if not tris:
            continue
        submeshes.append([
            col,
            [round(v, 2) for pt in pts for v in pt.toTuple()],
            [i for t in tris for i in t],
        ])
    return submeshes


def build_oem_templates():
    print("Tessellating official GO-M8010-6.stp ...", flush=True)

    def m8010_color(idx, bb):
        radial = max(bb.xlen, bb.ylen)
        if radial < 4.5:
            return None
        if radial >= 88.0:
            return BLACK if bb.zmax < 19.5 else "353942"
        if 50.0 <= radial <= 62.0 and bb.zmax > 19.0:
            return SILVER
        if radial <= 18.0 and bb.zmax > 18.0:
            return ORANGE
        if bb.zmin < -13.5 and radial < 30.0:
            return "eab308"  # rear XT30(2+2) connector sockets highlighted yellow!
        return "4b5563"

    go_tpl = load_step_template(
        P["motor"]["stepPath"],
        (-92.60, 188.00, -0.36),
        [("y", -90)],
        m8010_color,
    )
    return {"go_m8010": go_tpl}


# =============================================================================
# 2.5D CNC SINGLE-PART GENERATORS (REUSED BY BOTH build.py AND assembly_audit.py!)
# =============================================================================

@lru_cache(None)
def make_split_clamp_node(tube_d: float = 14.0, cross_d: float = 10.0) -> cq.Shape:
    """2.5D CNC 6061-T6 bolted split-clamp node block for carbon-tube chassis truss.
    Clamps main Ø14 tube along X + transverse Ø10 crossbar along Y via M4 pinch slit."""
    w = (
        cq.Workplane("YZ", origin=(-12.0, 0, 0))
        .rect(24.0, 26.0)
        .extrude(24.0)
        .edges("|X")
        .fillet(3.5)
    )
    # Main Ø14.1 carbon tube bore along X
    w = w.cut(cq.Solid.makeCylinder(tube_d / 2.0 + 0.05, 30.0, (-15.0, 0, 0), (1, 0, 0)))
    # Split-clamp kerf slot (2.0 mm wide) through top (+Z) for M4 pinch bolt clamping
    w = w.cut(cq.Workplane("XY").box(28.0, 2.0, 15.0).val().translate((0, 0, 7.5)))
    # M4 pinch bolt clearance hole along Y across top ears
    w = w.cut(cq.Solid.makeCylinder(2.15, 28.0, (0, -14.0, 9.8), (0, 1, 0)))
    # Transverse Ø10.1 crossbar bore along Y (inboard side)
    w = w.cut(cq.Solid.makeCylinder(cross_d / 2.0 + 0.05, 14.0, (0, -14.0, 0), (0, 1, 0)))
    return w.val()


@lru_cache(None)
def make_hip_bulkhead() -> cq.Shape:
    """2.5D CNC 7075-T6 lightweight sculpted transverse hip bulkhead (8.0 mm thick).
    Mounts left & right roll GO-M8010-6 stators (8×Ø3.3 @ PCD 92) with Ø76 rear XT30 access bore."""
    t = 8.0
    yr = P["rollY"]  # 70.0
    # Sculpted dumbbell silhouette hugging left/right Ø102 roll motor rings + central truss bridge
    left_boss = cq.Workplane("YZ", origin=(-t / 2.0, yr, 0)).circle(51.0).extrude(t)
    right_boss = cq.Workplane("YZ", origin=(-t / 2.0, -yr, 0)).circle(51.0).extrude(t)
    bridge = (
        cq.Workplane("YZ", origin=(-t / 2.0, 0, 2.0))
        .rect(2 * yr, 108.0)
        .extrude(t)
        .edges("|X")
        .fillet(8.0)
    )
    w = bridge.union(left_boss).union(right_boss)
    # Large central weight-relief & harness pass-through window
    w = w.cut(cq.Workplane("YZ", origin=(-t / 2.0 - 2.0, 0, 2.0)).rect(48.0, 74.0).extrude(t + 4.0).edges("|X").fillet(10.0))
    # Left & Right roll motor interfaces (Ø76 rear XT30 clearance bore + 8× Ø3.3 @ PCD 92)
    for s in (-1, 1):
        cy = s * yr
        w = w.cut(cq.Solid.makeCylinder(38.0, t + 4.0, (-t / 2.0 - 2.0, cy, 0), (1, 0, 0)))
        for j in range(8):
            a = math.radians(22.5 + j * 45.0)
            hy = cy + 46.0 * math.cos(a)
            hz = 46.0 * math.sin(a)
            w = w.cut(cq.Solid.makeCylinder(1.65, t + 4.0, (-t / 2.0 - 2.0, hy, hz), (1, 0, 0)))
        for rz in (-46.0, 52.0):
            w = w.cut(cq.Solid.makeCylinder(7.05, t + 4.0, (-t / 2.0 - 2.0, s * 64.0, rz), (1, 0, 0)))
    return w.val()


@lru_cache(None)
def make_main_floor_plate() -> cq.Shape:
    """2.5D CNC 6061-T6 3.0 mm lightweight main longitudinal floor deck for single-deck inline electronics."""
    t = 3.0
    w = (
        cq.Workplane("XY", origin=(-4.0, 0, -t / 2.0))
        .rect(396.0, 112.0)
        .extrude(t)
        .edges("|Z")
        .fillet(6.0)
    )
    E = P["electronics"]
    ox, _, _ = E["orinNano"]["position"]
    dx, dy = E["orinNano"]["holePattern"]
    for sx in (-0.5, 0.5):
        for sy in (-0.5, 0.5):
            w = w.cut(cq.Solid.makeCylinder(1.45, t + 4.0, (ox + sx * dx, sy * dy, -t), (0, 0, 1)))
    w = w.cut(cq.Workplane("XY", origin=(ox, 0, -t)).rect(42.0, 62.0).extrude(t * 2).edges("|Z").fillet(6.0))

    bx, _, _ = E["battery"]["position"]
    for sx in (-44.0, 44.0):
        for sy in (-41.0, 41.0):
            w = w.cut(cq.Workplane("XY", origin=(bx + sx, sy, -t)).rect(22.0, 5.0).extrude(t * 2).edges("|Z").fillet(1.8))
    w = w.cut(cq.Workplane("XY", origin=(bx, 0, -t)).rect(104.0, 46.0).extrude(t * 2).edges("|Z").fillet(8.0))

    for key in ("stm32h7", "pdbDump"):
        px, _, _ = E[key]["position"]
        hx, hy = E[key]["holePattern"]
        for sx in (-0.5, 0.5):
            for sy in (-0.5, 0.5):
                w = w.cut(cq.Solid.makeCylinder(1.65, t + 4.0, (px + sx * hx, sy * hy, -t), (0, 0, 1)))
        w = w.cut(cq.Workplane("XY", origin=(px, 0, -t)).rect(36.0, 52.0).extrude(t * 2).edges("|Z").fillet(5.0))

    for cx in (-188.0, -62.0, 62.0, 188.0):
        for sy in (-50.0, 50.0):
            w = w.cut(cq.Solid.makeCylinder(2.15, t + 4.0, (cx, sy, -t), (0, 0, 1)))
    return w.val()


@lru_cache(None)
def make_roll_output_yoke() -> cq.Shape:
    """2.5D CNC 7075-T6 roll abduction yoke (left-side canonical; mirrored for right/rear).
    Bolts to roll motor +X flange (6×M4 @ PCD 28.8) at X=-52.85 and holds hip_pitch stator
    (8×M3 @ PCD 92) at X=0, Y=+4.85 with open rear XT30(2+2) window."""
    # L-bracket machined from 7075 billet (2 simple 3-axis orthogonal setups):
    # 1) Roll flange plate in YZ plane at X = -47.0 (thickness 10 mm)
    flange = (
        cq.Workplane("YZ", origin=(-52.0, 0, 0))
        .circle(32.0)
        .extrude(10.0)
    )
    # 2) Pitch stator mount plate in XZ plane at Y = 0.0 (thickness 8 mm, spans X=-48..+50)
    plate = (
        cq.Workplane("XZ", origin=(0, 4.5, 0))
        .moveTo(-48.0, -36.0)
        .lineTo(0.0, -51.0)
        .threePointArc((51.0, 0.0), (0.0, 51.0))
        .lineTo(-48.0, 36.0)
        .close()
        .extrude(8.5)
    )
    # Gusset rib bridging roll flange to pitch plate
    rib_top = cq.Workplane("XY", origin=(-24.0, 10.0, 26.0)).box(48.0, 22.0, 7.0)
    rib_bot = cq.Workplane("XY", origin=(-24.0, 10.0, -26.0)).box(48.0, 22.0, 7.0)
    w = flange.union(plate).union(rib_top).union(rib_bot)
    # Central Ø64 rear XT30(2+2) cable window in pitch plate + 8× Ø3.3 stator holes
    w = w.cut(cq.Solid.makeCylinder(32.0, 24.0, (0, -12.0, 0), (0, 1, 0)))
    for j in range(8):
        a = math.radians(22.5 + j * 45.0)
        w = w.cut(cq.Solid.makeCylinder(1.65, 24.0, (46.0 * math.cos(a), -12.0, 46.0 * math.sin(a)), (0, 1, 0)))
    # 6× Ø4.3 output flange holes @ PCD 28.8 on roll flange
    for j in range(6):
        a = math.radians(j * 60.0)
        w = w.cut(cq.Solid.makeCylinder(2.15, 20.0, (-56.0, 14.4 * math.cos(a), 14.4 * math.sin(a)), (1, 0, 0)))
    return w.val()


@lru_cache(None)
def make_hip_dual_housing() -> cq.Shape:
    """Lightweight 2.5D CNC 7075-T6 coaxial pitch-to-knee housing with 20.0 mm clear rear XT30(2+2) wire tunnel."""
    gap = P["dualMotorRearTunnelGap"]  # 20.0 mm
    drum = (
        cq.Workplane("XZ", origin=(0, gap / 2.0, 0))
        .circle(49.5)
        .circle(40.0)
        .extrude(gap)
    )
    inboard_web = (
        cq.Workplane("XZ", origin=(0, -gap / 2.0 + 4.5, 0))
        .circle(49.5)
        .extrude(4.5)
    )
    w = drum.union(inboard_web)
    w = w.cut(cq.Solid.makeCylinder(8.0, 14.0, (0, -gap / 2.0 - 2.0, 0), (0, 1, 0)))
    for j in range(6):
        a = math.radians(j * 60.0)
        w = w.cut(cq.Solid.makeCylinder(2.15, 14.0, (14.4 * math.cos(a), -gap / 2.0 - 2.0, 14.4 * math.sin(a)), (0, 1, 0)))
        # 6× lightening ports in inboard web between pitch output PCD and stator outer rim
        a2 = math.radians(j * 60.0 + 30.0)
        w = w.cut(cq.Solid.makeCylinder(8.2, 14.0, (31.0 * math.cos(a2), -gap / 2.0 - 2.0, 31.0 * math.sin(a2)), (0, 1, 0)))
    # Dual generous radial cable-exit windows (30 mm wide × 14 mm axial) clearing GO-M8010-6 rear XT30(2+2) plugs!
    w = w.cut(cq.Workplane("XY", origin=(0, 3.0, 0)).box(110.0, 14.0, 30.0))
    for j in range(8):
        a = math.radians(22.5 + j * 45.0)
        w = w.cut(cq.Solid.makeCylinder(1.65, gap + 6.0, (46.0 * math.cos(a), -gap / 2.0 - 3.0, 46.0 * math.sin(a)), (0, 1, 0)))
    return w.val()


@lru_cache(None)
def make_wheel_stator_flange() -> cq.Shape:
    """Lightweight 2.5D CNC 7075-T6 single-sided cantilever wheel hub stator flange with Ø80 rear wire cavity."""
    base = cq.Workplane("XZ", origin=(0, 18.0, 0)).circle(49.0).circle(40.5).extrude(18.0)
    boss = cq.Workplane("XZ", origin=(0, 5.5, 0)).circle(20.0).circle(9.0).extrude(5.5)
    w = base.union(boss)
    for j in range(4):
        ang = j * 90.0 + 45.0
        rib = cq.Workplane("XY", origin=(0, 2.75, 0)).box(84.0, 5.5, 7.5).val().rotate((0, 0, 0), (0, 1, 0), ang)
        w = w.union(rib)
    for j in range(8):
        a = math.radians(22.5 + j * 45.0)
        w = w.cut(cq.Solid.makeCylinder(1.65, 24.0, (46.0 * math.cos(a), -2.0, 46.0 * math.sin(a)), (0, 1, 0)))
    return w.val()


@lru_cache(None)
def as2w_split_wheel_parts():
    """Lightweight 2-Piece Split CNC 7075-T6 Aluminum Rim (thin-wall barrel + bead lips, saves >1 kg unsprung mass!)
    + 7-inch off-road pneumatic tire (Ø178×50 mm) + anodized orange beadlock ring."""
    R = P["wheel"]["radius"]                      # 89.0
    T = P["wheel"]["tireWidth"]                   # 50.0
    r_rim_out = P["wheel"]["rimOuterDiameter"] / 2.0  # 58.0
    r_rim_in = P["wheel"]["rimInnerDiameter"] / 2.0   # 49.5
    r_mid = r_rim_in + 3.6                            # 53.1 mm thin-wall CNC barrel (3.6 mm 7075 wall!)
    pcd_split = P["wheel"]["splitBoltPCD"] / 2.0      # 53.5

    tire_body = (
        cq.Workplane("XZ", origin=(0, T / 2.0, 0))
        .circle(R - 3.2)
        .circle(r_rim_out - 1.5)
        .extrude(T)
        .edges("%CIRCLE")
        .fillet(8.5)
        .val()
    )
    treads = []
    for j in range(24):
        ang = j * (360.0 / 24.0)
        for side in (-1, 1):
            blk = cq.Solid.makeBox(
                10.5,
                T * 0.41,
                4.2,
                cq.Vector(-5.25, side * (T * 0.235) - T * 0.205, R - 4.2),
            ).rotate((0, 0, 0), (0, 1, 0), ang + side * 4.5)
            treads.append(blk)
    tread_comp = cq.Compound.makeCompound(treads)

    # 2) Inner CNC 7075 split rim half (thin-wall 3.6 mm barrel + split flange + tire bead lip)
    rim_inner = (
        cq.Workplane("XZ", origin=(0, 0.0, 0)).circle(r_mid).circle(r_rim_in).extrude(23.0)
        .union(cq.Workplane("XZ", origin=(0, -19.5, 0)).circle(r_rim_out + 1.5).circle(r_rim_in).extrude(3.5))
        .union(cq.Workplane("XZ", origin=(0, 0.0, 0)).circle(r_rim_out).circle(r_rim_in).extrude(4.5))
    )
    for j in range(6):
        a = math.radians(j * 60.0)
        rim_inner = rim_inner.cut(
            cq.Solid.makeCylinder(2.15, 28.0, (pcd_split * math.cos(a), -25.0, pcd_split * math.sin(a)), (0, 1, 0))
        )

    # 3) Outer CNC 7075 split rim half (thin-wall barrel + split flange + sculpted 6-spoke outboard face)
    rim_outer = (
        cq.Workplane("XZ", origin=(0, 23.0, 0)).circle(r_mid).circle(r_rim_in).extrude(23.0)
        .union(cq.Workplane("XZ", origin=(0, 4.5, 0)).circle(r_rim_out).circle(r_rim_in).extrude(4.5))
        .union(cq.Workplane("XZ", origin=(0, T / 2.0, 0)).circle(r_rim_out - 0.5).circle(9.0).extrude(5.0))
    )
    for j in range(6):
        ang = math.radians(j * 60.0 + 30.0)
        rim_outer = rim_outer.cut(
            cq.Solid.makeCylinder(10.8, 12.0, (37.5 * math.cos(ang), T / 2.0 + 4.0, 37.5 * math.sin(ang)), (0, -1, 0))
        )
        a0 = math.radians(j * 60.0)
        rim_outer = rim_outer.cut(
            cq.Solid.makeCylinder(2.15, 12.0, (14.4 * math.cos(a0), T / 2.0 + 4.0, 14.4 * math.sin(a0)), (0, -1, 0))
        )
        rim_outer = rim_outer.cut(
            cq.Solid.makeCylinder(2.15, 28.0, (pcd_split * math.cos(a0), -2.0, pcd_split * math.sin(a0)), (0, 1, 0))
        )

    beadlock = (
        cq.Workplane("XZ", origin=(0, T / 2.0 + 1.5, 0))
        .circle(r_rim_out + 1.4)
        .circle(r_rim_out - 5.2)
        .extrude(3.0)
        .val()
    )
    cap = (
        cq.Workplane("XZ", origin=(0, T / 2.0 + 2.8, 0))
        .circle(20.0)
        .extrude(3.5)
        .val()
    )
    return tire_body, tread_comp, rim_inner.val(), rim_outer.val(), beadlock, cap


def drill_link(work: cq.Workplane, t: float, holes):
    for x, z, r in holes:
        work = work.cut(cq.Solid.makeCylinder(r, t + 4.0, (x, -t / 2 - 2.0, z), (0, 1, 0)))
    return work.val()


def _cubic_pt(p0, p1, p2, p3, t: float):
    u = 1.0 - t
    return (
        u**3 * p0[0] + 3 * u**2 * t * p1[0] + 3 * u * t**2 * p2[0] + t**3 * p3[0],
        u**3 * p0[1] + 3 * u**2 * t * p1[1] + 3 * u * t**2 * p2[1] + t**3 * p3[1],
    )


def smooth_cnc_arm(l: float, big: float, small: float, bow: float, waist_deg: float, t: float, hole_specs):
    """Single-segment G1/G2-continuous 2.5D CNC 7075 link (zero mid-span inflection kinks)."""
    phi = math.asin(max(-0.45, min(0.45, (big - small) / l)))
    beta = math.asin(max(-0.32, min(0.32, bow / (0.27 * l))))
    w_rad = math.radians(waist_deg)

    a0_r = -phi + beta - w_rad
    a1_r = -phi - beta + w_rad
    a0_l = +phi + beta + w_rad
    a1_l = +phi - beta - w_rad

    p0_r = (big * math.cos(a0_r), big * math.sin(a0_r))
    p3_r = (small * math.cos(a1_r), -l + small * math.sin(a1_r))
    p0_l = (-big * math.cos(a0_l), -big * math.sin(a0_l))
    p3_l = (-small * math.cos(a1_l), -l - small * math.sin(a1_l))

    h = 0.36 * l
    p1_r = (p0_r[0] + h * math.sin(a0_r), p0_r[1] - h * math.cos(a0_r))
    p2_r = (p3_r[0] - h * math.sin(a1_r), p3_r[1] + h * math.cos(a1_r))
    p1_l = (p0_l[0] + h * math.sin(a0_l), p0_l[1] - h * math.cos(a0_l))
    p2_l = (p3_l[0] - h * math.sin(a1_l), p3_l[1] + h * math.cos(a1_l))

    path = (
        cq.Workplane("XZ", origin=(0, t / 2, 0))
        .moveTo(*p0_l)
        .threePointArc((0.0, big), p0_r)
        .bezier([p1_r, p2_r, p3_r], includeCurrent=True)
        .threePointArc((0.0, -l - small), p3_l)
        .bezier([p2_l, p1_l, p0_l], includeCurrent=True)
        .close()
        .extrude(t)
    )

    holes = list(hole_specs["ends"])
    for frac, r_ratio, r_cap in hole_specs["span"]:
        pr = _cubic_pt(p0_r, p1_r, p2_r, p3_r, frac)
        pl = _cubic_pt(p0_l, p1_l, p2_l, p3_l, frac)
        cx = 0.5 * (pr[0] + pl[0])
        cz = 0.5 * (pr[1] + pl[1])
        half_w = 0.5 * math.hypot(pr[0] - pl[0], pr[1] - pl[1])
        hr = min(r_cap, max(4.2, half_w * r_ratio))
        holes.append((cx, cz, hr))
    return drill_link(path, t, holes)


@lru_cache(None)
def organic_link(profile: str) -> cq.Shape:
    big, small, bow = P["profiles"][profile]
    upper = "Upper" in profile
    t = P["legThickness"]
    l = P["thigh"] if upper else P["shin"]
    if upper:
        # Hip end: Ø34 bore (clears knee motor shaft/collar), Knee end: Ø16 bearing seat (6804/6802)
        specs = {
            "ends": [(0, 0, 17.0), (0, -l, 10.0)],
            "span": [(0.34, 0.45, 11.8), (0.56, 0.44, 9.6), (0.76, 0.42, 7.2)],
        }
        return smooth_cnc_arm(l, big, small, bow, 4.8, t, specs)
    specs = {
        "ends": [(0, 0, 10.0), (0, -l, 10.0)],
        "span": [(0.33, 0.45, 7.6), (0.56, 0.45, 7.0), (0.77, 0.42, 6.0)],
    }
    return smooth_cnc_arm(l, big, small, bow, 2.0, t, specs)


@lru_cache(None)
def neck_arm_shape(length: float) -> cq.Shape:
    specs = {
        "ends": [(0, 0, 6.2), (0, -length, 6.2)],
        "span": [(0.34, 0.44, 6.2), (0.58, 0.44, 5.5), (0.79, 0.42, 4.6)],
    }
    return smooth_cnc_arm(length, 15.5, 13.0, 5.5, 2.0, 4.5, specs)


@lru_cache(None)
def make_head_side_plate() -> cq.Shape:
    """2.5D CNC 6061-T6 sleek hound-profile head side frame plate (4.5 mm thick).
    Replaces 5-axis sphere cage with 100% 3-axis flat milling:
    - Rear pivots at (414, 24) & (414, 76) bolt directly to parallel multi-link turnbuckle neck
    - Houses Unitree L1/L2 4D LiDAR (tilted -15°) in lower bay & RealSense D435i in upper bay
    - 6× M4 perimeter holes accept Ø10 anodized/black aluminum crash-guard cross-standoffs
    """
    t = 4.5
    pts = [
        (406.0, 14.0),
        (406.0, 84.0),
        (422.0, 96.0),
        (488.0, 96.0),
        (504.0, 82.0),
        (504.0, 52.0),
        (482.0, -4.0),
        (424.0, -4.0),
    ]
    w = cq.Workplane("XZ", origin=(0, t / 2.0, 0)).polyline(pts).close().extrude(t).edges("|Y").fillet(5.5)
    # Weight-reduction + side USB-C / LiDAR cable access cutouts (smooth rounded windows)
    holes = [
        (414.0, 24.0, 4.2),   # lower neck pivot bore
        (414.0, 76.0, 4.2),   # upper turnbuckle pivot bore
        (444.0, 54.0, 12.5),  # central weight-relief & cable routing port
        (478.0, 74.0, 8.5),   # D435i side USB-C access window!
        (456.0, 18.0, 11.0),  # L1/L2 side cooling & cable relief port
        # 6× M4 standoff mounting holes around perimeter
        (422.0, 88.0, 2.15),
        (486.0, 88.0, 2.15),
        (496.0, 56.0, 2.15),
        (476.0, 4.0, 2.15),
        (424.0, 4.0, 2.15),
        (414.0, 50.0, 2.15),
    ]
    return drill_link(w, t, holes)


@lru_cache(None)
def hex_sleeve(flat_dia: float, length: float) -> cq.Shape:
    return (
        cq.Workplane("XY", origin=(0, 0, -length / 2.0))
        .polygon(6, flat_dia)
        .extrude(length)
        .val()
    )


def build_scene():
    X = P["hipX"]                # 290.0
    Y_roll = P["rollY"]          # 70.0
    O = P["offset"]              # 125.0
    U = P["thigh"]               # 232.0
    V = P["shin"]                # 232.0
    T_leg = P["legThickness"]    # 4.5
    H_span = P["legHalfSpan"]    # 12.0
    Y_rail = P["chassis"]["railHalfWidth"]  # 64.0
    r_main = P["chassis"]["mainTubeOD"] / 2.0   # 7.0
    r_strut = P["chassis"]["strutTubeOD"] / 2.0 # 5.0
    crank_r = P["fourBar"]["crankRadius"]       # 38.0
    rod_off_y = P["fourBar"]["rodOffsetY"]      # -14.7 (inboard, coplanar with coaxial knee flange!)

    # =========================================================================
    # 1. 580 mm 3K CARBON-TUBE SPACE-FRAME + 2.5D CNC 6061 SPLIT-CLAMP NODES + 7075 HIP BULKHEADS
    # =========================================================================
    clamp_node = make_split_clamp_node(P["chassis"]["mainTubeOD"], P["chassis"]["strutTubeOD"])
    bulkhead = make_hip_bulkhead()

    # Front & Rear integrated 7075-T6 CNC hip bulkheads at X = ±244 (directly carrying roll motors!)
    for f in (1, -1):
        bx_bh = f * (X - 46.0)   # ±244.0 mm
        add("body", "hip_bulkhead", bulkhead, SILVER, (bx_bh, 0, 0))
        # Exposed M3 stator fastener heads on roll motor mounting circle
        for s in (-1, 1):
            bolt_circle("body", "roll_stator_bolt", (bx_bh - f * 6.5, s * Y_roll, 0), "x", 92.0, 8, 2.8, 3.0, GUNMETAL, 22.5)

    for s in (-1, 1):
        y = s * Y_rail
        # Ø14×12 3K Carbon main dorsal & ventral rails clamped cleanly into bulkheads & split-clamp nodes
        dorsal = [
            (-244.0, y, 52.0),
            (-188.0, y, 56.0),
            (-62.0, y, 60.0),
            (62.0, y, 60.0),
            (188.0, y, 60.0),
            (244.0, y, 52.0),
        ]
        beam("body", dorsal, r_main, BLACK, "carbon_dorsal_tube")

        keel = [
            (-244.0, y, -46.0),
            (-188.0, y, -52.0),
            (-62.0, y, -52.0),
            (62.0, y, -52.0),
            (188.0, y, -52.0),
            (244.0, y, -46.0),
        ]
        beam("body", keel, r_main, BLACK, "carbon_keel_tube")

        # Ø10×8 3K Carbon diagonal triangulated Warren struts
        struts = [
            ((-244.0, y, 52.0), (-188.0, y, -52.0)),
            ((-188.0, y, 56.0), (-188.0, y, -52.0)),
            ((-188.0, y, 56.0), (-62.0, y, -52.0)),
            ((-62.0, y, 60.0), (-62.0, y, -52.0)),
            ((-62.0, y, 60.0), (62.0, y, -52.0)),
            ((62.0, y, 60.0), (62.0, y, -52.0)),
            ((62.0, y, 60.0), (188.0, y, -52.0)),
            ((188.0, y, 60.0), (188.0, y, -52.0)),
            ((188.0, y, 60.0), (244.0, y, -46.0)),
        ]
        for a_pt, b_pt in struts:
            rail("body", a_pt, b_pt, r_strut, BLACK, "carbon_strut_tube")

        # Real 2.5D CNC 6061-T6 bolted Split-Clamp node blocks at every bay station!
        for nx, nz in [
            (-188.0, 56.0), (-62.0, 60.0), (62.0, 60.0), (188.0, 60.0),
            (-188.0, -52.0), (-62.0, -52.0), (62.0, -52.0), (188.0, -52.0),
        ]:
            rot_c = [("x", 180)] if nz < 0 else []
            if s < 0:
                rot_c = [("z", 180)] + rot_c
            add("body", "split_clamp_node", clamp_node, ALU_6061, (nx, y, nz), rot_c)
            # Anodized orange M4 clamp bolt accent cap on outboard face of every split-clamp node
            disk("body", "clamp_bolt_cap", 4.5, 2.5, ORANGE, (nx, y + s * 12.5, nz))

    # Transverse Ø10 aluminum cross-standoffs tying left & right split-clamp nodes
    for cx, cz in [
        (-188.0, 56.0), (-62.0, 60.0), (62.0, 60.0), (188.0, 60.0),
        (-188.0, -52.0), (-62.0, -52.0), (62.0, -52.0), (188.0, -52.0),
    ]:
        rail("body", (cx, -Y_rail, cz), (cx, Y_rail, cz), 5.0, SILVER, "cross_standoff")

    # Unified 4.0 mm 2.5D CNC 6061-T6 Main Floor Plate (with real mounting holes & Velcro battery slots!)
    add("body", "main_floor_plate", make_main_floor_plate(), ALU_6061, (0, 0, P["chassis"]["floorZ"]))
    # Twin CNC battery retention side fence rails flanking 6S LiPo (tracks params.json battery center!)
    bx_bat = P["electronics"]["battery"]["position"][0]
    for s in (-1, 1):
        add("body", "battery_fence_rail", box(156.0, 4.0, 14.0, 1.0), SILVER, (bx_bat, s * 39.0, -40.0))

    # =========================================================================
    # 2. RIGID ADJUSTABLE PARALLEL MULTI-LINK NECK + 2.5D CNC DUAL-PLATE HEAD FRAME
    # =========================================================================
    # Anchor neck cleanly onto front hip bulkhead (X = +244 mm) via twin CNC neck root clevises!
    neck_ax = 244.0
    lower_a = (neck_ax, -10.0)
    lower_b = (414.0, 24.0)
    dx_n = lower_b[0] - lower_a[0]
    dz_n = lower_b[1] - lower_a[1]
    neck_len = math.hypot(dx_n, dz_n)
    neck_rot_y = math.degrees(math.atan2(-dx_n, -dz_n))
    n_arm = neck_arm_shape(neck_len)

    upper_a_x, upper_a_z = neck_ax, 52.0
    upper_b_x, upper_b_z = 414.0, 76.0
    neck_tb_sleeve = hex_sleeve(14.5, 48.0)
    neck_tb_nut = hex_sleeve(12.2, 6.5)

    for s in (-1, 1):
        # Twin lower CNC 7075 G2-smooth parallel neck arms (double-shear at Y = ±46 mm)
        add("body", "neck_lower_arm", n_arm, SILVER, (lower_a[0], s * 46.0, lower_a[1]), [("y", neck_rot_y)])
        pivot("body", lower_a[0], s * 50.0, lower_a[1], 10.5, s)
        pivot("body", lower_b[0], s * 55.0, lower_b[1], 9.5, s)
        # Upper parallel adjustable anodized-orange turnbuckle pushrod + CNC hex sleeve + locknuts
        pa = (upper_a_x, s * 46.0, upper_a_z)
        pb = (upper_b_x, s * 46.0, upper_b_z)
        rail("body", pa, pb, 3.8, ORANGE, "neck_upper_rod")
        rv = cq.Vector(*pb) - cq.Vector(*pa)
        rl = rv.Length
        rd = rv.normalized()
        rmid = cq.Vector(*pa) + rd * (0.50 * rl)
        rnut1 = cq.Vector(*pa) + rd * (0.50 * rl - 27.5)
        rnut2 = cq.Vector(*pa) + rd * (0.50 * rl + 27.5)
        yaw_deg = math.degrees(math.atan2(rd.y, rd.x))
        pitch_deg = math.degrees(math.acos(max(-1.0, min(1.0, rd.z))))
        rod_rot = [("y", pitch_deg), ("z", yaw_deg)]
        add("body", "neck_turnbuckle_hex", neck_tb_sleeve, SILVER, rmid.toTuple(), rod_rot)
        add("body", "neck_turnbuckle_nut", neck_tb_nut, BLACK, rnut1.toTuple(), rod_rot)
        add("body", "neck_turnbuckle_nut", neck_tb_nut, BLACK, rnut2.toTuple(), rod_rot)
        disk("body", "neck_rod_eye", 9.0, 8.0, SILVER, pa, 4.2)
        disk("body", "neck_rod_pin", 4.0, 10.5, ORANGE, pa)
        disk("body", "neck_rod_eye", 9.0, 8.0, SILVER, pb, 4.2)
        disk("body", "neck_rod_pin", 4.0, 10.5, ORANGE, pb)

    for frac in (0.35, 0.72):
        sx = lower_a[0] + dx_n * frac
        sz = lower_a[1] + dz_n * frac
        rail("body", (sx, -46.0, sz), (sx, 46.0, sz), 4.5, BLACK, "neck_cross_pin")

    # 2.5D CNC 6061-T6 Dual-Side-Plate Head Frame (100% 3-axis flat milling, Y = ±52 mm)
    h_side = make_head_side_plate()
    hw_h = P["chassis"]["headFrameHalfWidth"]  # 52.0
    for s in (-1, 1):
        add("body", "head_side_plate", h_side, SILVER, (0, s * hw_h, 0))
    # 6× Ø10 aluminum crash-guard cross-standoffs tying left/right 2.5D head plates into a rigid roll-cage!
    for sx, sz, col in [
        (422.0, 88.0, BLACK),
        (486.0, 88.0, ORANGE),   # signature front upper brow crash bar
        (496.0, 56.0, BLACK),    # mid optical divider crash bar
        (476.0, 4.0, ORANGE),    # front lower chin crash bar
        (424.0, 4.0, BLACK),
        (414.0, 50.0, SILVER),
    ]:
        rail("body", (sx, -hw_h, sz), (sx, hw_h, sz), 4.8, col, "head_guard_bar")
        for s in (-1, 1):
            disk("body", "head_bar_bolt", 3.6, 2.2, GUNMETAL, (sx, s * (hw_h + 2.8), sz))

    # CNC 6061 sensor mounting shelves inside head frame (bolt directly to left/right head_side_plate)
    add("body", "head_cam_bracket", box(14.0, 99.0, 4.0, 1.0), ALU_6061, (452.0, 0, 74.0), [("y", 90)])
    add("body", "head_lidar_plate", box(66.0, 99.0, 4.5, 1.2), ALU_6061, (442.0, 0, -4.0), [("y", -15.0)])

    # =========================================================================
    # 3. EXACT-ENVELOPE SINGLE-DECK INLINE ELECTRONICS & HEAD SENSORS (L1/L2 + D435i)
    # =========================================================================
    E = P["electronics"]
    # Front bay: NVIDIA Jetson Orin Nano 8GB DevKit (on 4× 6 mm nylon standoffs)
    osx, osy, osz = E["orinNano"]["size"]
    opx, opy, opz = E["orinNano"]["position"]
    add("body", "wd_orin_pcb", box(osx, osy, 6.0, 1.2), PCB_GRN, (opx, opy, opz - 14.0))
    add("body", "wd_orin_heatsink", box(osx - 10, osy - 14, osz - 10, 2.0), "2b3038", (opx, opy, opz + 3.0))
    odx, ody = E["orinNano"]["holePattern"]
    for sx in (-0.5, 0.5):
        for sy in (-0.5, 0.5):
            add("body", "wd_orin_standoff", ring(2.8, 6.0), GUNMETAL, (opx + sx * odx, sy * ody, -44.0))

    # Center bay: 6S LiPo 22.2V 6000mAh (dead-center low CG + dual Velcro straps)
    bsx, bsy, bsz = E["battery"]["size"]
    bpx, bpy, bpz = E["battery"]["position"]
    add("body", "wd_battery_pack", box(bsx, bsy, bsz, 3.0), "262a30", (bpx, bpy, bpz))
    for sx in (-44.0, 44.0):
        add("body", "wd_battery_strap", box(12.0, bsy + 3.0, bsz + 3.0, 1.0), ORANGE, (bpx + sx, bpy, bpz))

    # Mid-rear bay: STM32H7 Cerebellum + 1kHz IMU (on 4× 6 mm brass standoffs)
    msx, msy, msz = E["stm32h7"]["size"]
    mpx, mpy, mpz = E["stm32h7"]["position"]
    add("body", "wd_stm32_pcb", box(msx, msy, 4.5, 1.0), PCB_BLU, (mpx, mpy, mpz - 7.0))
    add("body", "wd_stm32_imu", box(18.0, 18.0, 6.5, 1.0), ORANGE, (mpx, mpy, mpz - 1.0))
    mdx, mdy = E["stm32h7"]["holePattern"]
    for sx in (-0.5, 0.5):
        for sy in (-0.5, 0.5):
            add("body", "wd_stm32_standoff", ring(3.0, 6.0), AMBER, (mpx + sx * mdx, sy * mdy, -44.0))

    # Rear bay: PDB + 28.0V Active Brake Dump + Dual DC-DC
    psx, psy, psz = E["pdbDump"]["size"]
    ppx, ppy, ppz = E["pdbDump"]["position"]
    add("body", "wd_pdb_board", box(psx, psy, psz - 10.0, 1.2), AMBER, (ppx, ppy, ppz - 3.0))
    add("body", "wd_dump_resistor", box(22.0, 56.0, 12.0, 1.5), "94a3b8", (ppx - 10.0, ppy, ppz + 10.0))
    # Rear top-bridge 22 mm NC mushroom E-Stop mounted on CNC top bridge plate
    esx, esy, esz = E["estop"]["position"]
    add("body", "estop_bridge_plate", box(36.0, 128.0, 4.0, 1.2), ALU_6061, (esx, 0, 58.0))
    add("body", "wd_estop_base", ring(12.0, 10.0), "eab308", (esx, esy, esz))
    add("body", "wd_estop_cap", ring(18.0, 12.0), RED, (esx, esy, esz + 10.0))

    # Head Lower Bay: Unitree L1 / L2 4D Wide-Angle LiDAR (Ø75×65 mm, tilted -15° forward-down)
    ld_d, ld_h = E["lidar"]["diameter"], E["lidar"]["height"]
    lpx, lpy, lpz = E["lidar"]["position"]
    ld_tilt = E["lidar"]["tiltDeg"]
    # L1/L2 base faces down-rear along tilted Z axis; optical dome faces forward-up/out!
    add("body", "wd_lidar_base", ring(ld_d / 2.0, ld_h * 0.48), DARK, (lpx - 3.0, lpy, lpz - 12.0), [("y", -ld_tilt)])
    add("body", "wd_lidar_ring", ring(ld_d / 2.0 + 0.5, 4.0, ld_d / 2.0 - 3.0), CYAN, (lpx + 1.0, lpy, lpz + 4.0), [("y", -ld_tilt)])
    dome_r = ld_d / 2.0 - 1.0
    dome = cq.Solid.makeSphere(dome_r)
    dome = dome.intersect(cq.Workplane().box(ld_d, ld_d, ld_d).val().translate((0, 0, ld_d / 2.0)))
    add("body", "wd_lidar_dome", dome, "18222d", (lpx + 1.0, lpy, lpz + 4.0), [("y", -ld_tilt)])

    # Head Upper Bay: Intel RealSense D435i Depth Camera (25×90×25 mm) + Twin LED Headlamps
    csx, csy, csz = E["camera"]["size"]
    cpx, cpy, cpz = E["camera"]["position"]
    add("body", "wd_d435i_body", box(csx, csy, csz, 3.5), "c8cdd4", (cpx, cpy, cpz))
    add("body", "wd_d435i_glass", box(2.5, csy - 8.0, csz - 7.0, 1.0), DARK, (cpx + csx / 2.0, cpy, cpz))
    for ly in (-28.0, -8.0, 12.0, 30.0):
        add("body", "wd_d435i_lens", ring(4.0, 2.0), CYAN, (cpx + csx / 2.0 + 1.2, ly, cpz), [("y", 90)])
    for ly in (-32.0, 32.0):
        add("body", "wd_led_light", box(4.0, 18.0, 5.0, 0.8), "e0f2fe", (498.0, ly, 56.0))
    fov_len = E["camera"]["rangeMm"]
    fov_r = fov_len * math.tan(math.radians(E["camera"]["fovDeg"]) / 2) * 0.42
    add("body", "camera_fov", cq.Solid.makeCone(0, fov_r, fov_len, cq.Vector(0, 0, 0), cq.Vector(1, 0, 0)), CYAN, (cpx + csx / 2.0, 0, cpz))

    # =========================================================================
    # 4. 4× 16-DOF LEGS: TRUE COAXIAL DUAL-MOTOR HIP + 20 mm WIRE TUNNEL + SPLIT CNC RIM
    # =========================================================================
    front_u = organic_link("frontUpper")
    rear_u = organic_link("rearUpper")
    front_s = organic_link("frontShin")
    rear_s = organic_link("rearShin")
    yoke_base = make_roll_output_yoke()
    dual_housing = make_hip_dual_housing()
    w_flange = make_wheel_stator_flange()
    w_tire, w_tread, w_rim_in, w_rim_out, w_bead, w_cap = as2w_split_wheel_parts()
    tb_sleeve = hex_sleeve(16.0, 48.0)
    tb_nut = hex_sleeve(13.8, 7.0)
    knee_brg = ring(16.0, 7.0, 10.0)  # 6804-2RS deep-groove ball bearing (Ø32×Ø20×7)

    for f in (1, -1):
        for s in (1, -1):
            n = ("F" if f > 0 else "H") + ("L" if s > 0 else "R")
            g_roll = n + "roll"
            g_up = n + "upper"
            g_lo = n + "lower"
            g_wh = n + "wheel"
            g_cr = n + "crank"
            g_rd = n + "rod"

            # 4.1 Hip Roll GO-M8010-6 mounted directly onto hip_bulkhead (X = ±244)!
            # Motor rear cover at X = f*(244 - 6 - 42.3) -> motor center at X = f*216.85 (output flange at X = f*238.0!)
            roll_motor_x = f * (X - 73.15)
            roll_rot = [("y", 90 if f > 0 else -90)]
            inst_placements.append(("body", "go_m8010", f"{n}roll_motor", _rot_mat(roll_rot, (roll_motor_x, s * Y_roll, 0))))

            # 4.2 Roll-group CNC 7075 Abduction Yoke + Hip Pitch GO-M8010-6 (fixed to roll!)
            yoke_rot = []
            if f < 0:
                yoke_rot.append(("z", 180))
            if (s < 0 and f > 0) or (s > 0 and f < 0):
                yoke_rot.append(("x", 180))
            add(g_roll, "roll_output_yoke", yoke_base, SILVER, (0, 0, 0), yoke_rot)

            # Hip Pitch motor sits at Y_roll = s * 24.0 (spans [2.85, 45.15]); rear XT30(2+2) clears bulkhead by 5+ mm!
            y_pitch_m = s * 24.0
            pitch_rot = [("x", -90 if s > 0 else 90)]
            inst_placements.append((g_roll, "go_m8010", f"{n}pitch_motor", _rot_mat(pitch_rot, (0, y_pitch_m, 0))))
            bolt_circle(g_roll, "pitch_stator_bolt", (0, s * 2.5, 0), "y", 92.0, 8, 2.8, 3.0, GUNMETAL, 22.5)

            # 4.3 True Unitree Go2 Coaxial Hip-to-Knee CNC 7075 Housing (in UPPER group, driven by hip_pitch!)
            # Spans Y_roll = s * [45.5, 65.5] -> in upper frame (origin at Y_roll = s * 125.0): Y_upper = s * [-79.5, -59.5], center = s * -69.5!
            y_housing_up = s * (55.5 - O)   # s * -69.5 mm
            h_rot = [("z", 180)] if s < 0 else []
            add(g_up, "hip_dual_housing", dual_housing, SILVER, (0, y_housing_up, 0), h_rot)

            # Coaxial Knee GO-M8010-6 motor bolted to outboard face of hip_dual_housing!
            # Rear XT30(2+2) sits safely inside the 20 mm hollowed wire tunnel; +Y output flange at Y_roll = s * 107.8 (Y_upper = s * -17.2)!
            y_knee_up = s * (86.65 - O)     # s * -38.35 mm
            inst_placements.append((g_up, "go_m8010", f"{n}knee_motor", _rot_mat(pitch_rot, (0, y_knee_up, 0))))

            # Two stiff machined CNC 7075 thigh-root tie bridges linking hip_dual_housing outboard rim
            # cleanly around the knee motor perimeter into the inner thigh plate!
            for tz in (-49.0, 49.0):
                rail(g_up, (0, s * (56.0 - O), tz), (0, s * (-H_span - T_leg / 2.0), tz * 0.68), 6.2, SILVER, "thigh_root_bridge")

            # 4.4 Double-shear G2-smooth CNC 7075 THIGH plates + outer bearing cap + 6804-2RS knee bearings
            u_shape = front_u if f > 0 else rear_u
            for k in (-1, 1):
                add(g_up, "thigh_plate", u_shape, SILVER, (0, k * H_span, 0))
            for sz_t, sx_t in [(-58, f * 9), (-148, f * 11)]:
                rail(g_up, (sx_t, -H_span, sz_t), (sx_t, H_span, sz_t), 4.8, BLACK, "thigh_pin")
            # Real 6804-2RS bearings seated in thigh knee bosses + outer concentric CNC caps
            for k in (-1, 1):
                add(g_up, "knee_bearing_6804", knee_brg, GUNMETAL, (0, k * H_span, -U), [("x", -90)])
            y_cap_out = s * (H_span + T_leg / 2.0 + 2.5)
            disk(g_up, "hip_outer_collar", 36.0, 4.5, ORANGE, (0, y_cap_out, 0), 27.0)
            pivot(g_up, 0, y_cap_out + s * 3.5, 0, 24.0, s)
            pivot(g_up, 0, s * (H_span + T_leg / 2.0 + 1.5), -U, 18.0, s)

            # 4.5 Double-shear G2-smooth CNC 7075 SHIN plates (lower group)
            s_shape = front_s if f > 0 else rear_s
            shin_span = H_span - T_leg - 1.2
            for k in (-1, 1):
                add(g_lo, "shin_plate", s_shape, SILVER, (0, k * shin_span, 0))
            for sz_s, sx_s in [(-75, -f * 7), (-155, -f * 6)]:
                rail(g_lo, (sx_s, -shin_span, sz_s), (sx_s, shin_span, sz_s), 4.2, BLACK, "shin_pin")

            # 4.6 ZERO-CANTILEVER COPLANAR INBOARD 4-BAR KNEE LINKAGE (bolted DIRECTLY to coaxial knee motor flange!)
            y_rod = s * rod_off_y   # s * -14.7 mm -> sits cleanly at Y_roll = s * 110.3 (right on knee flange 107.8!)
            z_pin = f * crank_r
            add(g_cr, "knee_crank", box(15.0, 5.2, crank_r + 14.0, 1.8), ORANGE, (0, y_rod, z_pin / 2.0))
            disk(g_cr, "knee_crank_flange", 26.0, 4.8, ORANGE, (0, y_rod, 0), 10.0)
            bolt_circle(g_cr, "crank_flange_bolt", (0, y_rod + s * 2.4, 0), "y", 28.8, 6, 3.0, 2.6, GUNMETAL)
            disk(g_cr, "crank_rodend", 10.0, 9.0, SILVER, (0, y_rod, z_pin), 4.5)  # SI6T/K rod-end
            disk(g_cr, "crank_pin", 4.2, 11.5, ORANGE, (0, y_rod, z_pin))

            # Coplanar shin rocker bolted onto inner shin root at exact same Y plane (y_rod)!
            add(g_lo, "shin_rocker", box(15.0, 5.2, crank_r + 14.0, 1.8), ORANGE, (0, y_rod, z_pin / 2.0))
            rail(g_lo, (0, y_rod, 0), (0, -s * shin_span, 0), 8.5, SILVER, "knee_axle_shaft")
            disk(g_lo, "rocker_rodend", 10.0, 9.0, SILVER, (0, y_rod, z_pin), 4.5)
            disk(g_lo, "rocker_pin", 4.2, 11.5, ORANGE, (0, y_rod, z_pin))

            # Anodized orange pushrod + CNC silver hexagonal turnbuckle + black locknuts
            rail(g_rd, (0, y_rod, 0), (0, y_rod, -U), P["fourBar"]["rodDiameter"] / 2.0, ORANGE, "fourbar_rod")
            add(g_rd, "turnbuckle_hex", tb_sleeve, SILVER, (0, y_rod, -U * 0.50))
            add(g_rd, "turnbuckle_nut", tb_nut, BLACK, (0, y_rod, -U * 0.50 + 28.0))
            add(g_rd, "turnbuckle_nut", tb_nut, BLACK, (0, y_rod, -U * 0.50 - 28.0))

            # 4.7 Single-Sided Cantilever CNC 7075 Wheel Stator Flange + Embedded GO-M8010-6 + 2-Piece Split CNC Rim
            y_wm_rear = P["wheelCenterYOffset"] - 22.5  # 31.5 mm from shin centerline
            wf_rot = [("z", 180)] if s < 0 else []
            add(g_lo, "wheel_stator_flange", w_flange, SILVER, (0, s * (y_wm_rear - 18.0), -V), wf_rot)
            y_wm = s * (y_wm_rear + 21.15)  # 52.65 mm (output flange at 73.8 -> bolts directly into outer rim face at 79.0!)
            inst_placements.append((g_lo, "go_m8010", f"{n}wheel_motor", _rot_mat(pitch_rot, (0, y_wm, -V))))

            # Rotating 7-inch pneumatic wheel + 2-piece split CNC 7075 aluminum rim
            wh_rot = [("z", 180)] if s < 0 else []
            add(g_wh, "as2w_tire", w_tire, DARK, (0, 0, 0), wh_rot)
            add(g_wh, "tread", w_tread, "252930", (0, 0, 0), wh_rot)
            add(g_wh, "rim_inner_half", w_rim_in, GUNMETAL, (0, 0, 0), wh_rot)
            add(g_wh, "rim_outer_half", w_rim_out, SILVER, (0, 0, 0), wh_rot)
            add(g_wh, "rim_beadlock_ring", w_bead, ORANGE, (0, 0, 0), wh_rot)
            add(g_wh, "as2w_hubcap", w_cap, BLACK, (0, 0, 0), wh_rot)
            disk(g_wh, "as2w_hub_ring", 16.0, 2.5, ORANGE, (0, s * (P["wheel"]["tireWidth"] / 2.0 + 4.2), 0), 11.0)
            bolt_circle(g_wh, "rim_split_bolt", (0, s * (P["wheel"]["tireWidth"] / 2.0 + 1.8), 0), "y", P["wheel"]["splitBoltPCD"], 6, 3.2, 2.5, GUNMETAL)


def export_viewer():
    parts.clear()
    inst_placements.clear()
    oem_templates = build_oem_templates()
    build_scene()

    print(f"Tessellating {len(parts)} 2.5D CNC & hardware solids ...", flush=True)
    meshes = []
    for g, n, obj, c in parts:
        if n in ("thigh_plate", "shin_plate", "neck_lower_arm", "head_side_plate"):
            tol_l, tol_a = (0.08, 0.11)
        elif n in ("hip_bulkhead", "hip_dual_housing", "roll_output_yoke", "rim_outer_half", "rim_inner_half"):
            tol_l, tol_a = (0.16, 0.22)
        else:
            tol_l, tol_a = (0.26, 0.30)
        pts, tris = obj.tessellate(tol_l, tol_a)
        meshes.append([
            g, n, c,
            [round(v, 2) for pt in pts for v in pt.toTuple()],
            [i for t in tris for i in t],
        ])

    for g, tpl_key, inst_name, mat in inst_placements:
        meshes.append([g, inst_name, "", tpl_key, mat, True])

    P_out = dict(P)
    P_out["templates"] = oem_templates

    html = (SRC / "viewer.tpl").read_text(encoding="utf-8")
    replacements = {
        "LIB": (VIEWER_VENDOR / "three.min.js").read_text(encoding="utf-8"),
        "RIG": (SRC / "rig.js").read_text(encoding="utf-8"),
        "DATA": json.dumps(meshes, separators=(",", ":")),
        "PARAM": json.dumps(P_out, separators=(",", ":")),
        "HUB": "../index.html",
    }
    for k, v in replacements.items():
        html = html.replace("@@" + k + "@@", v)

    out_html = OUT / "index.html"
    out_html.write_text(html, encoding="utf-8")
    (OUT / "poses.json").write_text(json.dumps(states, indent=2), encoding="utf-8")
    print(f"Built {out_html} ({out_html.stat().st_size / (1024*1024):.2f} MB)", flush=True)


if __name__ == "__main__":
    export_viewer()
