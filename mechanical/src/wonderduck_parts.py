"""Detailed B-rep models of verified WonderDuck peripherals and mounting brackets.

All dimensions in millimetres, derived from local WonderDuck manuals, schematics
and CAD meshes (see docs/design/hardware-measurement-gaps.md §1.4). These solids
replace coarse box placeholders in both STEP assemblies and the web viewer while
keeping exact outer envelopes and mounting-hole coordinates.
"""
from __future__ import annotations

import cadquery as cq


def _box(x: float, y: float, z: float, at=(0.0, 0.0, 0.0), fillet: float = 0.0) -> cq.Shape:
    w = cq.Workplane().box(x, y, z)
    if fillet > 0:
        w = w.edges().fillet(min(fillet, min(x, y, z) * 0.25))
    return w.val().translate(at)


def _cyl(r: float, h: float, at=(0.0, 0.0, 0.0), axis=(0, 0, 1)) -> cq.Shape:
    ax = cq.Vector(*axis).normalized()
    start = cq.Vector(*at) - ax * (h / 2)
    return cq.Solid.makeCylinder(r, h, start, ax)


def battery_parts(spec: dict) -> list[tuple[str, cq.Shape, str, tuple[float, float, float]]]:
    """WonderDuck 7.4V 2200mAh 10C 2S LiPo (65.0 x 36.0 x 18.0 mm) + XT30 exit stub."""
    sx, sy, sz = spec["size"]
    px, py, pz = spec["position"]
    # Rounded soft-pack body (inset 0.1 mm from nominal box to guarantee clean strap/tray gap)
    pack = _box(sx - 0.2, sy - 0.2, sz - 0.2, fillet=1.8)
    # Protective yellow Kapton tape band at front (+X) lead end
    kapton = _box(4.0, sy - 0.4, sz - 0.4, at=(sx / 2 - 2.3, 0, 0), fillet=0.4)
    # Recessed label plate on top face
    label = _box(38.0, 22.0, 0.2, at=(-4.0, 0, sz / 2 - 0.15))
    return [
        ("wd_battery_pack", pack, "262a30", (px, py, pz)),
        ("wd_battery_kapton", kapton, "e3a324", (px, py, pz)),
        ("wd_battery_label", label, "d6dce2", (px, py, pz)),
    ]


