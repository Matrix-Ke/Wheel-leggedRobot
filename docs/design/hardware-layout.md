# 硬件包络与总体布局约束

本阶段只锁定硬件包络、安装占用空间和传感器预留视场，不生成新的精细零件 STEP。网页预览中的半透明对象是布局约束模型，后续可直接替换为实测尺寸。

## 当前硬约束

**Table 1 — Hardware envelope constraints**

| Component | Envelope (mm) | Local position / rule | Status |
|---|---:|---|---|
| HX-08LCM servo | 壳体主要区段 23 × 13.3 × 27.5，耳宽 20，总跨 38.37 | 双侧盘面 ±17.16 | [STEP 名义值](hardware-measurement-gaps.md) |
| HX-08LCM U-bracket | Large option 36.3 × 20 × 18; small option 23.8 × 19.9 × 8.8 | Optional mounting envelope shown with each servo | Reserved |
| HX-08LCM servo cable | 85 mm length; 4 mm diameter is a temporary clearance placeholder | Cable length follows the official packing-list image; exit direction remains local `+Y` placeholder | Reserved |
| Battery | 70 × 35 × 21 | Body tray, center `(-38, 0, 2.5)` | Reserved |
| Main controller | 65 × 36 × 4 | Body tray, center `(40, 0, 1)` | Reserved |
| Wheel motor | 12 × 32 × 12 | 每条小腿内侧，随板间距调整 | Reserved |
| Main camera | 28 × 24 × 18 | Head, center `(44, 0, -3)`; FOV `80°` | Reserved |
| 8×8 depth ToF | 14 × 20 × 8 | Head, center `(68, 0, 4)`; FOV `60°` | Reserved |

`layout_check.py` 当前检查以下项目：舵机总数、电池和主控是否落在车身托盘 XY 范围内、电池与主控间距、相机与 ToF 间距、ToF 是否位于相机前方，以及传感器量程是否为正值。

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
