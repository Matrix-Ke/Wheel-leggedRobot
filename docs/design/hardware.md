# 硬件与实测清单

整机通用硬件基于本地 **WonderDuck** 套件（`/home/kkmatrix/具身智能/WonderDuck/`），关节采用 15 台 [幻尔 HX-08LCM](https://www.hiwonder.com/products/hx-08lcm)（四腿各 3 台、颈部 3 台，单台 20 g，合计约 300 g）。轮端电机与轮毂轴承不在 WonderDuck 套件内，继续保留占位包络。

| Item | Design basis and limitation |
|---|---|
| Servo body and horns | 官方手册与本地 STEP：壳体主要区段 `23 × 13.3 × 27.5 mm`，耳宽 `20 mm`，耳孔距 `18 × 16 mm`，双侧金属舵盘 `Ø13 mm`（主盘厚 `2.16 mm`、副盘厚 `3.01 mm`），盘面间距 `34.32 mm`，总跨 `38.37 mm`，轴偏距 `5.84 mm`，`PCD 10 mm`，25T 金属齿 |
| Servo fasteners | 官方发货清单（`1.HX-08LCM磁编码总线舵机使用手册.pdf` §1.4）确认耳片嵌件与舵盘均为 **M2 机丝**（原厂配 `M2×3` 圆头×16 用于 1 mm 官方支架），中心锁紧螺钉为 **`M2.3×4`**。`hx-fit` 布局对应采用标准长度：`M2×6`（耳座）、`M2×4`（2 mm 叉板）、`M2×5`（3 mm 上臂）、`M2×8`（6.5 mm 小腿+隔环）；花键 0° 相位与实测公差仍需装机复核 |
| Servo connector & cable | 双侧 **`±Y` MX1.25 3P** 串联母座，STEP 中心 `(1.54, ±6.00, -6.90)` mm，随附线长 `85 mm`；机身至四髋需加长线束，后髋侧摆优先走朝上端口避开轮电机包络 |
| Power & distribution (`Wonderduck-PWR V1.0`) | AT32 控制器 + 背部 SPI IMU + DC-DC 5V + `XT30UPB-M` + `DC5.5×2.5` 充电口 + `SW1` 开关 + 9 路总线舵机口；总包络 `61.4 × 50.5 × 23.1 mm`（约 `45 g`），布置在机身顶部上层平台 |
| Battery | WonderDuck `7.4V 2200mAh 10C` 2S 锂电池（XT30 接口，配 8.4V 2A `DC5.5×2.5` 充电器），CAD 尺寸 `65.0 × 36.0 × 18.0 mm`（约 `110 g`），布置在机身托盘后段 |
| Main controller | `Hiwonder RK3566 Core_Board` + `Wonderduck-EXP V1.0` 叠层（音频编解码、3 麦、功放、头部 IMU、I2C4/I2C5、5 路舵机口），双板各 `69.5 × 35.0 × 1.6 mm`（4×Ø3.2 孔距 `63.5 × 29.0 mm`），总包络 `69.5 × 35.0 × 22.0 mm`（约 `55 g`），布置在机身托盘前段 |
| Vision & depth | 头部前装 `IMX219` 800W 像素模组（~3.05 mm M12 镜头，`17.2 × 25.1 × 24.1 mm`，HFOV `62°`）与 `ST VL53L8CX / VL53L5CX` 8×8 ToF（`3.0 × 20.0 × 11.0 mm`，`45° × 45°` 视场，I2C4） |
| Supply & torque | 舵机 `6–8.4 V`，堵转 `8 kgf·cm` / 动态 `3 kgf·cm`（7.4 V），堵转电流 `≤4 A`，半双工 UART `1 Mbps` |
| Wheel drive (TBD) | 轮端电机（`12 × 32 × 12 mm` 占位）与 `6000-2RS` 轮毂轴承叠层尚未选型 |

所有尚未确认或需实物复核的尺寸统一记录在[硬件尺寸不确定项](hardware-measurement-gaps.md)。