def controller_stack_parts(spec: dict) -> list[tuple[str, cq.Shape, str, tuple[float, float, float]]]:
    """Hiwonder RK3566 Core_Board + Wonderduck-EXP V1.0 stacked PCBs (69.5 x 35.0 x 22.0 mm).

    PCB outer size 69.5 x 35.0 x 1.6 mm; 4x Ø3.2 mm corner holes at 63.5 x 29.0 mm pitch;
    12.3 mm nylon standoffs & 40-pin GPIO header between boards; EXP top headers/audio/IMU.
    """
    sx, sy, sz = spec["size"]
    px, py, pz = spec["position"]
    hx, hy = [v / 2 for v in spec.get("mountingHolePitch", [63.5, 29.0])]
    hr = spec.get("mountingHoleDiameter", 3.2) / 2
    pcb_t = 1.6
    standoff_h = 12.3

    def drilled_pcb(z_center: float) -> cq.Shape:
        w = cq.Workplane("XY", origin=(0, 0, z_center - pcb_t / 2)).rect(sx, sy).extrude(pcb_t)
        w = w.edges("|Z").fillet(1.5)
        for sx_i in (-1, 1):
            for sy_i in (-1, 1):
                w = w.cut(cq.Solid.makeCylinder(hr, pcb_t + 2, (sx_i * hx, sy_i * hy, z_center - pcb_t / 2 - 1), (0, 0, 1)))
        return w.val()

    # Bottom of stack is pz - sz/2 (Z=-7.0), core PCB sits at +0.8 (leaving bottom SMD/SD clearance)
    z_core = -sz / 2 + pcb_t / 2
    z_exp = z_core + pcb_t + standoff_h  # +13.9 mm above core center -> top at -sz/2 + 15.5
    core_pcb = drilled_pcb(z_core)
    exp_pcb = drilled_pcb(z_exp)

    # RK3566 SoC + PMIC + USB-C + MIPI-CSI on Core_Board
    soc = _box(14.0, 14.0, 1.4, at=(-2.0, -2.0, z_core + pcb_t / 2 + 0.7), fillet=0.2)
    usbc = _box(9.0, 7.5, 3.2, at=(-sx / 2 + 4.5, 4.0, z_core + pcb_t / 2 + 1.6), fillet=0.3)
    csi = _box(22.0, 3.5, 2.5, at=(4.0, -sy / 2 + 2.5, z_core + pcb_t / 2 + 1.25))
    # 40-pin GPIO header connecting Core_Board and Wonderduck-EXP
    gpio = _box(50.8, 5.0, standoff_h - 0.2, at=(0.0, sy / 2 - 4.0, (z_core + z_exp) / 2))
    # 4x M3 nylon standoffs between PCBs
    standoffs = cq.Compound.makeCompound([
        _cyl(2.75, standoff_h - 0.2, at=(sx_i * hx, sy_i * hy, (z_core + z_exp) / 2))
        for sx_i in (-1, 1) for sy_i in (-1, 1)
    ])
    # EXP top connectors: 5x bus servo headers + 2x I2C + speaker + head IMU chip
    z_top = z_exp + pcb_t / 2
    exp_headers = cq.Compound.makeCompound([
        _box(5.7, 4.5, 5.2, at=(-22.0 + i * 7.5, -sy / 2 + 5.0, z_top + 2.6))
        for i in range(5)
    ] + [
        _box(7.0, 4.5, 5.2, at=(18.0, -sy / 2 + 5.0, z_top + 2.6)),
        _box(7.0, 4.5, 5.2, at=(26.0, -sy / 2 + 5.0, z_top + 2.6)),
        _box(12.0, 10.0, 3.8, at=(-16.0, 5.0, z_top + 1.9)),  # audio codec/inductor
    ])
    head_imu = _box(4.5, 3.0, 1.0, at=(4.0, 2.0, z_top + 0.5))

    return [
        ("wd_rk3566_pcb", core_pcb, "1d242c", (px, py, pz)),
        ("wd_rk3566_soc", soc, "3b424c", (px, py, pz)),
        ("wd_rk3566_usbc", usbc, "b8c0c8", (px, py, pz)),
        ("wd_rk3566_csi", csi, "e6e3da", (px, py, pz)),
        ("wd_ctrl_gpio40", gpio, "25282e", (px, py, pz)),
        ("wd_ctrl_standoffs", standoffs, "e8e5dc", (px, py, pz)),
        ("wd_exp_pcb", exp_pcb, "1f6b53", (px, py, pz)),
        ("wd_exp_headers", exp_headers, "e8e5dc", (px, py, pz)),
        ("wd_exp_imu", head_imu, "d97925", (px, py, pz)),
    ]


def power_board_parts(spec: dict) -> list[tuple[str, cq.Shape, str, tuple[float, float, float]]]:
    """Wonderduck-PWR V1.0 (AT32 + Back IMU + DC-DC 5V + XT30 + DC5.5x2.5 + SW1 + 9x servo bus).

    PCB body 54.4 x 50.5 x 1.6 mm; overall envelope 61.4 x 50.5 x 23.1 mm.
    Mounted flat on upper deck (Z=44) with connectors facing upward and switch/DC accessible at rear (-X).
    """
    sx, sy, sz = spec["size"]
    px, py, pz = spec["position"]
    pcb_x, pcb_y, pcb_t = 54.4, 50.5, 1.6
    # PCB near bottom of envelope (2.0 mm standoff clearance above upper deck at Z=45 -> bottom at pz - sz/2 + 2)
    z_pcb = -sz / 2 + 2.5
    pcb = cq.Workplane("XY", origin=(0, 0, z_pcb - pcb_t / 2)).rect(pcb_x, pcb_y).extrude(pcb_t).edges("|Z").fillet(1.5).val()
    z_top = z_pcb + pcb_t / 2

    # XT30UPB-M yellow battery connector (rear-left)
    xt30 = _box(10.2, 5.2, 11.5, at=(-pcb_x / 2 + 6.0, 14.0, z_top + 5.75), fillet=0.4)
    # DC5.5x2.5 charging barrel jack (rear-center, projects slightly to -X for charger access)
    dc_jack = _box(14.0, 9.0, 11.0, at=(-pcb_x / 2 + 3.5, 0.0, z_top + 5.5), fillet=0.4)
    # SW1 slide power switch (rear-right, accessible from rear/right side)
    sw1 = _box(12.5, 6.5, 8.0, at=(-pcb_x / 2 + 5.0, -14.0, z_top + 4.0), fillet=0.3)
    # 9x servo bus 3-pin headers arranged along front/side edges (J1-J9)
    servo_hdrs = cq.Compound.makeCompound([
        _box(5.7, 4.5, 5.5, at=(pcb_x / 2 - 5.0, -20.0 + i * 5.0, z_top + 2.75))
        for i in range(9)
    ])
    # Electrolytic filter capacitors & inductor (tallest components ~13 mm)
    caps = cq.Compound.makeCompound([
        _cyl(3.2, 11.0, at=(4.0, -14.0 + i * 10.0, z_top + 5.5))
        for i in range(4)
    ] + [
        _box(7.0, 7.0, 4.5, at=(-4.0, 14.0, z_top + 2.25), fillet=0.3),  # 4.7uH DC-DC inductor
    ])
    # AT32 MCU + Back SPI IMU
    mcu = _box(7.0, 7.0, 1.2, at=(6.0, 0.0, z_top + 0.6))
    imu = _box(4.5, 3.0, 1.0, at=(-6.0, -2.0, z_top + 0.5))

    return [
        ("wd_pwr_pcb", pcb, "223548", (px, py, pz)),
        ("wd_pwr_xt30", xt30, "f2b705", (px, py, pz)),
        ("wd_pwr_dcjack", dc_jack, "2b2f36", (px, py, pz)),
        ("wd_pwr_switch", sw1, "c94426", (px, py, pz)),
        ("wd_pwr_headers", servo_hdrs, "e8e5dc", (px, py, pz)),
        ("wd_pwr_caps", caps, "8c98a4", (px, py, pz)),
        ("wd_pwr_mcu", mcu, "2c3138", (px, py, pz)),
        ("wd_pwr_imu", imu, "e09b2d", (px, py, pz)),
    ]


