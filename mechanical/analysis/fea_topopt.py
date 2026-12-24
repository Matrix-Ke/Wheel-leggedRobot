"""二维平面应力 FEA + SIMP 拓扑优化，用于左前腿 frontUpper 预研。

该脚本不替代整机 3D 接触、疲劳、模态和紧固件分析。单位：N、mm、MPa。
运行：python3 mechanical/analysis/fea_topopt.py
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.sparse import coo_matrix, csc_matrix
from scipy.sparse.linalg import spsolve

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent / "output"
OUT.mkdir(exist_ok=True)

# frontUpper 的可制造基线：7075-T6 铝板，3 mm，孔径留有铰接衬套余量。
E = 71_700.0  # MPa
NU = 0.33
THICKNESS = 3.0
YIELD = 503.0
SAFETY_FACTOR = 2.0
ALLOWABLE = YIELD / SAFETY_FACTOR
BIG_R = 19.0
SMALL_R = 11.0
LENGTH = 64.0
HOLE_TOP = 4.2
HOLE_BOTTOM = 4.2

# 1 mm 网格，既能显示载荷路径，也便于把结果转换成水切/铣削轮廓。
DX = DY = 1.0
NX, NY = 48, 96
# 网格覆盖完整轮廓：顶部圆 boss 到 z=+19，底部圆 boss 到 z=-74。
X0, Y0 = -24.0, -76.0
RMIN = 2.5
PENAL = 3.0
VOLFRAC = 0.48
MOVE = 0.20
ITERATIONS = 160


def strain_matrix(xi: float, eta: float) -> np.ndarray:
    """返回规则 Q4 单元在自然坐标点处的 B 矩阵。"""
    dndxi = 0.25 * np.array([-(1 - eta), (1 - eta), (1 + eta), -(1 + eta)])
    dndeta = 0.25 * np.array([-(1 - xi), -(1 + xi), (1 + xi), (1 - xi)])
    # 节点顺序：左下、右下、右上、左上；正交网格的 Jacobian 直接取半单元尺寸。
    J = np.diag([DX / 2.0, DY / 2.0])
    grads = np.linalg.inv(J) @ np.vstack((dndxi, dndeta))
    B = np.zeros((3, 8))
    for n in range(4):
        gx, gy = grads[:, n]
        B[:, 2 * n:2 * n + 2] = ((gx, 0.0), (0.0, gy), (gy, gx))
    return B


def q4_stiffness() -> tuple[np.ndarray, np.ndarray]:
    """返回 Q4 单元刚度和真实单元中心应变矩阵。"""
    D = E / (1.0 - NU**2) * np.array(
        [[1.0, NU, 0.0], [NU, 1.0, 0.0], [0.0, 0.0, (1.0 - NU) / 2.0]]
    )
    ke = np.zeros((8, 8))
    gauss = (-1.0 / math.sqrt(3.0), 1.0 / math.sqrt(3.0))
    for xi in gauss:
        for eta in gauss:
            B = strain_matrix(xi, eta)
            ke += B.T @ D @ B * DX * DY / 4.0 * THICKNESS
    return ke, strain_matrix(0.0, 0.0)


def mesh() -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """建立网格、材料区域和节点坐标。"""
    xs = X0 + np.arange(NX + 1) * DX
    ys = Y0 + np.arange(NY + 1) * DY
    xx, yy = np.meshgrid(xs, ys)
    centers_x = X0 + (np.arange(NX) + 0.5) * DX
    centers_y = Y0 + (np.arange(NY) + 0.5) * DY
    cx, cy = np.meshgrid(centers_x, centers_y)

    # 两个圆形 boss + 公切线之间的实体区域。
    sine = (BIG_R - SMALL_R) / LENGTH
    cosine = math.sqrt(1.0 - sine * sine)
    top_z = -BIG_R * sine
    bottom_z = -LENGTH - SMALL_R * sine
    x_top = BIG_R * cosine
    x_bottom = SMALL_R * cosine
    fraction = np.clip((cy - top_z) / (bottom_z - top_z), 0.0, 1.0)
    x_limit = x_top + (x_bottom - x_top) * fraction
    in_stem = (cy <= top_z) & (cy >= bottom_z) & (np.abs(cx) <= x_limit)
    in_top = cx**2 + cy**2 <= BIG_R**2
    in_bottom = cx**2 + (cy + LENGTH)**2 <= SMALL_R**2
    active = in_stem | in_top | in_bottom
    # 孔洞不参与刚度；实体环用于表达衬套/轴承受力区。
    active &= ~((cx**2 + cy**2 < HOLE_TOP**2) | (cx**2 + (cy + LENGTH)**2 < HOLE_BOTTOM**2))

    n_elem = NX * NY
    edof = np.zeros((n_elem, 8), dtype=int)
    for iy in range(NY):
        for ix in range(NX):
            e = iy * NX + ix
            n1 = iy * (NX + 1) + ix
            n2 = n1 + 1
            n4 = n1 + NX + 1
            n3 = n4 + 1
            edof[e] = (2 * n1, 2 * n1 + 1, 2 * n2, 2 * n2 + 1,
                       2 * n3, 2 * n3 + 1, 2 * n4, 2 * n4 + 1)
    return np.column_stack((xx.ravel(), yy.ravel())), np.column_stack((cx.ravel(), cy.ravel())), active.ravel(), edof


def make_filter(nel: int) -> tuple[coo_matrix, np.ndarray]:
    rows, cols, data = [], [], []
    radius = int(math.ceil(RMIN))
    for iy in range(NY):
        for ix in range(NX):
            i = iy * NX + ix
            for dy in range(-radius, radius + 1):
                for dx in range(-radius, radius + 1):
                    jx, jy = ix + dx, iy + dy
                    if 0 <= jx < NX and 0 <= jy < NY:
                        dist = math.hypot(dx, dy)
                        weight = max(0.0, RMIN - dist)
                        if weight:
                            rows.append(i)
                            cols.append(jy * NX + jx)
                            data.append(weight)
    H = coo_matrix((data, (rows, cols)), shape=(nel, nel)).tocsr()
    return H, np.asarray(H.sum(axis=1)).ravel()


def assemble(x_phys: np.ndarray, edof: np.ndarray, ke: np.ndarray, ndof: int) -> csc_matrix:
    emin = E * 1.0e-9
    young = emin + x_phys**PENAL * (E - emin)
    ik = np.repeat(edof, 8, axis=1).ravel()
    jk = np.tile(edof, (1, 8)).ravel()
    sk = (ke.ravel()[None, :] * young[:, None]).ravel()
    return coo_matrix((sk, (ik, jk)), shape=(ndof, ndof)).tocsc()


def load_and_support(nodes: np.ndarray, kind: str) -> tuple[np.ndarray, np.ndarray]:
    top_r = np.hypot(nodes[:, 0], nodes[:, 1])
    bottom_r = np.hypot(nodes[:, 0], nodes[:, 1] + LENGTH)
    fixed_nodes = np.where((top_r >= HOLE_TOP) & (top_r <= 6.0))[0]
    loaded_nodes = np.where((bottom_r >= HOLE_BOTTOM) & (bottom_r <= 6.3))[0]
    ndof = len(nodes) * 2
    force = np.zeros(ndof)
    # 8 kg 机器人、2.5 g 动态系数、四个轮端，且该腿承担 1.5 倍不均匀分配。
    design_wheel_load = 8.0 * 9.81 * 2.5 / 4.0 * 1.5
    cases = {
        "compression": (0.0, -design_wheel_load),
        "braking": (0.65 * design_wheel_load, -design_wheel_load),
        "side_load": (0.35 * design_wheel_load, -design_wheel_load),
    }
    fx, fy = cases[kind]
    weights = np.maximum(0.1, 1.0 - np.abs(bottom_r[loaded_nodes] - (HOLE_BOTTOM + 0.7)))
    weights /= weights.sum()
    force[2 * loaded_nodes] = fx * weights
    force[2 * loaded_nodes + 1] = fy * weights
    fixed = np.column_stack((2 * fixed_nodes, 2 * fixed_nodes + 1)).ravel()
    return force, fixed


def solve_case(x_phys: np.ndarray, nodes: np.ndarray, edof: np.ndarray, ke: np.ndarray,
               B_center: np.ndarray, kind: str) -> dict:
    ndof = len(nodes) * 2
    K = assemble(x_phys, edof, ke / E, ndof)
    force, fixed = load_and_support(nodes, kind)
    free = np.setdiff1d(np.arange(ndof), fixed)
    displacement = np.zeros(ndof)
    displacement[free] = spsolve(K[free][:, free], force[free])
    ue = displacement[edof]
    # 中心应力只用于趋势比较，孔边局部峰值不作为许用判据。
    stress = (B_center @ ue.T).T @ (E / (1.0 - NU**2) * np.array(
        [[1.0, NU, 0.0], [NU, 1.0, 0.0], [0.0, 0.0, (1.0 - NU) / 2.0]]).T)
    vm = np.sqrt(stress[:, 0]**2 - stress[:, 0] * stress[:, 1] + stress[:, 1]**2 + 3.0 * stress[:, 2]**2)
    active_vm = vm[x_phys > 0.2]
    return {
        "case": kind,
        "compliance_Nmm": float(force @ displacement),
        "max_displacement_mm": float(np.max(np.linalg.norm(displacement.reshape(-1, 2), axis=1))),
        "von_mises_p95_MPa": float(np.percentile(active_vm, 95)),
        "von_mises_max_MPa": float(np.max(active_vm)),
        "allowable_MPa": ALLOWABLE,
        "pass_p95": bool(np.percentile(active_vm, 95) <= ALLOWABLE),
    }


def optimize(nodes: np.ndarray, centers: np.ndarray, active: np.ndarray, edof: np.ndarray,
             ke: np.ndarray, B_center: np.ndarray) -> tuple[np.ndarray, list[dict]]:
    nel = len(active)
    H, Hs = make_filter(nel)
    x = np.where(active, VOLFRAC, 1.0e-4).astype(float)
    history = []
    ndof = len(nodes) * 2
    load_cases = (("compression", 0.50), ("braking", 0.30), ("side_load", 0.20))
    _, fixed = load_and_support(nodes, "compression")
    free = np.setdiff1d(np.arange(ndof), fixed)
    for iteration in range(1, ITERATIONS + 1):
        x_phys = np.where(active, H @ x / Hs, 1.0e-5)
        K = assemble(x_phys, edof, ke / E, ndof)
        objective = 0.0
        ce = np.zeros(nel)
        for case, weight in load_cases:
            force, _ = load_and_support(nodes, case)
            displacement = np.zeros(ndof)
            displacement[free] = spsolve(K[free][:, free], force[free])
            ue = displacement[edof]
            ce += weight * np.einsum("ei,ij,ej->e", ue, ke / E, ue)
            objective += weight * float(force @ displacement)
        dc = -PENAL * x_phys**(PENAL - 1.0) * ce
        dc = H @ (x * dc) / Hs / np.maximum(1.0e-3, x)
        dc[~active] = 0.0
        lower, upper = 0.0, 1.0
        while upper - lower > 1.0e-12:
            mid = 0.5 * (lower + upper)
            candidate = np.maximum(
                1.0e-4,
                np.maximum(
                    x - MOVE,
                    np.minimum(1.0, np.minimum(x + MOVE, x * np.sqrt(np.maximum(0.0, -dc / mid))))
                )
            )
            candidate[~active] = 1.0e-4
            if candidate[active].sum() > VOLFRAC * active.sum():
                lower = mid
            else:
                upper = mid
        change = float(np.max(np.abs(candidate - x)))
        x = candidate
        history.append({"iteration": iteration, "compliance_Nmm": objective,
                        "volume_fraction": float(x_phys[active].mean()), "change": change})
        if iteration == 1 or iteration % 10 == 0 or change < 0.01:
            print(f"iter={iteration:02d} compliance={objective:10.1f} volume={x_phys[active].mean():.3f} change={change:.3f}")
        if change < 0.005 and iteration > 35:
            break
    return np.where(active, H @ x / Hs, 0.0), history


def write_svg(centers: np.ndarray, density: np.ndarray, active: np.ndarray, name: str) -> None:
    scale = 6.0
    width, height = NX * scale + 160, NY * scale + 180
    rects = []
    for (x, y), rho, on in zip(centers, density, active):
        if not on or rho < 0.04:
            continue
        color = int(255 - 205 * min(1.0, rho))
        sx = 80 + (x - X0) * scale
        sy = 80 + (Y0 + NY * DY - y - DY) * scale
        rects.append(f'<rect x="{sx:.1f}" y="{sy:.1f}" width="{scale + .2:.1f}" height="{scale + .2:.1f}" fill="rgb({color},{color},{color})"/>')
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width:.0f}" height="{height:.0f}" viewBox="0 0 {width:.0f} {height:.0f}">',
           '<rect width="100%" height="100%" fill="#17212a"/>',
           '<text x="80" y="34" fill="white" font-family="sans-serif" font-size="20">frontUpper / SIMP topology result</text>',
           f'<text x="80" y="57" fill="#b7c6d1" font-family="sans-serif" font-size="13">7075-T6 · t=3 mm · {VOLFRAC:.0%} target material · 2D plane stress · combined load cases</text>']
    svg.extend(rects)
    svg += [f'<circle cx="{80 + (0 - X0) * scale:.1f}" cy="{80 + (Y0 + NY * DY - 0) * scale:.1f}" r="{HOLE_TOP * scale:.1f}" fill="#17212a" stroke="#ff7628" stroke-width="2"/>',
            f'<circle cx="{80 + (0 - X0) * scale:.1f}" cy="{80 + (Y0 + NY * DY + LENGTH) * scale:.1f}" r="{HOLE_BOTTOM * scale:.1f}" fill="#17212a" stroke="#ff7628" stroke-width="2"/>',
            f'<text x="80" y="{height - 48:.0f}" fill="#ff7628" font-family="sans-serif" font-size="13">Orange rings: bearing load / support interfaces; gray: retained material</text>', '</svg>']
    (OUT / name).write_text("".join(svg))


def main() -> None:
    nodes, centers, active, edof = mesh()
    ke, B_center = q4_stiffness()
    density, history = optimize(nodes, centers, active, edof, ke, B_center)
    full = np.where(active, 1.0, 1.0e-5)
    results = {
        "model": "frontUpper left-front leg link",
        "method": "Q4 plane-stress linear FEA + SIMP compliance minimization",
        "units": {"length": "mm", "force": "N", "stress": "MPa"},
        "material": {"name": "7075-T6 aluminum", "E_MPa": E, "nu": NU,
                     "yield_MPa": YIELD, "safety_factor": SAFETY_FACTOR,
                     "allowable_MPa": ALLOWABLE},
        "geometry": {"length_mm": LENGTH, "top_radius_mm": BIG_R, "bottom_radius_mm": SMALL_R,
                     "thickness_mm": THICKNESS, "top_bearing_hole_radius_mm": HOLE_TOP,
                     "bottom_bearing_hole_radius_mm": HOLE_BOTTOM},
        "load_assumption": {"robot_mass_kg": 8.0, "dynamic_factor": 2.5,
                             "leg_imbalance_factor": 1.5,
                             "design_wheel_load_N": 8.0 * 9.81 * 2.5 / 4.0 * 1.5},
        "mesh": {"nx": NX, "ny": NY, "element_size_mm": [DX, DY],
                 "bounds_mm": [X0, Y0, X0 + NX * DX, Y0 + NY * DY],
                 "active_elements": int(active.sum()), "total_elements": len(active)},
        "optimization": {"target_volume_fraction": VOLFRAC, "final_volume_fraction": float(density[active].mean()),
                          "iterations": len(history), "minimum_feature_radius_elements": RMIN},
        "baseline_cases": [solve_case(full, nodes, edof, ke, B_center, case)
                           for case in ("compression", "braking", "side_load")],
        "optimized_cases": [solve_case(np.maximum(density, 0.08), nodes, edof, ke, B_center, case)
                            for case in ("compression", "braking", "side_load")],
        "history": history,
        "limitations": [
            "二维平面应力模型，不包含轮端接触、螺栓预紧、轴承压溃和层间偏载。",
            "上下孔环采用全环双向固支/全环分布载荷，较真实销轴接触更理想化。",
            "孔边的理论峰值受载荷离散和尖角影响，采用 95th percentile 做趋势判定。",
            "优化密度的灰度单元按实体材料恢复应力，数值用于趋势比较而非最终局部应力。",
            "正式加工前仍需用实测质量、姿态、紧固件和 3D CAD 接触模型复核。",
        ],
    }
    (OUT / "fea_topopt_summary.json").write_text(json.dumps(results, ensure_ascii=False, indent=2))
    np.savetxt(OUT / "frontUpper_density.csv", density.reshape(NY, NX), delimiter=",", fmt="%.4f")
    write_svg(centers, density, active, "frontUpper_topology.svg")
    plt.figure(figsize=(5.5, 8.0), dpi=160)
    plt.imshow(density.reshape(NY, NX), origin="lower", extent=(X0, X0 + NX * DX, Y0, Y0 + NY * DY), cmap="gray_r", vmin=0, vmax=1)
    plt.gca().set_aspect("equal")
    plt.xlabel("local X (mm)")
    plt.ylabel("local Z (mm)")
    plt.title("frontUpper topology density")
    plt.tight_layout()
    plt.savefig(OUT / "frontUpper_topology.png")
    plt.close()
    print(json.dumps({"summary": str(OUT / "fea_topopt_summary.json"),
                      "svg": str(OUT / "frontUpper_topology.svg"),
                      "optimized_cases": results["optimized_cases"]}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
