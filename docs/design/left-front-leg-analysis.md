# 左前腿有限元、拓扑优化与加工细化

本轮以 `v0.1.0` 的运动学和外形参数为基础，先对左前腿 `frontUpper` 做二维线性平面应力分析，再把结果转换为可用水切/三轴铣削加工的长窗轮廓。当前结果用于设计筛选，不是放行加工的强度证书。

## 1. 分析模型

- 材料假设：`7075-T6 aluminum`，`E = 71,700 MPa`，`ν = 0.33`，屈服强度暂取 `503 MPa`。
- 结构假设：双侧 3 mm 板件；上端和下端使用轴承/衬套环形受力区，孔边载荷均匀分配到节点。
- 载荷假设：整机质量 `8 kg`、动态系数 `2.5`、单腿不均匀分配系数 `1.5`，设计轮端载荷为 `73.6 N`。
- 网格：覆盖完整外轮廓（`x=-24..24 mm`、`z=-76..20 mm`）的 `1 mm` Q4 平面应力单元；SIMP 惩罚指数 `3`；滤波半径 `2.5` 个单元；目标材料体积分数 `48%`。
- 拓扑目标：在压缩、制动和侧向载荷的加权柔度下保留从两个轴承 boss 到两侧肋的连续载荷路径。

## 2. 结果

**Table 1 — FEA result summary**

| Load case | Baseline P95 stress (MPa) | Retained P95 stress (MPa) | Retained max displacement (mm) | Allowable stress (MPa) |
|---|---:|---:|---:|---:|
| Compression | 1.35 | 5.89 | 0.0065 | 251.5 |
| Braking | 4.83 | 9.57 | 0.0372 | 251.5 |
| Side load | 2.80 | 5.68 | 0.0174 | 251.5 |

结果显示：在当前二维假设下，材料从中心区域移除后，主承载路径仍连续；制动工况是位移和应力较大的筛选工况，但仍低于 `7075-T6 / SF=2` 的暂定许用值。孔边理论峰值受节点加载和几何尖角影响，报告采用 `95th percentile` 作为趋势指标。上、下孔环在模型中采用全环双向固支和全环分布载荷，因此柔度结果偏理想化；灰度拓扑单元的实体应力也只用于方案比较。

![frontUpper topology density](../../mechanical/analysis/output/frontUpper_topology.png)

完整数据见 [`fea_topopt_summary.json`](../../mechanical/analysis/output/fea_topopt_summary.json)，密度场见 [`frontUpper_density.csv`](../../mechanical/analysis/output/frontUpper_density.csv) 和 [`frontUpper_topology.svg`](../../mechanical/analysis/output/frontUpper_topology.svg)。可复现命令：

```bash
.venv/bin/python mechanical/analysis/fea_topopt.py
```

## 3. 加工轮廓决策

拓扑密度场没有直接作为自由曲面输出，而是转换为一个沿 `bow=+7.5 mm` 腰线偏移、宽度收窄的圆角长窗：保留上、下 boss 和左右两侧连续承载肋，窗口四周采用连续圆角。主结构板厚从 2 mm 调整为 3 mm；运动学中心不变，舵机 horn 改为独立可替换适配件。FEA 使用的是完整包络的筛选模型，CAD 的 Bézier 外轮廓和偏置长窗仍需在后续 3D 子模型中复核，不能把本次二维结果理解为该自由曲面的最终应力证明。

**Table 2 — Manufacturing detail**

| Item | Specification |
|---|---|
| Plate material | 7075-T6 aluminum |
| Plate thickness | 3.0 mm |
| Edge treatment | R0.42 nominal; deburr all exposed edges |
| Structural hardware | M6 shoulder screw with Ø8 mm shoulder |
| Pivot hole | Ø8.4 mm clearance |
| Bushing envelope | Ø10 mm outside diameter |
| Wheel axle | M8 shoulder screw with Ø10 mm shoulder |
| Wheel axle hole | Ø10.4 mm clearance |
| Wheel bearing envelope | 6000-2RS, 10 × 26 × 8 mm |
| Servo fastener | M2 placeholder until horn is measured |
| Release status | Manufacturing-detail draft; measure physical servo and bearing before release |

左前腿详细装配为 [`front-left-detailed.step`](../../mechanical/cad/assemblies/front-left-detailed.step)，零件和清单在 [`mechanical/cad/front-left-detail/`](../../mechanical/cad/front-left-detail/)。装配基准为：髋轴 `(0,0,0)`、膝轴 `(0,0,-64)`、轮轴 `(0,0,-120)`，单位为 mm。

详细装配已显式加入：双侧上臂/小腿板、髋/膝/轮轴肩螺钉、衬套间隔套、垫圈、`6000-2RS` 轴承包络、轮毂、电机安装板、舵机和电机包络。这样可以在加工前检查板间间隙、螺钉通长、轴承位置和轮端线束空间。

## 4. 尚未放行的项目

1. 用实测整机质量、重心、轮端冲击记录替换 `8 kg / 2.5 g` 假设。
2. 在 3D 接触模型中加入双侧板偏载、轴承压溃、螺栓预紧、舵机耳片和轮毂悬臂。
3. 对窗口端部、孔边和板间垫片做网格收敛与局部子模型分析。
4. 确认真实 HX-08LCM 输出轴、主副盘、耳孔和 M2/M4 紧固件规格后再出工程图。
5. 做单腿静载、制动、跌落和温升样机试验；通过后才可复制到其余三腿。

分析脚本明确声明二维模型、线弹性材料和简化载荷，不应据此直接向实机发送关节角或批量加工。