def camera_parts(spec: dict) -> list[tuple[str, cq.Shape, str, tuple[float, float, float]]]:
    """WonderDuck IMX219 8MP camera + ~3.05 mm M12 lens (17.2 x 25.1 x 24.1 mm).

    PCB 25.0 x 24.0 x 1.5 mm with 4x Ø2.2 mm M2 holes at Y=±10.5, Z=-10.0/+4.0 mm;
    M12 holder base 18 x 18 x 6.5 mm + Ø14.0 mm lens barrel projecting +X to 17.15 mm.
    """
    sx, sy, sz = spec["size"]
    px, py, pz = spec["position"]
    pcb_t = 1.5
    x_back = -sx / 2
    # PCB centered in Y/Z, rear face at x_back
    w = cq.Workplane("YZ", origin=(x_back, 0, 0)).rect(sy, sz).extrude(pcb_t)
    for sy_i in (-1, 1):
        for hz in (-10.0, 4.0):
            w = w.cut(cq.Solid.makeCylinder(1.1, pcb_t + 2, (x_back - 1, sy_i * 10.5, hz), (1, 0, 0)))
    pcb = w.val()
    # M12 lens holder & barrel centered at Z = -2.44 mm (measured from p_head_roll_02.obj)
    lz = -2.44
    holder = _box(6.5, 18.0, 18.0, at=(x_back + pcb_t + 3.25, 0, lz), fillet=0.5)
    barrel_len = sx - pcb_t - 6.5
    barrel = _cyl(7.0, barrel_len, at=(x_back + pcb_t + 6.5 + barrel_len / 2, 0, lz), axis=(1, 0, 0))
    glass = _cyl(4.8, 0.4, at=(sx / 2 - 0.2, 0, lz), axis=(1, 0, 0))
    return [
        ("wd_camera_pcb", pcb, "1f6b53", (px, py, pz)),
        ("wd_camera_holder", holder, "252930", (px, py, pz)),
        ("wd_camera_lens", barrel, "1e2228", (px, py, pz)),
        ("wd_camera_glass", glass, "23cee9", (px, py, pz)),
    ]


