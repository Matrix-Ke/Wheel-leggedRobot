# 轮式四足机器人

v0.1.0 收录首版机械设计，基于 V2 曲线连杆方案。四条腿各有三个关节和一个独立驱动轮，头部有三个转轴。共使用 15 个 HX-08LCM 舵机占位和 4 个轮端电机占位。

[查看蓄势姿态 STEP](mechanical/cad/assemblies/prowl.step) · [浏览全部零件](mechanical/cad/parts/) · [生成可交互三维预览](mechanical/README.md)

![同一三维模型的蓄势、低伏、抬腿姿态](docs/images/comparison.png)

## 机械设计

前肩采用 V 形肩胛板。四根连杆通过不同的腰部偏移和渐变圆孔，形成前肢粗壮、后肢轻巧的轮廓。关节中心距独立于外轮廓，调整腰部曲线可以保留原有运动学。

![肩胛板与四种连杆的中剖面](docs/images/profiles.png)

- [机械参数与姿态说明](docs/design/mechanical-design.md)
- [舵机、供电和实测清单](docs/design/hardware.md)
- [原始造型参考图](docs/images/concept.png)

## 当前边界与后续工作

当前模型用于查看比例、比较姿态和核对安装空间。尚未实测全部孔位、验证整机运动干涉、强度、热负载和支撑稳定性。请勿直接据此加工或向实机发送关节角。

先核对实物和线束空间，再制作单腿样机验证负载和温升。后续整机阶段再接入本体控制、工作站导航和失联停车。
