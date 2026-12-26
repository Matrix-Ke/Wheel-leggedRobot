# 轮式四足机器人

这是一个以 `HX-08LCM` 舵机为核心约束的轮式四足机器人机械设计项目。当前工作流优先锁定舵机、电机、电池、主控、相机和 `8×8` 深度 ToF 的硬件包络，再进行运动学、总体布局和承力件优化。除非方案已经收敛，否则不将精细 STEP 作为首要迭代对象。

## 快速入口

- [硬件包络网页预览](mechanical/README.md)
- [蓄势姿态 STEP](mechanical/cad/assemblies/prowl.step)
- [左前腿参考装配 STEP](mechanical/cad/assemblies/front-left.step)
- [全部结构件 STEP](mechanical/cad/parts/)
- [硬件包络与总体布局约束](docs/design/hardware-layout.md)
- [硬件尺寸不确定项](docs/design/hardware-measurement-gaps.md)
- [机械参数与姿态说明](docs/design/mechanical-design.md)
- [左前腿爆炸图与紧固件标注](docs/design/left-front-leg-explosion.md)
- [左前腿有限元与加工细化](docs/design/left-front-leg-analysis.md)
- [可制造推进路线与 Checklist](docs/design/manufacturing-roadmap-checklist.md)
- [硬件规格与接口参考手册（使用者版）](docs/design/hardware.md)
- [Agent 硬件规格与建模指南](docs/agent/hardware-modeling-guide.md)（结构化数据：[hardware-spec.json](docs/agent/hardware-spec.json)）
- [工艺、公差与装配规范](docs/design/manufacturing-and-assembly-spec.md)

![同一三维模型的蓄势、低伏、抬腿姿态](docs/images/comparison.png)

## 项目目录结构

**Table 1 — Project structure**

| Path | Purpose |
|---|---|
| `README.md` | 项目总览、入口和文件使用说明 |
| `AGENTS.md` | Git 规范、硬件资料和不确定尺寸记录规则 |
| `docs/design/` | 机械设计、硬件规格手册、硬件布局、尺寸假设和工艺规范 |
| `docs/agent/` | 面向 AI Agent 的结构化硬件规格 JSON 与 CAD 建模核对指南 |
| `docs/images/` | 设计概念图、姿态对比图和结构剖面图 |
| `docs/appearance-concepts/` | 外观概念网页和构建脚本 |
| `docs/industrial-design/` | 工业设计参考资料和模型压缩包 |
| `mechanical/src/` | 参数、运动学、包络布局、CAD 构建和检查脚本 |
| `mechanical/analysis/` | FEA、拓扑优化脚本和分析输出 |
| `mechanical/cad/assemblies/` | 当前源码生成的整机姿态装配 STEP |
| `mechanical/cad/parts/` | 当前源码生成的单件结构 STEP |
| `mechanical/cad/review-parts/` | 试产准备/评审版 CNC 单件 STEP 及 `manifest.json` |
| `mechanical/cad/vendor/` | 内置原厂外购件 STEP（`HX-08LCM.stp`，克隆后可直接构建，无需外部文件） |
| `mechanical/cad/front-left-detail/` | 左前腿细化草案的零件和 manifest；不是当前总体布局迭代入口 |
| `mechanical/fenrir/` | 保留的 Fenrir V2 离线网页、静态 STEP 和 V2 快照资源 |
| `mechanical/viewer/` | 网页预览模板和 Three.js 依赖 |
| `mechanical/build/` | 构建生成的网页、姿态 JSON 和剖面 SVG |
| `mechanical/requirements.txt` | CadQuery 构建依赖 |
| `mechanical/analysis/requirements.txt` | 分析脚本依赖 |

## 当前 STEP 文件

当前建议优先查看 `mechanical/cad/` 下的 STEP。`mechanical/fenrir/` 是保留的 Fenrir V2 快照，里面的 STEP 用于回看 V2，不应与当前源码输出混用。

**Table 2 — Current CAD STEP files**

