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
| `cad/review-parts/` | 试产准备/评审版 CNC 单件 STEP 及清单（非加工放行） |
| `cad/vendor/` | 项目内置的原厂外购件 STEP（含 `HX-08LCM.stp`，开箱即用无需外部下载） |
| `cad/front-left-detail/` | 左前腿精细草案的零件输出 |
| `viewer/` | Three.js 网页模板和依赖 |
| `build/` | 网页和其他生成文件 |
| `fenrir/` | 保留的 Fenrir V2 离线网页和静态模型快照 |

## 直接查看网页版模型

在仓库根目录执行：

**Linux / macOS (Bash)：**

```bash
PREVIEW=1 .venv/bin/python mechanical/src/build.py
```

**Windows (PowerShell)：**

```powershell
$env:PREVIEW = "1"
.\.venv\Scripts\python.exe mechanical\src\build.py
```

打开总入口：

```text
mechanical/build/index.html
```

进入任意模型页面后，右上角的“返回机械模型总入口”可以回到这里。

总入口会集中列出总体布局、原厂舵机、安装评审、左前腿爆炸图和 Fenrir V2 快照。粗布局模型本身位于：

```text
mechanical/build/layout.html
```

若浏览器限制本地脚本，也可以启动静态服务器：

- **Linux / macOS (Bash)：**
  ```bash
  python3 -m http.server 4173 --directory mechanical/build
  ```
- **Windows (PowerShell)：**
  ```powershell
  .\.venv\Scripts\python.exe -m http.server 4173 --directory mechanical\build
  ```

访问 `http://127.0.0.1:4173/index.html`。

网页支持五种姿态、旋转、缩放、姿态滑块、多姿态对比以及硬件包络显示/隐藏。硬件包络包括 HX-08LCM 舵机和支架、电池、主控、轮端电机、相机、`8×8` 深度 ToF、视场锥体和线束占位。

## 网页入口如何区分

所有网页都由构建脚本生成，`index.html` 文件名本身不代表同一个模型。按目录区分：

**Table 3 — Generated web entry points**

| Entry point | Model | How it is generated | Recommended use |
|---|---|---|---|
| `mechanical/build/index.html` | 机械模型总入口，集中链接全部网页 | 任意构建命令都会刷新入口 | 默认打开此文件 |
| `mechanical/build/layout.html` | 粗布局模型、硬件包络和参数化舵机 | `PREVIEW=1 .venv/bin/python mechanical/src/build.py` | 总体布局迭代 |
| `mechanical/build/hx-oem/index.html` | 当前 Fenrir 结构 + 原厂 HX-08LCM 舵机替换 | `HX08_OEM=1`（默认使用内置 `cad/vendor/HX-08LCM.stp`） | 查看原厂舵机几何 |
| `mechanical/build/hx-fit/index.html` | 原厂舵机 + 闭孔安装评审 + 行程限制 | `HX08_FIT=1`（默认使用内置 `cad/vendor/HX-08LCM.stp`） | 当前安装评审和左前腿爆炸图 |
| `mechanical/fenrir/Fenrir.html` | Fenrir V2 离线快照 | 目录内已保留的静态文件 | 仅回看 V2，不是最新模型 |

左前腿爆炸图入口是：

```text
mechanical/build/hx-fit/index.html#explode
```

## 是否每次都要运行 build.py

**不需要每次打开网页都运行。**`build.py` 是生成器，不是网页服务器。只要以下文件没有变化，可以直接重复打开已经生成的 `index.html`：

- `mechanical/src/params.json`；
- `mechanical/src/rig.js`；
- `mechanical/src/build.py`；
- `mechanical/viewer/viewer.tpl`；
- HX-08LCM 原厂 STEP 文件；
- 参与网页生成的其他源码或布局检查脚本。

需要重新运行的情况：

- 修改了机械参数、姿态、硬件包络或布局约束；
- 修改了网页模板、运动学或 CAD 构建脚本；
- 更换了 HX-08LCM STEP 文件；
- 之前删除了 `mechanical/build/` 输出；
- 想让网页反映新的 STEP 或新的评审结构。

普通布局预览：

- **Linux / macOS (Bash)：**
  ```bash
  PREVIEW=1 .venv/bin/python mechanical/src/build.py
  ```
