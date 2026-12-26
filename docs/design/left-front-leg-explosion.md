# 左前腿爆炸图与紧固件标注

本页对应使用用户提供的原厂 `HX-08LCM舵机.stp` 生成的安装评审网页。网页只显示左前腿并将运动组分开，用于辨认零件、检查舵机安装方向和讨论紧固件；爆炸偏移不是实际装配间隙，也不是加工图。

## 查看

如果已经生成安装评审网页，打开：

```text
mechanical/build/hx-fit/index.html#explode
```

网页中会显示四组带标注的爆炸对象：

1. 髋/侧摆 `HX-08LCM`；
2. 髋俯仰 `HX-08LCM` 与前腿上连杆；
3. 膝接口与前腿小腿；
4. 轮端电机、轮轴和车轮。

左侧 3D 视图中的 callout 和右侧 **左前腿爆炸图** 区域共同提供零件名称与紧固件规格。切换到 **左前腿** 可以回到未爆炸的左前腿评审视图。

## 生成

原厂舵机 STEP 已内置于项目仓库（SHA256 `5316d73fc874acca399bdc2ac98f18ce36c7543775c663183b97381596be50d7`），克隆后即可直接构建：

```text
mechanical/cad/vendor/HX-08LCM.stp
```

在仓库根目录执行（无需额外设置 `HX08_STEP`）：

- **Linux / macOS (Bash)：**
  ```bash
  HX08_FIT=1 .venv/bin/python mechanical/src/build.py
  ```
- **Windows (PowerShell)：**
  ```powershell
  $env:HX08_FIT = "1"
  .\.venv\Scripts\python.exe mechanical\src\build.py
  ```

## 零件和紧固件清单

**Table 1 — Left-front leg exploded-view legend**

| Callout | Component | Current specification | Status |
|---|---|---|---|
| 1 | Hip / roll servo | `HX-08LCM`, 1 unit | OEM STEP geometry |
| 2 | Hip pitch servo | `HX-08LCM`, 1 unit | OEM STEP geometry |
| 3 | Front upper links | 3 mm plate, twin side plates | Layout geometry |
| 4 | Knee interface | M6 shoulder screw with Ø8 shoulder | Candidate; verify thread and length |
| 5 | Front shin links | 3 mm plate, twin side plates | Layout geometry |
| 6 | Wheel axle | M8 shoulder screw with Ø10 shoulder | Candidate; verify hub and bearing stack |
| 7 | Servo ear fasteners | `M2×6` low-head screw（旋入 1.25 mm / 嵌件厚 2.0 mm） | M2 thread confirmed by HX-08LCM manual; verify pull-out & batch fit |
| 8 | Horn fasteners | `M2×4`（2 mm 叉板）/ `M2×5`（3 mm 上臂）/ `M2×8`（6.5 mm 小腿+隔环）；中心锁紧 `M2.3×4` | M2 & M2.3×4 confirmed by HX-08LCM manual; verify spline 0° phase |
| 9 | Wheel bearing | `6000-2RS`, 10 × 26 × 8 mm envelope | Layout envelope; verify actual bearing |
| 10 | Wheel motor | Current parametric envelope | Motor model and connector unconfirmed |

官方 STEP 复核得到的舵机布局值已记录在 [`hardware-measurement-gaps.md`](hardware-measurement-gaps.md) 和 [`hx08-mount-review.md`](hx08-mount-review.md)：轴偏置约 `5.84 mm`、舵盘 PCD `10 mm`、四孔坐标 `(±3.536, ±3.536)`、耳片孔距 `18 × 16 mm`。这些是用户提供 STEP 的名义几何值；螺纹、配合公差、有效旋入长度和实物批次仍需确认。

## 结构调整说明

本次不新增加工放行零件。左前腿爆炸视图使用原厂舵机 B-rep/网格和当前安装评审结构，重点调整的是：

- 采用原厂 `HX-08LCM舵机.stp`，不再只显示简化舵机盒体；
- 左前腿单独筛选，避免整机零件遮挡；
- 将髋、上腿、膝、小腿和轮端沿分解方向分开；
- 在舵机耳片、舵盘、膝轴和轮轴位置标注候选紧固件；
- 保留候选标记，不把模型中的螺纹近似误写成已确认规格。

正式加工前仍要做断电试装，确认插头可插拔、M2 嵌件牙型、肩螺钉有效长度、轴承轴向游隙和线束弯折半径。