def tof_parts(spec: dict) -> list[tuple[str, cq.Shape, str, tuple[float, float, float]]]:
    """ST VL53L8CX / VL53L5CX 8x8 depth ToF module (3.0 x 20.0 x 11.0 mm, holes Y=±7.16 mm)."""
    sx, sy, sz = spec["size"]
    px, py, pz = spec["position"]
    pcb_t = 1.6
    x_back = -sx / 2
    w = cq.Workplane("YZ", origin=(x_back, 0, 0)).rect(sy, sz).extrude(pcb_t)
    for sy_i in (-1, 1):
        w = w.cut(cq.Solid.makeCylinder(1.1, pcb_t + 2, (x_back - 1, sy_i * 7.16, 0.0), (1, 0, 0)))
    pcb = w.val()
    sensor = _box(sx - pcb_t, 6.4, 3.0, at=(x_back + pcb_t + (sx - pcb_t) / 2, 0, 0))
    return [
        ("wd_tof_pcb", pcb, "4a2e7a", (px, py, pz)),
        ("wd_tof_ic", sensor, "1c2026", (px, py, pz)),
    ]


def body_tray_mount(battery: dict, controller: dict) -> tuple[cq.Shape, cq.Shape]:
    """Body tray with RK3566+EXP 4x M3 mounting holes, rear battery stop lip, and insulating standoffs."""
    # Main tray 154 x 40 x 2 mm centered at (0, 0, -9)
    tray = cq.Workplane("XY", origin=(0, 0, -10)).rect(154, 40).extrude(2).edges("|Z").fillet(1.0)
    # 4x Ø3.2 mm M3 holes matching RK3566 Core_Board (63.5 x 29.0 mm pitch)
    cx, cy, _ = controller["position"]
    hx, hy = [v / 2 for v in controller.get("mountingHolePitch", [63.5, 29.0])]
    hr = controller.get("mountingHoleDiameter", 3.2) / 2
    for sx_i in (-1, 1):
        for sy_i in (-1, 1):
            tray = tray.cut(cq.Solid.makeCylinder(hr, 6, (cx + sx_i * hx, cy + sy_i * hy, -12), (0, 0, 1)))
    # Rear battery stop lip at X = -74.5 (2.5 mm behind battery rear X=-71.5 -> clean 1.0 mm gap)
    lip = _box(2.5, 36.0, 5.0, at=(-74.5, 0.0, -5.5), fillet=0.3)
    tray_solid = tray.val().fuse(lip).clean()

    # 4x M3 insulating standoffs under RK3566 (Z=-8.0 to -7.2; 0.2 mm clearance below PCB Z=-7.0)
    standoffs = cq.Compound.makeCompound([
        _cyl(2.8, 0.8, at=(cx + sx_i * hx, cy + sy_i * hy, -7.6))
        for sx_i in (-1, 1) for sy_i in (-1, 1)
    ])
    return tray_solid, standoffs


def pwr_deck_plate(deck_z: float) -> cq.Shape:
    """Upper deck plate (62 x 51 x 2 mm) for Wonderduck-PWR V1.0 with 4x perimeter M3 holes."""
    w = cq.Workplane("XY", origin=(-18, 0, deck_z - 1)).rect(62, 51).extrude(2).edges("|Z").fillet(1.5)
    # 4x M3 tie-down holes at plate corners (exact PWR PCB holes TBD on physical unit)
    for sx_i in (-1, 1):
        for sy_i in (-1, 1):
            w = w.cut(cq.Solid.makeCylinder(1.6, 6, (-18 + sx_i * 25.0, sy_i * 20.5, deck_z - 3), (0, 0, 1)))
    return w.val()