- **Windows (PowerShell)：**
  ```powershell
  $env:PREVIEW = "1"
  .\.venv\Scripts\python.exe mechanical\src\build.py
  ```

原厂舵机替换模型（`hx-oem`，自动读取项目内置的 `mechanical/cad/vendor/HX-08LCM.stp`，无需手动设置 `HX08_STEP`）：

- **Linux / macOS (Bash)：**
  ```bash
  HX08_OEM=1 .venv/bin/python mechanical/src/build.py
  ```
- **Windows (PowerShell)：**
  ```powershell
  Remove-Item Env:PREVIEW, Env:HX08_FIT, Env:HX08_STEP -ErrorAction SilentlyContinue
  $env:HX08_OEM = "1"
  .\.venv\Scripts\python.exe mechanical\src\build.py
  ```

原厂舵机安装评审和左前腿爆炸图（`hx-fit`，同样默认使用内置 `mechanical/cad/vendor/HX-08LCM.stp`，如需覆盖可另设 `HX08_STEP`）：

- **Linux / macOS (Bash)：**
  ```bash
  HX08_FIT=1 .venv/bin/python mechanical/src/build.py
  ```
- **Windows (PowerShell)：**
  ```powershell
  Remove-Item Env:PREVIEW, Env:HX08_OEM, Env:HX08_STEP -ErrorAction SilentlyContinue
  $env:HX08_FIT = "1"
  .\.venv\Scripts\python.exe mechanical\src\build.py
  ```

生成完成后可以反复打开网页，不需要重复构建。若需要本地服务器：

- **Linux / macOS (Bash)：**
  ```bash
  python3 -m http.server 4173 --directory mechanical/build/hx-fit
  ```
- **Windows (PowerShell)：**
  ```powershell
  .\.venv\Scripts\python.exe -m http.server 4173 --directory mechanical\build\hx-fit
  ```

访问 `http://127.0.0.1:4173/index.html#explode`。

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

浏览器不能直接可靠地查看 STEP；需要网页查看时先打开总入口 `mechanical/build/index.html`，再从卡片进入对应模型。

## 构建与验证

> 环境要求：Python `3.10` ~ `3.12`（`cadquery-ocp==7.8.1.1.post1` 暂不支持 `3.13+`）与 Node.js。

### Linux / macOS (Bash)

安装依赖：

```bash
python3 -m venv .venv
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

### Windows (PowerShell)

安装依赖（若默认 Python 为 `3.13+`，可改用 `uv venv --python 3.12 --seed .venv` 创建虚拟环境）：

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r mechanical\requirements.txt -r mechanical\analysis\requirements.txt
```

默认的总体布局流程：

```powershell
node mechanical\src\rig.js
.\.venv\Scripts\python.exe mechanical\src\layout_check.py
$env:PREVIEW = "1"
.\.venv\Scripts\python.exe mechanical\src\build.py
```

只有总体布局收敛后才生成 STEP（先清除当前会话中的 `PREVIEW` / `HX08_STEP` / `HX08_FIT`）：

```powershell
Remove-Item Env:PREVIEW, Env:HX08_STEP, Env:HX08_FIT -ErrorAction SilentlyContinue
.\.venv\Scripts\python.exe mechanical\src\build.py
.\.venv\Scripts\python.exe mechanical\src\profiles.py
```

`front_left_detail.py` 和 `fea_topopt.py` 保留给后续承力件和左前腿细化阶段。当前阶段优先修改 `params.json`、包络模型和布局检查，不要过早固化精细零件。

[项目总览](../README.md) · [可制造路线 Checklist](../docs/design/manufacturing-roadmap-checklist.md) · [硬件规格手册](../docs/design/hardware.md) · [Agent 建模指南](../docs/agent/hardware-modeling-guide.md) · [工艺与装配规范](../docs/design/manufacturing-and-assembly-spec.md) · [左前腿爆炸图](../docs/design/left-front-leg-explosion.md) · [硬件包络约束](../docs/design/hardware-layout.md) · [尺寸不确定项](../docs/design/hardware-measurement-gaps.md) · [机械参数](../docs/design/mechanical-design.md)
