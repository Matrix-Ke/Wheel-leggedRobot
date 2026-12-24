# Fenrir · V2 快照

这是保留的 Fenrir V2 离线快照目录，用于回看 V2 方案。当前总体布局迭代应以 `mechanical/src/`、`mechanical/build/` 和 `mechanical/cad/` 为准，不要把本目录中的静态文件当作最新源码输出。

打开 `Fenrir.html` 可以拖拽旋转、滚轮缩放、双击复位。预设有蓄势、低伏、左前抬腿、轮行和警觉；使用 `Fenrir.html#compare` 查看三姿态对照。`comparison.png` 是页面截图，`profiles.svg` 和 `profiles.png` 是结构件剖面图。

## V2 快照文件

本目录保留以下静态 STEP：

- `alert.step`：警觉姿态
- `drive.step`：轮行姿态
- `front-left.step`：蓄势姿态左前腿
- `low.step`：低伏姿态
- `step.step`：抬腿姿态

同时保留 `params.json`、`rig.js`、`build.py`、`Fenrir.html` 和网页依赖，用于离线回看 V2 的比例和姿态交互。该快照没有纳入当前硬件包络模型，也不包含最新 HX-08LCM 尺寸更新。

## 设计边界

这是非加工图。HX-08LCM 主副盘、安装耳、输出轴和线束仍有未确认尺寸；当前项目统一记录在 `docs/design/hardware-measurement-gaps.md`。不要直接依据本目录的关节角加工零件或向实机下发角度。