| File | Type | Description |
|---|---|---|
| `mechanical/cad/assemblies/prowl.step` | Assembly | 蓄势姿态整机 |
| `mechanical/cad/assemblies/low.step` | Assembly | 低伏姿态整机 |
| `mechanical/cad/assemblies/step.step` | Assembly | 抬腿姿态整机 |
| `mechanical/cad/assemblies/drive.step` | Assembly | 轮行姿态整机 |
| `mechanical/cad/assemblies/alert.step` | Assembly | 警觉姿态整机 |
| `mechanical/cad/assemblies/front-left.step` | Assembly | 蓄势姿态的左前腿参考装配 |
| `mechanical/cad/assemblies/front-left-detailed.step` | Assembly draft | 左前腿细化草案，包含硬件包络和装配检查结果 |
| `mechanical/cad/parts/scapula.step` | Part | 前肩肩胛板 |
| `mechanical/cad/parts/frontUpper.step` | Part | 前腿上连杆 |
| `mechanical/cad/parts/frontShin.step` | Part | 前腿下连杆 |
| `mechanical/cad/parts/rearUpper.step` | Part | 后腿上连杆 |
| `mechanical/cad/parts/rearShin.step` | Part | 后腿下连杆 |

保留的 V2 快照目录 `mechanical/fenrir/` 还包含 `prowl.step`、`low.step`、`step.step`、`drive.step`、`alert.step` 和 `front-left.step` 等静态文件，以及对应的 `Fenrir.html` 离线网页。新一轮总体布局修改应以 `mechanical/src/` 和 `mechanical/cad/` 为准。

## 如何浏览网页版模型

网页预览不需要 CAD 软件。先在仓库根目录执行预览构建（首次运行前请先按下方“从源码重新生成”完成 `.venv` 环境与依赖安装）：

**Linux / macOS (Bash)：**

```bash
PREVIEW=1 .venv/bin/python mechanical/src/build.py
```

**Windows (PowerShell)：**

```powershell
$env:PREVIEW = "1"
.\.venv\Scripts\python.exe mechanical\src\build.py
```

然后用浏览器打开：

```text
mechanical/build/index.html
```

也可以启动本地静态服务器：

- **Linux / macOS (Bash)：**
  ```bash
  python3 -m http.server 4173 --directory mechanical/build
  ```
- **Windows (PowerShell)：**
  ```powershell
  .\.venv\Scripts\python.exe -m http.server 4173 --directory mechanical\build
  ```

再访问 `http://127.0.0.1:4173/index.html`。

网页支持：

- 蓄势、低伏、抬腿、轮行、警觉五种姿态；
- 鼠标拖动旋转；
- 滚轮缩放；
- 双击恢复视角；
- 侧栏滑块调整姿态；
- 显示/隐藏 HX-08LCM、轮端电机、电池、主控、相机、`8×8` 深度 ToF 和线束包络；
- 查看布局约束检查结果；
- `#compare` 查看多姿态对比：`mechanical/build/index.html#compare`。

## 如何打开 STEP 文件

### FreeCAD

命令行打开：

```bash
freecad mechanical/cad/assemblies/prowl.step
```

或者在 FreeCAD 中选择 **File → Open**，再选择目标 `.step` / `.stp` 文件。整机姿态文件在 `mechanical/cad/assemblies/`，单件结构文件在 `mechanical/cad/parts/`。

### 其他 CAD 软件

STEP 是通用实体交换格式，可以使用 FreeCAD、Fusion、SolidWorks、Creo、Onshape 或其他支持 STEP 的 CAD 软件打开。打开装配文件后，建议先按 `Assembly` 方式浏览；打开 `parts/` 下的文件则按单件零件查看。

如果软件询问单位，选择 `mm`。本项目的坐标约定为：机头朝 `+X`，左侧朝 `+Y`，上方朝 `+Z`。

### 直接从文件管理器打开

在桌面环境中可以双击 `.step` 文件，并选择 FreeCAD 或其他 CAD 软件。也可以右键选择 **Open With**。浏览器不能直接可靠地查看 STEP，因此网页预览应使用 `mechanical/build/index.html`。

## 从源码重新生成

### 环境要求

