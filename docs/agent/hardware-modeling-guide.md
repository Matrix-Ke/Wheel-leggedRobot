# Agent 硬件建模与核对指南

本文件与 [`hardware-spec.json`](hardware-spec.json) 共同作为 **AI Agent 执行 CAD 建模、参数修改、干涉核对和 BOM 审查的唯一结构化入口**。人类读者请优先查阅 [`docs/design/hardware.md`](../design/hardware.md)。

## 1. 读取与修改铁律

1. **先查后改**：凡涉及新增硬件、修改外形/安装孔位/紧固件/坐标系或新建 CAD 零件，必须先读取 [`hardware-spec.json`](hardware-spec.json) 与 [`docs/design/hardware-measurement-gaps.md`](../design/hardware-measurement-gaps.md)。
2. **禁止捏造未确认尺寸**：`status` 为 `placeholder-unconfirmed` 的硬件（当前为 `wheel_motor` 与 `wheel_bearing_hub`）只能保留为半透明占位包络（命名含 `_envelope`），**不得输出为加工放行 STEP 或工程图**。
3. **五处同步更新**：只要新增或修改任意硬件参数，必须同步更新：
   - [`docs/agent/hardware-spec.json`](hardware-spec.json)（结构化真源）；
   - [`docs/agent/hardware-modeling-guide.md`](hardware-modeling-guide.md)（若涉及坐标系、走线或建模约定变化）；
   - [`docs/design/hardware.md`](../design/hardware.md)（面向仓库使用者的硬件参数手册）；
   - [`docs/design/hardware-measurement-gaps.md`](../design/hardware-measurement-gaps.md)（更新确认状态、来源日期或登记新待测项）；
   - [`mechanical/src/params.json`](../../mechanical/src/params.json)（驱动 CAD 与网页生成的参数文件）。
4. **改完必跑核对**：每次更新硬件参数后，必须运行独立校验脚本：
   ```bash
   .venv/bin/python mechanical/src/verify_hardware_spec.py
   ```
   （Windows PowerShell：`.\.venv\Scripts\python.exe mechanical\src\verify_hardware_spec.py`）。

## 2. 坐标系与模型基准速查

### 2.1 整机坐标系
- 机头朝 **`+X`**，左侧为 **`+Y`**，上方为 **`+Z`**；单位 `mm`、角度 `deg`。
- 机身托盘 `tray`：`154 × 40 × 2 mm`，顶面在 `Z = -8.0`，中心 `(0, 0, -9.0)`。
- 上层电源板支架 `pwr_deck_plate`：`62 × 51 × 2 mm`，中心 `(-18.0, 0, 44.0)`（顶面 `Z = 45.0`）。
- 安装评审模式（`HX08_FIT=1`）中，所有 `group == 'head'` 且不以 `fix_` 开头的零件都会在 `build.py:add()` 中沿 `+X` 自动平移 `+24.16 mm`（`fixture.headExtension`）。给头部新增硬件或支架时务必注意此偏移。

### 2.2 HX-08LCM 舵机局部坐标系（原厂 STEP）
- 内置文件路径：`mechanical/cad/vendor/HX-08LCM.stp`（纯 ASCII 路径，SHA256 `5316d73fc874acca399bdc2ac98f18ce36c7543775c663183b97381596be50d7`，共 28 个实体）。
- `oem_preview.py` 将原厂 STEP 偏移 `(-5.3324, -74.5929, 36.9456)` 后归零到局部基准：
  - **Z 轴**：主/副输出轴共线；**`+Z`** 朝薄金属舵盘（主盘，外平面 `+17.16`，端面 `+19.16`），**`-Z`** 朝厚金属舵盘（副盘，外平面 `-17.16`，端面 `-19.21`）。
  - **Z = 0**：上下两排安装耳片中面（两排耳片中心分别在 `Z = ±9.75`，厚 `2.0`，外表面 `Z = ±10.75`）。
  - **`+X`**：朝壳体长端（近轴端 `-5.84`，远轴端 `+17.16`；远轴耳孔 `X = +14.66`，近轴耳孔 `X = -3.34`，孔距 `18 × 16`）。
  - **`±Y`**：双侧 **MX1.25 3P** 串联母座开口方向，中心 **`(1.54, ±6.00, -6.90)`**，开口 `5.70 × 3.30`，单侧插头+弯折净空按 **`9.5 mm`** 预留（`Y = ±6.0 → ±15.5`）。

### 2.3 15 轴接口朝向与走线约束