def head_sensor_bracket(camera: dict, tof: dict) -> cq.Shape:
    """CNC aluminum head sensor carrier bridging jaw plates (Y=±18.2 mm) for IMX219 + VL53L8CX.

    Bulkhead sits behind IMX219 PCB (clears X=36 crossbar in non-fit layout); twin side rails
    at Y=±15.2 mm stay outside the 25.1 mm camera and inside the jaw snout profile to support
    the forward VL53L8CX ToF mounting tab.
    """
    cam_x, _, cam_z = camera["position"]
    cam_sx = camera["size"][0]
    tof_x, _, tof_z = tof["position"]
    tof_sx = tof["size"][0]

    # Vertical camera bulkhead behind IMX219 PCB (PCB back at cam_x - cam_sx/2 = 41.4 -> bulkhead X in [39.3, 41.1])
    b_t = 1.8
    b_cx = cam_x - cam_sx / 2 - 0.3 - b_t / 2  # 40.2
    bulkhead = cq.Workplane("YZ", origin=(b_cx - b_t / 2, 0, -1.0)).rect(36.4, 23.0).extrude(b_t)
    for sy_i in (-1, 1):
        for dz in (-10.0, 4.0):
            bulkhead = bulkhead.cut(cq.Solid.makeCylinder(1.1, 6.0, (b_cx - 3.0, sy_i * 10.5, cam_z + dz), (1, 0, 0)))
    # Center MIPI-CSI FFC routing slot behind IMX219 top edge
    bulkhead = bulkhead.cut(_box(6.0, 15.0, 4.5, at=(b_cx, 0, cam_z + 7.8)))

    # Vertical ToF tab directly behind VL53L8CX PCB (PCB back at tof_x - tof_sx/2 = 63.5 -> tab X in [61.4, 63.2])
    t_cx = tof_x - tof_sx / 2 - 0.3 - b_t / 2  # 62.3
    tof_tab = cq.Workplane("YZ", origin=(t_cx - b_t / 2, 0, tof_z)).rect(32.4, 9.6).extrude(b_t)
    for sy_i in (-1, 1):
        tof_tab = tof_tab.cut(cq.Solid.makeCylinder(1.1, 6.0, (t_cx - 3.0, sy_i * 7.16, tof_z), (1, 0, 0)))

    # Twin side arms at Y=±15.2 mm (clear 25.1 mm camera Y=±12.55 and jaw inner faces Y=±18.5)
    arm_len = (t_cx + b_t / 2) - (b_cx - b_t / 2)
    arm_cx = (b_cx + t_cx) / 2
    shape = bulkhead.val().fuse(tof_tab.val())
    for sy_i in (-1, 1):
        arm = _box(arm_len, 2.2, 5.0, at=(arm_cx, sy_i * 15.1, tof_z))
        shape = shape.fuse(arm)
    return shape.clean()


def chassis_side_plate(P: dict) -> cq.Shape:
    """Manufacturable 3.0 mm flat side-frame plate (PA12-CF 3D print in Phase 1, CNC Al/CF in Phase 2).

    Replaces the conceptual intersecting cylinder beams in hx-fit with a true 2.5D plate carrying
    all M3 cross-standoff holes, body-tray mounts, hip-roll mounts, upper-deck post holes, and
    front neck-bulkhead mounts. Centered in Y at local Y=0 (placed at Y=±24.0 mm in body frame).
    """
    t = P["fixture"].get("chassisPlateThickness", 3.0)
    X = P["hipX"]  # 83.0

    # Athletic Fenrir outer profile in XZ plane
    outer = [
        (-90.0, 5.0),
        (-83.0, 14.0),
        (-44.0, 31.0),
        (-9.0, 35.0),
        (45.0, 48.0),
        (93.0, 38.0),
        (93.0, 18.0),
        (83.0, -7.0),
        (48.0, -15.5),
        (-35.0, -15.5),
        (-83.0, -7.0),
    ]
    w = cq.Workplane("XZ", origin=(0, t / 2, 0)).polyline(outer).close().extrude(t)
    w = w.edges("|Y").fillet(2.5)

    # Three weight-reduction truss windows preserving >= 7 mm perimeter flanges & >= 6 mm ribs
    windows = [
        [(-70.0, 3.0), (-49.0, 19.0), (-57.0, -4.0)],
        [(-37.0, 21.0), (-15.0, 24.0), (-26.0, -5.0), (-45.0, -5.0)],
        [(0.0, 26.0), (35.0, 36.0), (28.0, -5.0), (-10.0, -5.0)],
        [(52.0, 34.0), (77.0, 28.0), (72.0, 6.0), (45.0, 1.0)],
    ]
    for poly in windows:
        cut = cq.Workplane("XZ", origin=(0, t / 2 + 1, 0)).polyline(poly).close().extrude(t + 2)
        cut = cut.edges("|Y").fillet(2.0)
        w = w.cut(cut)

    # Mounting holes (x, z, radius):
    holes = [
        # 6x M3 cross-standoff holes (Ø3.2 mm)
        (-X, 4.0, 1.6), (-44.0, 27.0, 1.6), (45.0, 44.0, 1.6),
        (X, 4.0, 1.6), (-35.0, -11.5, 1.6), (48.0, -11.5, 1.6),
        # 2x M3 body-tray side bracket holes (Ø3.2 mm)
        (-55.0, -9.0, 1.6), (55.0, -9.0, 1.6),
        # 4x M2 hip-roll mount spacer holes (Ø2.2 mm, straddling ±X hip roll foot Z=4±7)
        (-X, 11.0, 1.1), (-X, -3.0, 1.1), (X, 11.0, 1.1), (X, -3.0, 1.1),
        # 2x M3 front neck bulkhead mounting holes (Ø3.2 mm)
        (89.0, 33.0, 1.6), (89.0, 23.0, 1.6),
    ]
    for hx, hz, hr in holes:
        w = w.cut(cq.Solid.makeCylinder(hr, t + 4, (hx, -t / 2 - 2, hz), (0, 1, 0)))

    return w.val()