- **Python `3.10` ~ `3.12`**（`cadquery-ocp==7.8.1.1.post1` 暂不支持 Python `3.13+`；若本机默认 Python 版本过高，推荐使用 `uv` 或 `conda` 指定 `3.12` 创建虚拟环境）。
- **Node.js**（`build.py` 会调用 `node` 运行 `mechanical/src/rig.js`；若系统未安装 Node.js，也可在虚拟环境中安装 `nodejs-wheel-binaries`）。

### Linux / macOS (Bash)

在仓库根目录创建 `.venv`、安装依赖并运行预览构建：

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r mechanical/requirements.txt -r mechanical/analysis/requirements.txt
node mechanical/src/rig.js
.venv/bin/python mechanical/src/layout_check.py
PREVIEW=1 .venv/bin/python mechanical/src/build.py
```

`PREVIEW=1` 只生成网页和包络预览，不写入整机和单件 STEP。只有总体布局和硬件尺寸已经确认后，才运行完整构建：

```bash
.venv/bin/python mechanical/src/build.py
.venv/bin/python mechanical/src/profiles.py
```

### Windows (PowerShell)

Windows 下的虚拟环境 Python 路径为 `.\.venv\Scripts\python.exe`，且 PowerShell 需通过 `$env:VAR = "value"` 设置环境变量（不能使用 Bash 风格的 `PREVIEW=1 ...`）。

在仓库根目录执行：

```powershell
# 1. 创建 Python 3.12 虚拟环境（二选一）
python -m venv .venv                          # 当本机 python 为 3.10~3.12 时
# uv venv --python 3.12 --seed .venv          # 当默认 python 为 3.13+/3.14 时推荐

# 2. 安装构建与分析依赖
.\.venv\Scripts\python.exe -m pip install -r mechanical\requirements.txt -r mechanical\analysis\requirements.txt

# 3. 验证运动学与布局约束，并生成网页预览
node mechanical\src\rig.js
.\.venv\Scripts\python.exe mechanical\src\layout_check.py
$env:PREVIEW = "1"
.\.venv\Scripts\python.exe mechanical\src\build.py

# 4. 生成原厂 HX-08LCM 舵机替换（hx-oem）与安装评审/左前腿爆炸图（hx-fit）
# 项目已内置 mechanical\cad\vendor\HX-08LCM.stp，无需设置 HX08_STEP
Remove-Item Env:PREVIEW -ErrorAction SilentlyContinue
$env:HX08_OEM = "1"
.\.venv\Scripts\python.exe mechanical\src\build.py
Remove-Item Env:HX08_OEM -ErrorAction SilentlyContinue
$env:HX08_FIT = "1"
.\.venv\Scripts\python.exe mechanical\src\build.py
```

> 若系统未安装全局 Node.js，可在 `.venv` 中安装 `nodejs-wheel-binaries` 并将 `.\.venv\Lib\site-packages\nodejs_wheel\node.exe` 复制到 `.\.venv\Scripts\node.exe` 后激活环境（`.\.venv\Scripts\Activate.ps1`）使用。

只有总体布局和硬件尺寸已经确认后，才运行完整构建；若在同一个 PowerShell 会话中曾设置过 `PREVIEW`，需先清除环境变量：

```powershell
Remove-Item Env:PREVIEW -ErrorAction SilentlyContinue
.\.venv\Scripts\python.exe mechanical\src\build.py
.\.venv\Scripts\python.exe mechanical\src\profiles.py
```

完整构建会覆盖 `mechanical/cad/assemblies/` 和 `mechanical/cad/parts/` 下的源码输出。分析脚本和左前腿精细草案保留为后续阶段工具，不是当前总体布局迭代的默认步骤。

## 当前设计边界

当前模型用于查看比例、硬件包络、姿态和空间约束，仍不能直接作为加工放行图纸。HX-08LCM 的输出轴偏置、舵盘 PCD、花键细节和线束连接器包络仍有待实物或官方工程图确认；这些项目统一记录在 [硬件尺寸不确定项](docs/design/hardware-measurement-gaps.md)。
