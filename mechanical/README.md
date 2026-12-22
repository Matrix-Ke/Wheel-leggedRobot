# 机械模型与预览

## 直接查看

用 CAD 软件打开 [五个整机姿态与左前腿](cad/assemblies/) 或 [五个结构件](cad/parts/)。STEP 为静态实体，姿态调节在浏览器中完成。

## 从源码生成

在仓库根目录执行。已验证环境为 Linux、Python 3.13 和 Node.js 22。三维预览使用内置的 Three.js r160，附 [MIT 许可](viewer/vendor/THREE-LICENSE.txt)。

```bash
python3.13 -m venv .venv
.venv/bin/python -m pip install -r mechanical/requirements.txt
PREVIEW=1 .venv/bin/python mechanical/src/build.py
```

用支持 WebGL 的浏览器打开生成的 `mechanical/build/index.html`。可离线切换五种预设，拖动旋转，滚轮缩放，双击恢复视角。地址尾部加 `#compare` 查看三姿态对照。

## 修改与验证

修改 [参数](src/params.json) 后执行以下命令。完整构建会覆盖已跟踪的 STEP 文件，若只预览请使用上面的 PREVIEW 模式。

```bash
node mechanical/src/rig.js
.venv/bin/python mechanical/src/build.py
.venv/bin/python mechanical/src/profiles.py
```

- 运动学脚本从轮行到每个预设分别采样 101 个点，校验可达性与轮心回代。输出为关节几何角和行主序齐次变换。
- 完整构建检查五个预设中 15 个简化舵机壳体的相交情况，并导出装配、零件、预览和 poses.json。预览模式跳过装配检查及 STEP 写入。
- 剖面脚本读取五个单件 STEP，验证实体并输出 build/profiles.svg。图中尺寸标注与文档截图需要随几何参数手动更新。

[设计边界](../docs/design/mechanical-design.md) · [实测项](../docs/design/hardware.md)
