# 硬件包络与总体布局约束

本阶段只锁定硬件包络、安装占用空间和传感器预留视场，不生成新的精细零件 STEP。网页预览中的半透明对象是布局约束模型，后续可直接替换为实测尺寸。

## 当前硬约束

**Table 1 — Hardware envelope constraints**

| Component | Envelope (mm) | Local position / rule | Status |
|---|---:|---|---|
| HX-08LCM servo | 壳体主要区段 23 × 13.3 × 27.5，耳宽 20，总跨 38.37 | 双侧盘面 ±17.16，25T 金属齿，M2 耳/盘螺纹 | [WonderDuck STEP + 手册](hardware-measurement-gaps.md) |
| HX-08LCM U-bracket | Large option 36.3 × 20 × 18; small option 23.8 × 19.9 × 8.8 | Optional mounting envelope shown with each servo | Reserved |
| HX-08LCM servo cable | 双侧 `±Y` MX1.25 3P 母座，单侧 `5.7 × 9.5 × 3.3` 插头+弯折净空，原配线长 85 mm | 中心 `(1.54, ±6.00, -6.90)`，后髋侧摆走朝上口 | [WonderDuck 手册 + STEP](hardware-measurement-gaps.md) |
| Battery (`7.4V 2200mAh 10C`) | `65.0 × 36.0 × 18.0`（~0.11 kg，XT30） | Body tray, center `(-39, 0, 2.0)` | WonderDuck-confirmed |
| Main controller (`RK3566 + EXP`) | `69.5 × 35.0 × 22.0`（~0.055 kg，4×Ø3.2 孔距 `63.5 × 29.0`） | Body tray, center `(36, 0, 4.0)` | WonderDuck-confirmed |
| Power board (`Wonderduck-PWR V1.0`) | `61.4 × 50.5 × 23.1`（~0.045 kg，AT32 + 背部 IMU + DC-DC 5V + 9 路舵机口） | Upper deck, center `(-18, 0, 57.5)` | WonderDuck-confirmed |
| Wheel motor | `12 × 32 × 12` | 每条小腿内侧，随板间距调整 | Placeholder（WonderDuck 无轮电机） |
| Main camera (`IMX219 8MP`) | `17.2 × 25.1 × 24.1`（4×Ø2.2 孔 `Y=±10.5, Z=-10/+4`） | Head, center `(50, 0, -1.0)` + CNC 传感器支架; HFOV `62°` | WonderDuck-confirmed（精细 B-rep） |
| 8×8 depth ToF (`VL53L8CX/L5CX`) | `3.0 × 20.0 × 11.0`（2×Ø2.2 孔 `Y=±7.16`） | Head, center `(65, 0, 4.5)` + CNC 传感器支架; FOV `45° × 45°` | WonderDuck-confirmed（精细 B-rep） |

`layout_check.py` 当前检查以下项目：舵机总数、电池和主控是否落在车身托盘 XY 范围内、电池与主控间距、上层电源板与下层电池/主控间距、相机与 ToF 间距、ToF 是否位于相机前方、传感器量程与视场，以及双侧 MX1.25 3P 线束参数。

## 舵机叠层调整（2026-12-23）

以两排耳片中间为轴向零点。上臂板厚 3，板中心 ±18.66，小腿板中心 ±22.16，同侧两板净距 0.5 mm。上臂膝端孔 Ø14 让开 Ø13 转接环，单边径向余量 0.5 mm。后上臂膝端外半径由 9 增至 11 mm，圆头处名义孔边余量由 2 增至 4 mm，与前腿一致，强度仍需复核。原二维分析不覆盖此次改孔。

侧摆叉架上移绕过髋板，舵盘跟随各自输出侧转动。膝部安装片对准远端一排耳孔。转接环、开口槽、防脱紧固、线束及轮端叠层仍需核对。网页基础检查和左前腿静态相交检查均不构成加工放行。

## 网页预览

在仓库根目录执行：

```bash
PREVIEW=1 .venv/bin/python mechanical/src/build.py
```

然后打开 `mechanical/build/index.html`。网页侧栏的 **硬件包络** 区域可以：

- 显示或隐藏所有硬件包络；
- 查看布局检查是否通过；
- 观察电池、主控、轮端电机、相机和 `8×8` 深度 ToF 随姿态变化的空间关系；
- 查看相机和 ToF 的预留视场锥体。

## 迭代顺序

1. 先用实物测量替换 `mechanical/src/params.json` 中的包络尺寸；
2. 确认 HX-08LCM 的耳片、输出轴、线束出口和维修方向；
3. 确认轮端电机、轮毂和编码器的轴向堆叠；
4. 确认主控、电池、DC/DC 和线束的安装面与重心；
5. 确认相机和 `8×8` ToF 的实际视场是否被头部、肩胛板或轮腿遮挡；
6. 通过多姿态布局检查后，再开始承力件拓扑优化和精细 STEP 细化。

当前尺寸仍是布局占位值。没有实测硬件和传感器型号确认前，不应把包络模型作为加工图纸。
