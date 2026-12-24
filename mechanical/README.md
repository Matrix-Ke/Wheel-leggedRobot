# 机械模型与预览

机械目录包含当前源码、网页预览、STEP 输出和保留的 Fenrir V2 离线快照。当前迭代优先使用硬件包络和总体布局模型，不要在每次参数变化后立刻生成精细 STEP。

## 目录结构

**Table 1 — Mechanical directory structure**

| Path | Purpose |
|---|---|
| `src/params.json` | 舵机、运动学、硬件包络和制造占位参数 |
| `src/rig.js` | 四腿和头部运动学、姿态采样和变换矩阵 |
| `src/layout_check.py` | 电池、主控、电机、相机和 ToF 包络约束检查 |
| `src/build.py` | 生成网页预览；完整模式也可以生成 STEP |
| `src/profiles.py` | 读取单件 STEP 并生成结构剖面图 |
| `analysis/` | FEA 和拓扑优化工具，不是总体布局默认流程 |
| `cad/assemblies/` | 当前源码生成的整机姿态和腿部装配 |
| `cad/parts/` | 当前源码生成的单件结构 |
| `cad/front-left-detail/` | 左前腿精细草案的零件输出 |
| `viewer/` | Three.js 网页模板和依赖 |
| `build/` | 网页和其他生成文件 |
| `fenrir/` | 保留的 Fenrir V2 离线网页和静态模型快照 |

## 直接查看网页版模型

在仓库根目录执行：

```bash
PREVIEW=1 .venv/bin/python mechanical/src/build.py
```

打开：

```text
mechanical/build/index.html
```

若浏览器限制本地脚本，也可以启动静态服务器：

```bash
python3 -m http.server 4173 --directory mechanical/build
```

访问 `http://127.0.0.1:4173/index.html`。

网页支持五种姿态、旋转、缩放、姿态滑块、多姿态对比以及硬件包络显示/隐藏。硬件包络包括 HX-08LCM 舵机和支架、电池、主控、轮端电机、相机、`8×8` 深度 ToF、视场锥体和线束占位。

## STEP 文件

当前源码输出位于 `mechanical/cad/`。

**Table 2 — STEP file categories**

| Directory | Files | Description |
|---|---|---|
| `cad/assemblies/` | `prowl.step`, `low.step`, `step.step`, `drive.step`, `alert.step` | 五个整机姿态 |
| `cad/assemblies/` | `front-left.step` | 蓄势姿态左前腿参考装配 |
| `cad/assemblies/` | `front-left-detailed.step` | 左前腿细化草案，当前仅作研究输出 |
| `cad/parts/` | `scapula.step` | 前肩肩胛板 |
| `cad/parts/` | `frontUpper.step`, `frontShin.step` | 前腿上、下连杆 |
| `cad/parts/` | `rearUpper.step`, `rearShin.step` | 后腿上、下连杆 |

`mechanical/fenrir/` 是保留的 V2 快照，包含自己的 `Fenrir.html` 和静态 STEP 文件。它用于回看 V2，不作为当前源码输出目录。当前项目已经清理旧的 `fenrir` 和 `fenrir-v3` 目录，并将原 `fenrir-v2` 重命名为 `fenrir`。

## 如何打开 STEP

### FreeCAD 命令行

```bash
freecad mechanical/cad/assemblies/prowl.step
```

### FreeCAD 图形界面

选择 **File → Open**，打开 `mechanical/cad/assemblies/` 或 `mechanical/cad/parts/` 中的 `.step` 文件。打开装配文件时按整体装配查看，打开 `parts/` 文件时按单件查看。

### 其他 CAD 软件

STEP 可以用 FreeCAD、Fusion、SolidWorks、Creo、Onshape 等支持 STEP 的软件打开。若软件询问单位，选择 `mm`。坐标约定为：机头 `+X`、左侧 `+Y`、上方 `+Z`。

浏览器不能直接可靠地查看 STEP；需要网页查看时使用 `mechanical/build/index.html`。

## 构建与验证

安装依赖：

```bash
.venv/bin/python -m pip install -r mechanical/requirements.txt -r mechanical/analysis/requirements.txt
```

默认的总体布局流程：

```bash
node mechanical/src/rig.js
.venv/bin/python mechanical/src/layout_check.py
PREVIEW=1 .venv/bin/python mechanical/src/build.py
```

只有总体布局收敛后才生成 STEP：

```bash
.venv/bin/python mechanical/src/build.py
.venv/bin/python mechanical/src/profiles.py
```

`front_left_detail.py` 和 `fea_topopt.py` 保留给后续承力件和左前腿细化阶段。当前阶段优先修改 `params.json`、包络模型和布局检查，不要过早固化精细零件。

[项目总览](../README.md) · [硬件包络约束](../docs/design/hardware-layout.md) · [尺寸不确定项](../docs/design/hardware-measurement-gaps.md) · [机械参数](../docs/design/mechanical-design.md)
