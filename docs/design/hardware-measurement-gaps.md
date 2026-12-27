# 硬件尺寸不确定项与待确认数据

本文档集中记录网络资料无法确认、不同来源存在冲突，或必须通过实物测量才能确定的硬件尺寸。这里的参数不得直接视为加工尺寸；在进入精细 STEP、工程图或量产结构前，必须由用户提供明确尺寸、官方工程图或实物测量结果。

## 1. HX-08LCM 舵机

官方公开尺寸图可以确认主体高度、总体舵盘高度、外部长度、主体宽度参考、安装耳孔距和舵盘外径；官方的 [Large U-shaped bracket 图](https://cdn.shopify.com/s/files/1/0084/2799/5187/files/HX-08LCM-13-2-1.jpg?v=1793181432) 和 [Small U-shaped bracket 图](https://cdn.shopify.com/s/files/1/0084/2799/5187/files/HX-08LCM-13-2-2.jpg?v=1793181432) 还给出了两种支架包络和部分孔径；[Packing List 图](https://cdn.shopify.com/s/files/1/0084/2799/5187/files/HX-08LCM-13-4.jpg?v=1793175876) 标示随附 servo cable 长度为 85 mm。以下项目仍无法从公开资料可靠确认。

**Table 1 — HX-08LCM unresolved dimensions**

| Parameter | Current assumption | Evidence status | Required confirmation |
|---|---:|---|---|
| 双端轴线、耳片、舵盘 | 见 1.2 | WonderDuck-confirmed（STEP 名义值，2026-12-23） | 待核对实物批次公差及装配方向 |
| 耳片嵌件与舵盘螺纹 | `M2` 机丝（官方配 `M2×3` 圆头×16）；中心锁紧 `M2.3×4` 圆头×1；25T 金属齿 | WonderDuck-confirmed（手册 §1.4 & §2，2026-12-25） | 实测嵌件抗拔与紧固力矩；手册 §1.3 0° 示意为 `+` 排布而 STEP 为 45° 对角，装机前核对花键相位 |
| 中心接口及花键 | 25T 花键 + `M2.3×4` 中心锁紧螺钉；凸台按 Ø7 包络 | WonderDuck-confirmed（齿数与中心螺钉，2026-12-25） | 实测花键配合公差、副盘承载能力及有效啮合长度 |
| Connector envelope | 双侧 **MX1.25 3P** 母座，开口 `5.70 × 3.30 mm`；单侧插头+弯折预留 `9.5 mm` | WonderDuck-confirmed（手册 §2 + STEP solids 17–24，2026-12-25） | 手册 §1.3 图示（`SIG/VIN/GND`）与下表（`GND/VIN/SIG`）左右相反，且 STEP 针距为 `1.50 mm`；上电与加工前须实测插头外壳及线序 |
| Servo cable length | 85 mm（MX1.25 3P 对接线） | WonderDuck-confirmed（手册 §1.4 & §2，2026-12-25） | 85 mm 足够侧摆→髋俯仰及颈部串联；髋→膝（64 mm）接近上限，机身电源板→四髋（85–110 mm）需加长 MX1.25 3P 线束 |
| Cable exit direction | 双侧 `±Y` 串联出线，中心 `(1.54, ±6.00, -6.90)` mm（壳体下段 `±Y` 凹槽内） | WonderDuck-confirmed（手册 §1.3 图 + STEP solids 17–24，2026-12-25） | FCL 复核 `HLroll` 朝下（`-Z`）口在警觉姿态靠近轮电机包络，后髋侧摆总线统一走朝上（`+Z`）口 |
| Cable bend radius | 按插头外伸 `4.5 mm` + 弯折 `5.0 mm`（合计 `9.5 mm`）做净空筛选 | Layout assumption（待实物复核） | 实测 MX1.25 3P 线缆在 90° 走线下的最小弯折半径 |
| Servo body corner radii | Placeholder | Public drawing does not specify all radii | Measure or provide CAD drawing before tight nesting |
| Large U-shaped bracket envelope | 36.3 × 20 × 18 mm | Confirmed in official bracket drawing; sheet thickness is 1.0 mm | Confirm the bracket variant supplied with the purchased servo |
| U-bracket mounting holes | Ø2.2 mm; one shown 10.0 mm pattern dimension | Confirmed in official bracket drawing, but full datum/tolerance is not shown | Confirm hole center coordinates and tolerance on the received bracket |
| U-bracket center clearance | Ø7.2 mm placeholder from official drawing label | Drawing identifies the diameter but not the complete shaft/washer stack | Confirm clearance against the selected horn/shaft hardware |
| Small U-shaped bracket envelope | 23.8 × 19.9 × 8.8 mm; sheet thickness 1.0 mm | Confirmed in official small-bracket drawing | Confirm which bracket variant is included with the purchased servo |
| Small U-bracket hole pattern | Ø2.2 mm holes; 16.0 mm shown between the upper mounting features | Confirmed nominally, but complete datum/tolerance is not shown | Confirm hole center coordinates and tolerance on the received bracket |

### 1.1 公开 3D 文件交叉核对

Hiwonder 的 `wonderduck_hardware` 仓库公开了 45 个 WonderDuck 结构件 STL，其中包含 `*_servo_horn.stl`、U 形支架和舵机连接件，但没有 HX-08LCM 舵机本体 STEP、轴系工程图或 PCD 标注。STL 是整机配合件，不足以单独确认舵机输出轴偏置或原厂舵盘 PCD；本轮没有从 STL 推断出新的确认尺寸。

### 1.2 本地 HX-08LCM 装配模型复核（2026-12-23）

来源为用户提供的 WonderDuck/4 硬件资料下「3 舵机通信协议手册及图纸/图纸/HX-08LCM舵机.stp」。两份同名及带 (1) 后缀的文件 SHA256 均为 `5316d73fc874acca399bdc2ac98f18ce36c7543775c663183b97381596be50d7`。以下单位为 mm，仅确认模型名义值，实物未测。

| 项目 | STEP 证据与布局取值 | 待复核 |
|---|---|---|
| 基准 | 轴线 X=-5.332、Y=-74.593，取两排耳片中面之间 Z=36.946 为零。两端同轴，距壳体短端 5.84，距耳孔阵列中心 5.66 | 装机时核对轴端朝向，暂以薄盘为 +Z 主端 |
| 外形 | 壳长 23，中段宽 13.3，耳宽 20。壳体主要平面相距 27.5，局部凸起另计。含舵盘总长 23.66，轴向 38.37 | 与公开图 24、38 有差别，装机前核对边界和圆角 |
| 耳片 | 厚 2，中心 Z=±9.75，孔距 18×16。嵌件两面开口 Ø1.5 和 Ø2 | 未确认螺纹、深度和锁附方向，不按 Ø2 通孔加工 |
| 双侧舵盘 | Ø13，外平面 Z=±17.16，盘厚 2.16 / 3.01，端部到 +19.16 / −19.21。四孔相对坐标 (±3.536, ±3.536)，PCD 10，模型孔 Ø1.6 | 螺纹规格及装配相位待核。单独的「金属舵盘.stp」含两件 Ø20，未选用 |
| 膝部安装片 | 按远端耳孔试排双侧叉片，为避免孔边薄壁暂按 2.2 宽内开口槽筛选，壳体单侧留 0.2 | 开槽夹持只作占位，需确认防脱、螺纹、工具空间、紧固件及抗扭强度 |
| 膝部叠层 | 拟按每侧 0.5 板间隙、Ø14 避让及 Ø13 转接环筛选 | 核对转接件锁附、轴向游隙、螺钉头、肩胛及轮端间隙，重新校核剩余孔边强度 |
| 线束 | 装配未给完整带线插头和弯曲路径 | 继续用占位包络，不据此判定走线通过 |

### 1.3 安装与行程筛选（2026-12-24）

本轮按 1.2 所列原厂 STEP 设计闭孔座，替代开口槽。下列数值属于候选件包络，不是对实物螺纹的确认。仅生成装配评审模型。

| 部位 | 暂定建模条件（mm） | 加工前需确认 |
|---|---|---|
| 壳体 | 远轴侧四耳，中心 (14.66, ±8, ±10.75)，外侧装入。暂试 Ø2.2 闭孔、低头 Ø3.6 × 1.3，M2×6 候选，座外表面 ±15.5 | 耳孔螺纹、旋入方向、有效深度、塑料圆角和嵌件抗拔。Ø1.5 与 Ø2 开口无法确定牙型 |
| 输出 | PCD 10 四孔，Ø2.2 过孔及 Ø7.2 中央避让。候选 M2 低头，头部 Ø3.6 × 1.3。螺纹段用小径占位 | 舵盘牙型、相位、可用旋入深度、主副盘同心度及副盘是否可承载。核对最薄孔间壁与头部支承面 |
| 座与骨架 | 试排双侧紧固、连接桥和一体端座，候选 M2，通孔 Ø2.2 | 复核沉头或低头规格、装配工具路径、倒角、有效边距、防松和强度 |
| 运动 | 按预览八个控制量和五姿态筛选 | 舵机实物零位、机械及固件限位、线缆弯曲与插拔包络、弹性挠度均待确认。未将 360° 编码范围当装机行程 |

### 1.4 WonderDuck 整机硬件资料核对（2026-12-25）

用户确认本机全部通用硬件均基于本地 WonderDuck 套件（`/home/kkmatrix/具身智能/WonderDuck/`）。本次核对了以下官方来源：

- `1.教程资料/1 使用手册.pdf`（§1.6 硬件组成）与 `附录/头部SD卡更换教程.pdf`；
- `4 硬件资料/SCH_Wonderduck-EXP_V1.0(1).pdf` 与 `Wonderduck-PWR_V.0.pdf`；
- `4 硬件资料/HX-08LCM双轴磁编码舵机/.../1.HX-08LCM磁编码总线舵机使用手册.pdf`、`HX-08LCM基本参数.xlsx`、`HX-08LCM舵机.stp`；
- `3 源码资料/wonderduck-main.zip`（`mediad/src/camera.rs`、`kinematics/src/tof.rs`、`tof/src/sensor.rs`、`robotd/assets/identified-robot.xml`）；
- `2 软件工具/5 模型训练工程包/wonderduck_rl/.../wonderduck/meshes/`（`p_trunk_base_06/11.obj`、`p_head_roll_02/03/10/11/12.obj`）。

核对结论：

1. **HX-08LCM 紧固件**：官方清单配 `M2×3` 圆头机械螺丝 ×16（面向 1 mm 官方支架）及 `M2.3×4` 中心锁紧螺钉 ×1，确认耳片嵌件（厚 2.0 mm）与双侧金属舵盘（主盘 2.16 mm / 副盘 3.01 mm）均为 **M2 机丝**。按 Fenrir `hx-fit` 夹持厚度，调整为标准商业长度：耳座 `M2×6`（旋入 1.25 mm）、2 mm 叉板舵盘 `M2×4`（旋入 2.0 mm）、3 mm 上臂舵盘 `M2×5`（旋入 2.0 mm）、6.5 mm 小腿+隔环舵盘 `M2×8`（旋入 1.5 mm）；CadQuery 实体求交确认与原厂舵机壳体交叠体积均为 `0.000 mm³`。
2. **HX-08LCM 接口与走线**：双侧 `±Y` 为 **MX1.25 3P** 串联母座，中心 `(1.54, ±6.00, -6.90)` mm，与 `hx-fit` 闭孔座（`X ≥ 12.16 mm`）净距 `7.77 mm`。按单侧 `9.5 mm` 插头+弯折净空复核五姿态，29/30 端口无碰撞，仅 `HLroll` 朝下（`-Z`）端口在警觉姿态靠近 `HLlower.wheelMotor_envelope`，故后髋侧摆总线统一走朝上（`+Z`）端口。
3. **电子件与传感器**：电池、RK3566+EXP 主控叠层、Wonderduck-PWR 电源板、IMX219 8MP 相机（62° HFOV）和 VL53L8CX/L5CX 8×8 ToF（45°×45° FOV）均已由 WonderDuck 官方文档、原理图与 CAD 网格确认并同步至 `params.json` 和网页预览。
4. **未包含在 WonderDuck 中的部件**：WonderDuck 为双足机器鸭，不含轮端驱动电机和车轮轴承；`wheelMotor`、`6000-2RS` 与轮毂叠层仍为占位包络，须待用户提供轮端电机与轮毂选型后再更新。

## 2. 其他硬件包络

以下表格汇总 WonderDuck 核对后的已确认尺寸及剩余待实测/待选型项。

**Table 2 — Other hardware status and measurement gaps**

| Component | Model & current envelope | Evidence status | Remaining confirmation |
|---|---|---|---|
| Battery | WonderDuck `7.4V 2200mAh 10C` 2S LiPo，`65.0 × 36.0 × 18.0 mm`，约 `0.11 kg`，XT30 接口 | WonderDuck-confirmed（手册 §1.6 + `p_trunk_base_06.obj` + `Wonderduck-PWR_V.0.pdf`，2026-12-25） | 复核出线端弯折空间及 8.4V 2A `DC5.5×2.5` 充电口操作空间 |
| Main controller | `Hiwonder RK3566 Core_Board` + `Wonderduck-EXP V1.0` 叠层，双板各 `69.5 × 35.0 × 1.6 mm`，4×Ø3.2 安装孔距 `63.5 × 29.0 mm`，12.3 mm 尼龙柱叠高，总包络 `69.5 × 35.0 × 22.0 mm`，约 `0.055 kg` | WonderDuck-confirmed（手册 §1.6 + SD 卡教程 + `SCH_Wonderduck-EXP_V1.0` + `p_head_roll_10/11.obj`，2026-12-25） | 复核扩展板顶部插接后的实际高度，以及主控置于机身托盘时头部相机 MIPI-CSI 排线过颈长度（或改置于头部） |
| Power / DC-DC / Servo board | `Wonderduck-PWR V1.0`（AT32 控制器 + 背部 SPI IMU + DC-DC 5V + XT30 + DC5.5×2.5 + SW1 + 9 路舵机口），PCB 本体 `54.4 × 50.5 × 1.6 mm`，总包络 `61.4 × 50.5 × 23.1 mm`，约 `0.045 kg` | WonderDuck-confirmed（手册 §1.6 + `Wonderduck-PWR_V.0.pdf` + `p_trunk_base_11.obj`，2026-12-26 已替换为精细 B-rep） | 实测电源板 PCB 固定孔坐标并补全 `pwr_deck_plate` 精确孔位 |
| Camera | WonderDuck `IMX219` 800W 像素模组 + ~3.05 mm M12 镜头，`17.2 × 25.1 × 24.1 mm`（含 Ø14 镜头深 17.15 mm，4×Ø2.2 孔 `Y=±10.5, Z=-10/+4`），HFOV `62°`（标定 62.2°），MIPI-CSI 接口 | WonderDuck-confirmed（手册 §1.6 + `mediad/src/camera.rs` + `p_head_roll_02.obj`，2026-12-26 已替换为精细 B-rep + `head_sensor_mount`） | 复核过颈 MIPI-CSI 排线长度方案（机身主控 vs 头部主控） |
| 8×8 depth ToF | `ST VL53L8CX / VL53L5CX` 8×8 ToF 模组，`3.0 × 20.0 × 11.0 mm`（2×Ø2.2 孔 `Y=±7.16 mm`），视场 `45° × 45°`，I2C4 接口，标称最远 `4000 mm`（预览锥体 `250 mm`） | WonderDuck-confirmed（手册 §1.6 + `tof/src/sensor.rs` + `kinematics/src/tof.rs` + `p_head_roll_03.obj`，2026-12-26 已替换为精细 B-rep + `head_sensor_mount`） | 复核保护窗/外壳开孔防串扰距离及 I2C4 过颈线束 |
| Speaker (optional) | WonderDuck 腔体扬声器，`20.5 × 30.8 × 8.0 mm`，接 `Wonderduck-EXP` `PA_OUT+/PA_OUT-` | WonderDuck-confirmed（手册 §1.6 + `p_head_roll_12.obj`，2026-12-25） | 暂未在 Fenrir 整机占位中布放，需要音效时再指定机身或头部安装位 |
| Wheel drive (`HX-08LCM` ×4) | 复用 4 台 `HX-08LCM`（`CLOSED_LOOP_MOTOR_MODE=1`），内侧 `Y=±41.32 mm` + `Ø13` 驱动轴套穿小腿 `Ø14` 孔直驱轮毂（2026-12-27 确认，整机统一 19 台舵机） | WonderDuck-confirmed（`HX_08LCM_Def.h` + `HX-08LCM.stp`，2026-12-27） | 实机验证 `REG_MODE=33` 写 `1` 连续旋转及 5 分钟轻载温升 |
| Wheel hub / outboard support | 内侧直连 `Ø13` CNC 轮毂轴套（4×M2×5），外侧 `Ø8` 支撑短轴配小腿 `Ø10.4` 孔（双剪承重） | Pre-production review（2026-12-27） | 单腿试装确定外侧法兰衬套/微型轴承最终型号 |

### 2.1 BL3206 轮足候选（2026-12-27，资料核对，未选型、未实测）

[陆吾执行器对照表](https://wiki.xgorobot.com/kb/common-resources/res_zh_actuators_overview)及[型号页](https://wiki.xgorobot.com/kb/common-resources/res_zh_motor_bl3206)均将 XGO-mini2SW 对应到 BL3206。[Kpower 规格书 v2025.10.10](https://wiki.xgorobot.com/uploads/downloads/hardware/actuators/BL3206_HubMotor_Datasheet_v2025.10.10.xlsx)的参数表写 BL3206，页眉写 BL40612。[陆吾 BL4012 页面](https://wiki.xgorobot.com/kb/common-resources/res_zh_motor_bl4012)将 BL40612 列为 BL4012 的别名。两款电机分开记录，BL3206 按参数表及 mini2SW 整机几何核对。

| 核对项 | 资料读数或推算（mm） | 待确认事项 |
|---|---|---|
| 电机本体 | 外径 Ø38 ±0.1，外壳轴向宽度 9.7（+0.2/−0.1），板侧外径 Ø35.2 | 不含轮胎，插座及带线插头未给完整包络 |
| 轴向总长 | 侧视图标作 `Ø16 ±0.2`，直径符号与尺寸线方向冲突。STEP 从凸台安装面至转子外端面为 16.0，板面至凸台面 1.5 | 名义长度有几何佐证，公差需厂家澄清。STEP 外圈件 #1798279 内侧端面至转子最外端跨 +6.0～+16.0，约 10.0，与图示 9.7 的基准是否相同待复核 |
| 背面安装 | 图示 3 × M2.5。STEP 证实 PCD Ø20.5、均布 120°，相邻孔距 17.754。凸台内外边界 Ø14.2 / Ø26，图示宽 5.4 | 待复核孔位公差、有效牙深及最大旋入量。凸台突出量 1.5 不代表牙深 |
| 插座 | STEP 插座约 8.9 × 4.1 × 4.7（切向、径向、轴向），轴向跨 −3.2 至 +1.5。含插座电机轴向占用 19.2 | 待实测带线插头、拔插方向、弯曲半径与支架避让 |
| 轮侧 | STEP 转子外端 4 孔 PCD Ø24，90° 均布。轮盖内圆柱 Ø38.2，胎座 Ø40。轮胎约 Ø45.18 × 10.50，外盖最外点 +20.95，含插座和外盖轴向约 24.15 | 外端孔螺纹、轮胎固定方式、外侧支承能力及允许载荷未知。四孔不可直接认作承载接口 |
| 数据边界 | [陆吾 URDF](https://github.com/LuwuDynamics/luwu_description/blob/main/mini2sw_description/urdf/mini2sw.urdf)以 Ø44 × 8、60 g 圆柱简化轮组，规格书电机为 55 g。前期外观图沿用本项目 Ø62 × 23 轮胎 | 这三组数据对应不同对象。实物完整轮组质量、带胎外径及装配偏差待测 |

**STEP 核对方法**　[陆吾 XGO-mini2SW 整机 v2026.09.18](https://wiki.xgorobot.com/xgo/kb/zh-mini2sw/xgo-mini2sw-resource-d68666b21dca82a6def15eb65)，MD5 `a9249fe0ee472c86748234a64660453e` 与官网一致。对「轮足腿装配」实例 #1798276～#1798290 应用装配变换，以 #1798283 凸台端面为轴向零点，沿轮轴向外为正。用 #1798277 转子圆柱确定轴心，#1798284 为插座，#1798285 为外盖，#1798286 为轮胎。胎径按胎面网格相对轴线最大半径的两倍估算。排除腿板和线束。装配文件未直接标出 BL3206 料号，不能代替单件受控图纸。

只供候选包络比较。现有 HX-08LCM 轮驱基线不变。

### 2.2 与 BL4012（BL40612）比较时的尺寸边界（2026-12-27，仅资料对照）

[陆吾 BL4012 规格书第 2 页](https://wiki.xgorobot.com/uploads/downloads/hardware/actuators/BL4012_HubMotor_Datasheet_v2024.07.pdf#page=2) 的 20.7 mm 从背面安装凸台量至转子外端面，未标出插座最高点和接线后所需空间。比较时应对应 BL3206 的 16.0 mm。两款背面三孔公称位置相同，支架与插座、板边和转子间的间隙尚未验证。未核对 BL4012 配套轮圈、轮胎及外盖的装配尺寸，不能据此认定可直接换装。未纳入项目硬件选型。

## 3. 使用规则

1. 任何网络资料如果无法确认完整尺寸、基准或公差，必须先登记在本文档，不能直接写入精细零件几何。
2. 参数文件中的不确定值必须标记为 `placeholder`、`assumption` 或等效状态，并与本文档条目保持一致。
3. 如果不同来源给出冲突数据，保留各来源和冲突说明，不得静默选择一个数值。
4. 在用户提供明确尺寸前，只能用于硬件包络、总体布局、运动范围和粗略干涉检查。
5. 用户确认尺寸后，应在本文档把对应条目的 `Evidence status` 更新为 `User-confirmed`，同时记录确认日期和来源。
6. 在未完成关键尺寸确认前，不得把对应结构输出为加工放行 STEP 或工程图。

## 4. 用户提供数据的建议格式

优先提供以下任一形式：

- 官方带尺寸标注的 PDF、DWG、STEP 或机械图；
- 实物正交照片，并附卡尺读数和测量基准；
- 一份包含轴心、孔中心、安装面和线束出口的尺寸表；
- 对于舵机，至少需要主/副轴中心、轴径/花键、舵盘孔 PCD、安装耳孔径、耳片厚度和线束包络。

收到用户数据后，先更新本文档，再同步 `mechanical/src/params.json` 和网页包络模型。