| 关节组 | 数量 | 闭孔座类型 | 舵盘紧固件 | MX1.25 3P 双口朝向（父系） | 建模/走线硬约束 |
|---|---:|---|---|---|---|
| `FL/FR/HL/HR roll` | 4 | `base` + `foot` | `M2×4`（2 mm 叉板） | `±Z`（上下） | **后髋 `HLroll/HRroll` 必须走朝上 `+Z` 口**，朝下 `-Z` 口在警觉姿态靠近轮电机包络 |
| `FL/FR/HL/HR upper` | 4 | `hip` | `M2×5`（3 mm 上臂） | `±X`（前后） | `upper.horn_pin` 须在单腿离线子装配阶段拧紧（上车后受侧摆舵机/肩胛板遮挡） |
| `FL/FR/HL/HR lower` | 4 | `long` | `M2×8`（3 mm 小腿 + 3.5 mm 隔环） | `±X`（前后） | 上臂膝端避让孔 `Ø14.0` 让开 `Ø13.0` 隔环；大腿中心距 `64 mm`，85 mm 原配线接近上限 |
| `yaw` | 1 | `base` + `foot` | `M2×4` | `±Y`（左右） | 基座 `[118, 0, 36]`，偏航/俯仰/侧倾轴距统一 `44 mm` |
| `nod` | 1 | `cross` | `M2×4` | `±Z`（上下） | 双向叉片避让颈部线束 |
| `head` | 1 | `cross` | `M2×4`（仅前端单盘） | `±Y`（左右） | 后盘留空，头部前移 `+24.16 mm` |

## 3. 代码模块与数据流映射

| 文件 | 职责 | 建模注意事项 |
|---|---|---|
| `docs/agent/hardware-spec.json` | 硬件全量结构化规格真源 | 每次硬件增删改先改此处 |
| `mechanical/src/params.json` | CAD/运动学/网页构建参数 | 与 `hardware-spec.json` 保持字段一致 |
| `mechanical/src/wonderduck_parts.py` | 5 项 WonderDuck 精细 B-rep + 3 个 CNC 支架 | 精细实体命名 `wd_*`（不透明且可随硬件按钮切换）；支架与外设间须留 `0.2–0.4 mm` 装配间隙，确保 FCL 零静态干涉 |
| `mechanical/src/fixtures.py` | 15 轴闭孔座、叉板、隔环、230 颗 M2 螺钉 | 闭孔座外棱应用安全 `C0.3` 倒角；耳钉 `M2×6`，舵盘钉 `M2×4 / M2×5 / M2×8` |
| `mechanical/src/oem_preview.py` | 原厂 HX-08LCM STEP 导入与装配导出 | 必须保留 SHA256 校验与 Windows 非 ASCII 路径回退（`_import_step` / `_export_step`） |
| `mechanical/src/build.py` | 整机模型与三套网页生成器 | 统一 `encoding='utf-8'`；`HX08_OEM=1` / `HX08_FIT=1` 自动使用 `cad/vendor/HX-08LCM.stp` |
| `mechanical/src/verify_hardware_spec.py` | 独立硬件规格一致性校验器 | 校验 `hardware-spec.json` ↔ `params.json` ↔ 内置 STEP SHA256 ↔ 文档存在性 |
| `mechanical/src/assembly_audit.py` | 230 颗螺钉扳手通道审计 & 评审单件 STEP 导出 | `--audit` 要求 `peripheralStaticCollisions == []` 且 `stagedAssemblyBlockedCount == 0` |
| `mechanical/src/check_fit.js` | 全行程 5,159 混合姿态 + 2,358 单轴回归 | 任何 `_envelope` 静态碰撞或限位内运动接触都会直接失败 |

## 4. 跨平台（Windows + Linux）编码与资产约束

- **UTF-8**：所有 Python 读写文本必须显式传 `encoding='utf-8'`，面向 stdout 输出 JSON 的脚本须调用 `sys.stdout.reconfigure(encoding="utf-8")`。
- **二进制 STEP**：`.gitattributes` 已标记 `*.step` / `*.stp` 为 `-text -diff -merge`，新增原厂 STEP 资产必须使用 **纯 ASCII 路径** 置于 `mechanical/cad/vendor/` 下，防止 Windows OpenCASCADE 路径解码与 `autocrlf` 破坏校验和。
- **构建回归顺序**：修改硬件或结构后按以下顺序验证：
  1. `.venv/bin/python mechanical/src/verify_hardware_spec.py`
  2. `.venv/bin/python mechanical/src/layout_check.py`
  3. `PREVIEW=1` / `HX08_OEM=1` / `HX08_FIT=1` 构建 `mechanical/src/build.py`
  4. `PYTHONPATH=/tmp/wqr-fcl python3 mechanical/src/assembly_audit.py --audit`
  5. `sweep.py --mixed` + `--mixed --axes` + `node mechanical/src/check_fit.js`
