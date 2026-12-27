# 官方硬件原始资源库 (`asset/`)

本目录存放 V3 准直驱轮足平台（`12× 宇树 GO-M8010-6` + `4× 微雪 DDSM115`）所依赖的官方原厂 3D STEP 模型、2D DXF 工程图、技术手册及参考通信例程。所有路径均采用纯 ASCII 命名，已在根目录 [`.gitattributes`](../.gitattributes) 中为 `*.step` / `*.stp` / `*.dxf` / `*.pdf` 配置二进制保护。

---

## 1. 文件清单与 SHA256 校验

| 硬件 | 本地路径 | 来源 | 大小 | SHA256 |
|---|---|---|---:|---|
| 宇树 `GO-M8010-6` | [`unitree-go-m8010-6/GO-M8010-6.stp`](unitree-go-m8010-6/GO-M8010-6.stp) | [Unitree OSS 官方 3D STEP](https://unitree-firmware.oss-cn-hangzhou.aliyuncs.com/tool/GO-M8010-6%E7%94%B5%E6%9C%BA3D%E6%A8%A1%E5%9E%8B.stp) | `11.18 MB` | `36998e0c86a5ca95c983ed59f781e1f607aabfbac1cd32871d9211327f1d4bed` |
| 宇树 `GO-M8010-6` | [`unitree-go-m8010-6/GO-M8010-6_Manual_ZH_V1.0.pdf`](unitree-go-m8010-6/GO-M8010-6_Manual_ZH_V1.0.pdf) | [Unitree Motor SDK Download](https://support.unitree.com/home/en/Motor_SDK_Dev_Guide/Download) | `1.50 MB` | — |
| 宇树 `GO-M8010-6` | [`unitree-go-m8010-6/GO-M8010-6_Manual_EN_V1.0.pdf`](unitree-go-m8010-6/GO-M8010-6_Manual_EN_V1.0.pdf) | [Unitree Motor SDK Download](https://support.unitree.com/home/en/Motor_SDK_Dev_Guide/Download) | `1.17 MB` | — |
| 宇树 `GO-M8010-6` | [`unitree-go-m8010-6/GoM_ComDemo_STM32_HAL/`](unitree-go-m8010-6/GoM_ComDemo_STM32_HAL/) | [Unitree STM32 HAL 通信例程](https://oss-global-cdn.unitree.com/static/7af2438fd70548879b80a0068ef159b3.zip) | 目录 | — |
| 微雪 `DDSM115` | [`waveshare-ddsm115/DDSM115.step`](waveshare-ddsm115/DDSM115.step) | [Waveshare DDSM115 Wiki STEP](https://files.waveshare.com/upload/c/c9/DDSM115_STEP.zip) | `14.91 MB` | `d508ecba83e9d3b1181f4a693a52da3b7a63d6546bbd32281a4889fc5d9d7732` |
| 微雪 `DDSM115` | [`waveshare-ddsm115/DDSM115.dxf`](waveshare-ddsm115/DDSM115.dxf) | [Waveshare DDSM115 Wiki DXF](https://files.waveshare.com/upload/a/a0/DDSM115_DXF.zip) | `3.72 MB` | `c119d0ff81d223405c88ff94aa44b09a11ad57f83eab266a275273e4e7a0ae59` |

---

## 2. 从原厂 STEP 实测提取的关键几何尺寸（CadQuery 解析，`2026-12-27`）

### 2.1 宇树 `GO-M8010-6`（`GO-M8010-6.stp`，34 实体）
- **外轮廓（正圆）**：最大外径 **`Ø96.50 mm`**，轴向总厚度 **`42.30 mm`**（原文件旋转轴为 `X`，`X ∈ [71.45, 113.75]`，中心 `(82.05, -188.00, 0.36)`）。
- **轴向分段（以定子后盖端面为 `0.0`）**：
  - 后盖/驱动舱段：`0.0 → 12.7 mm`（外径 `Ø96.5 mm`，内部驱动 PCB 位于 `3.85 → 5.45 mm`）；
  - 定子与行星箱主壳：`9.5 → 40.5 mm`（最大法兰 `Ø96.5 mm`，主筒阶梯 `Ø89.5 / Ø85.0 / Ø81.0 mm`）；
  - 输出旋转法兰：`34.0 → 42.3 mm`（凸出主壳端面 **`1.80 mm`**，法兰盘外径 **`Ø58.0 mm`**）。
- **关键安装孔位特征**：
  - 定子外法兰：`8 × Ø2.9 mm`（M3 螺纹底孔/通孔）+ 沉头孔分布于 **`PCD Ø92.0 mm`**，内圈 `8 ×` 分布于 **`PCD Ø85.0 mm`**；
  - 输出旋转法兰：`6 × Ø4.2 mm`（沉头 `Ø7.0 mm`）分布于 **`PCD Ø28.8 mm`**，内侧工艺/定位孔 `PCD Ø34.0 / Ø23.0 mm`。
- **原厂手册核对电气接口**：供电与 RS485 采用 **`XT30(2+2)`** 一体线缆，固定 **`4 Mbps`** 波特率，最大允许电压 **`30V DC`**，单总线支持 `ID 0–14`。

### 2.2 微雪 `DDSM115`（`DDSM115.step`，6 实体）
- **外轮廓**：轮胎外径 **`Ø100.70 mm`**，轴向**总跨距 `65.50 mm`**（原文件旋转轴为 `Y`，`Y ∈ [-55.50, +10.00]`）。
- **轴向分段（以外侧轮毂端盖为 `0.0`）**：
  - 外侧轮毂端盖：`0.0 → 10.0 mm`（外径 `Ø67.0 mm`，向外凸出轮胎侧面 **`7.50 mm`**）；
  - 橡胶轮胎本体：`7.5 → 50.5 mm`（**真实胎宽 `43.00 mm`**，外径 **`Ø100.70 mm`**）；
  - 内侧定子固定轴颈：`50.5 → 65.5 mm`（**向内侧凸出轮胎侧面 `15.00 mm`**，轴颈阶梯外径 `Ø28.0 / Ø20.4 mm`，安装端面位于 `65.50 mm`）。
- **关键安装孔位特征**：定子安装端面分布 **`3 ×` 螺纹孔于 `PCD Ø15.2 mm`**（M2.5，公称深 6 mm，装机旋入建议 `≤5.5 mm`），外圈定位特征 **`3 ×` 于 `PCD Ø21.0 mm`**。
