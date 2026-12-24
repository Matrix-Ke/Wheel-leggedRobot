# 硬件与实测清单

采用 [幻尔 HX-08LCM](https://www.hiwonder.com/products/hx-08lcm) 的 STEP 简化包络，四腿各 3 个，头部 3 个。按单个 20 g 估算，舵机合计约 300 g。

| Item | Design basis and limitation |
|---|---|
| Servo body and horns | [Official dimension drawing](https://cdn.shopify.com/s/files/1/0084/2799/5187/files/HX-08LCM-13-1.jpg?v=1793181369) lists 27.5 mm case height, 38 mm total horn span, 20 mm body width, and 24 mm outer length |
| Mounting geometry | 本地 STEP 的耳孔距为 18 × 16 mm，双侧舵盘 Ø13，厚 2.16 和 3.01 mm，盘面间距 34.32 mm |
| Bracket options | Official drawings show a large U-bracket of 36.3 × 20 × 18 mm and a small U-bracket of 23.8 × 19.9 × 8.8 mm; both use 1 mm sheet thickness and Ø2.2 mm holes |
| Servo cable | Official packing-list image labels the supplied cable as 85 mm; connector size, exit direction and bend radius remain unconfirmed |
| Measurement assumptions | 布局采用 [STEP 复核值](hardware-measurement-gaps.md) 轴偏距 5.84 mm、PCD 10 mm、总跨 38.37 mm。实物螺纹与公差待核 |
| Supply | 6–8.4 V operating range; verify wiring, current limit, and branch protection on the bench |
| Output torque | Manufacturer lists 8 kgf·cm stall and 3 kgf·cm dynamic at 7.4 V; continuous torque and thermal rise require measurement |
| Interface | UART 1 Mbps; compatibility with the intended controller and IMU is not verified |

首轮实测应记录主副盘相位、轴向间隙、紧固件、出线方向、线束弯折空间和副盘承载能力。轮电机、板卡、电池和雷达仅作布置参考。电气设计和控制固件不在本次版本内。

所有无法从公开资料确认的尺寸统一记录在[硬件尺寸不确定项](hardware-measurement-gaps.md)。
