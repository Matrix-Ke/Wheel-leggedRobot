# 轮式四足机器人机械设计

![开放式骨架概念草图](../images/concept.png)

概念图用于表达肩峰、开放桁架和轮腿的比例。装配关系以 [CAD 模型](../../mechanical/cad/assemblies/) 为准。

## 坐标和参数

机头朝 +X，左侧为 +Y，向上为 +Z。尺寸单位为 mm，角度单位为度。

| Parameter | Value |
|---|---:|
| Hip spacing, front-to-rear | 166 |
| Wheel-center spacing, left-to-right | 152 |
| Thigh / shin center distance | 64 / 56 |
| Wheel diameter / tire width | 62 / 23 |
| Link plate / scapula thickness | 3 / 3 |
| Edge radius | 0.42 |

[参数文件](../../mechanical/src/params.json) 中的 profiles 依次给出两端半径和腰部偏移。每侧轮廓使用两段三次 Bézier 曲线，与两端半圆相切。偏移量决定视觉弯曲方向。仿生外观未经过力学优化。

| Part | Large-end radius | Small-end radius | Waist offset |
|---|---:|---:|---:|
| Front upper link | 19 | 11 | +7.5 |
| Front shin link | 12 | 11.5 | −5.2 |
| Rear upper link | 14 | 9 | −5.5 |
| Rear shin link | 10 | 7.4 | +4 |

## 姿态

poses 每组参数依次是侧摆轴中心高、机身俯仰、机身侧倾、左前轮抬升、头部偏航、低头、歪头和前伸量。

| Preset | Purpose | Height | Reach | Front-left lift |
|---|---|---:|---:|---:|
| prowl | Prowl | 120 | 73 | 0 |
| low | Low stance | 73 | 109 | 0 |
| step | Step | 115 | 74 | 24 |
| drive | Wheeled drive | 130 | 22 | 0 |
| alert | Alert | 125 | 35 | 0 |

前后腿使用同号屈膝解。后轮后伸量取前伸量的 91%。左前轮每抬高 1 mm 向后收 1.55 mm。不可达的输入会回退。抬腿示意未计算重心转移，低伏和蓄势也未验证持续承载能力。
