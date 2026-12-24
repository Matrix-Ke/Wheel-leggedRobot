# 硬件尺寸不确定项与待确认数据

本文档集中记录网络资料无法确认、不同来源存在冲突，或必须通过实物测量才能确定的硬件尺寸。这里的参数不得直接视为加工尺寸；在进入精细 STEP、工程图或量产结构前，必须由用户提供明确尺寸、官方工程图或实物测量结果。

## 1. HX-08LCM 舵机

官方公开尺寸图可以确认主体高度、总体舵盘高度、外部长度、主体宽度参考、安装耳孔距和舵盘外径；官方的 [Large U-shaped bracket 图](https://cdn.shopify.com/s/files/1/0084/2799/5187/files/HX-08LCM-13-2-1.jpg?v=1793181432) 和 [Small U-shaped bracket 图](https://cdn.shopify.com/s/files/1/0084/2799/5187/files/HX-08LCM-13-2-2.jpg?v=1793181432) 还给出了两种支架包络和部分孔径；[Packing List 图](https://cdn.shopify.com/s/files/1/0084/2799/5187/files/HX-08LCM-13-4.jpg?v=1793175876) 标示随附 servo cable 长度为 85 mm。以下项目仍无法从公开资料可靠确认。

**Table 1 — HX-08LCM unresolved dimensions**

| Parameter | Current assumption | Evidence status | Required confirmation |
|---|---:|---|---|
| 双端轴线、耳片、舵盘 | 见 1.2 | 已核对用户提供的 STEP | 待核对实物批次、螺纹、公差及装配方向 |
| 中心接口及花键 | 凸台按 Ø7 包络 | 两侧内孔有不同台阶 | 实测花键、锁紧件及有效啮合长度 |
| Connector envelope | Unknown | Official packing-list image confirms an 85 mm servo cable but not the plug dimensions | Measure plug length, width, height and minimum bend radius |
| Servo cable length | 85 mm | Confirmed in official packing-list image | Confirm whether 85 mm is the supplied cable length for the purchased batch |
| Cable exit direction | Unknown | Product images are insufficient for a clearance envelope | Provide cable exit side, connector orientation and bend direction |
| Cable bend radius | Unknown | No cable/connector drawing found | Measure minimum bend radius under the intended routing constraint |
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

## 2. 其他硬件包络

这些项目目前只是总体布局占位值；网络搜索没有得到足以用于加工的确定型号或尺寸。

**Table 2 — Other hardware measurement gaps**

| Component | Current placeholder | Required user input |
|---|---|---|
| Wheel motor | `12 × 32 × 12 mm` envelope | Exact motor model, body dimensions, shaft diameter, shaft length and connector envelope |
| Wheel hub / bearing stack | `6000-2RS` envelope | Actual bearing model, wheel hub drawing and axle shoulder dimensions |
| Main controller | `65 × 36 × 4 mm` envelope | Exact controller board model, connector positions and mounting-hole drawing |
| Battery | `70 × 35 × 21 mm` envelope | Actual battery dimensions, cable exit and retention method |
| Camera | `28 × 24 × 18 mm` envelope | Exact camera model, lens protrusion, connector and FOV |
| 8×8 depth ToF | `14 × 20 × 8 mm` envelope | Exact module model, optical window, connector and FOV |
| DC/DC and power protection | Not modelled | Module dimensions, heat dissipation and cable routing |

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