def chassis_hardware(P: dict) -> list[tuple[str, cq.Shape, str, tuple[float, float, float]]]:
    """Bolted chassis standoffs, hip-roll spacers, neck bulkhead, and upper-deck posts.

    All parts mate cleanly with chassis_side_plate (Y_inner=±22.5, Y_outer=±25.5) with
    0.15 mm nominal assembly clearance so zero static FCL overlap is produced.
    """
    t = P["fixture"].get("chassisPlateThickness", 3.0)
    yc = P["fixture"].get("chassisPlateCenterY", 24.0)
    y_in = yc - t / 2  # 22.5
    y_out = yc + t / 2  # 25.5
    X = P["hipX"]  # 83.0
    roll_y = P["fixture"]["rollY"]  # 53.5
    items: list[tuple[str, cq.Shape, str, tuple[float, float, float]]] = []

    # 1. 6x M3 x 45 mm aluminum hex cross-standoffs between the two side plates (Y=-22.4..+22.4)
    standoff_coords = [(-X, 4.0), (-44.0, 27.0), (45.0, 44.0), (X, 4.0), (-35.0, -11.5), (48.0, -11.5)]
    for i, (sx, sz) in enumerate(standoff_coords):
        st = (cq.Workplane("XZ", origin=(sx, y_in - 0.1, sz))
              .polygon(6, 6.2).extrude(2 * (y_in - 0.1)))
        st = st.cut(cq.Solid.makeCylinder(1.25, 2 * y_in + 2, (sx, -y_in - 1, sz), (0, 1, 0)))
        items.append((f"chassis_standoff_{i}", st.val(), "b5c0c8", (0, 0, 0)))

    # 2. 4x CNC hip-roll mounting spacers bridging side plate outer face (Y=±25.5) to roll foot (Y=±28.5)
    # Foot sits at Y = roll_y - 25.0 = 28.5 -> spacer spans Y = 25.6..28.4 (2.8 mm thick, 0.1 mm gap each side)
    sp_len = (roll_y - 25.0) - y_out - 0.2  # 2.8 mm
    sp_y = y_out + 0.1 + sp_len / 2  # 27.0
    for f_s in (1, -1):
        for s_s in (1, -1):
            sp = cq.Workplane("XZ", origin=(f_s * X, s_s * sp_y + sp_len / 2, 4.0)).rect(16.0, 21.0).extrude(sp_len)
            sp = sp.edges("|Y").fillet(1.0)
            for dz in (-7.0, 7.0):
                sp = sp.cut(cq.Solid.makeCylinder(1.1, sp_len + 2, (f_s * X, s_s * sp_y - sp_len / 2 - 1, 4.0 + dz), (0, 1, 0)))
            items.append(("roll_mount_spacer", sp.val(), "495763", (0, 0, 0)))

    # 3. Front neck bulkhead plate bridging side plates (Y=-22.4..+22.4) to fix_yaw_foot (X=93.0, Z=36.0)
    # Bulkhead spans X in [89.0, 91.4] (2.4 mm thick, clears foot rear face X=91.5 by 0.1 mm), Z in [22.0, 44.0]
    nb = cq.Workplane("YZ", origin=(89.0, 0.0, 33.0)).rect(2 * (y_in - 0.1), 22.0).extrude(2.4)
    for sy_i in (-1, 1):
        nb = nb.cut(cq.Solid.makeCylinder(1.1, 6.0, (87.5, sy_i * 7.0, 36.0), (1, 0, 0)))
    items.append(("neck_bulkhead", nb.val(), "b5c0c8", (0, 0, 0)))

    # 4. 4x M3 vertical hex standoffs supporting pwr_deck_plate (Z=43.0) from side-plate inner tabs (Z=24.0..42.9)
    for s_s in (-1, 1):
        for px in (-35.0, -1.0):
            post = cq.Workplane("XY", origin=(px, s_s * 19.5, 24.5)).polygon(6, 5.5).extrude(18.4)
            items.append(("pwr_deck_post", post.val(), "495763", (0, 0, 0)))

    return items
