# 左前腿分析

`fea_topopt.py` 是 `frontUpper` 的第一轮工程筛选：Q4 平面应力线性 FEA、三种载荷工况和 SIMP 柔度拓扑优化。输出写入 `output/`，包括 JSON、CSV、SVG 和 PNG。

```bash
.venv/bin/python -m pip install -r mechanical/analysis/requirements.txt
.venv/bin/python mechanical/analysis/fea_topopt.py
```

拓扑结果已经人工转换为 `frontUpper` 的圆角长窗，并由 `mechanical/src/front_left_detail.py` 生成双侧板、轴肩螺钉、衬套、轴承、电机包络和车轮的详细装配。该分析不包含 3D 接触、螺栓预紧、疲劳、模态、轴承压溃或实测冲击；这些项目完成前不能将 STEP 作为量产图纸。
