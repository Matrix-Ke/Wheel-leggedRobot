# Git 提交规范

- Git commit 标题使用英文，遵循 Conventional Commits 规范。
- Git commit 正文使用中文，说明主要修改、设计目的和验证结果。
- 命令、路径、代码标识符及技术名称保留英文。

# 硬件资料与不确定尺寸

- 仓库硬件参数的权威文档分为两套，涉及硬件建模、修改或核对前必须先读取：
  - **Agent 结构化规格与建模指南**：[docs/agent/hardware-spec.json](docs/agent/hardware-spec.json) 与 [docs/agent/hardware-modeling-guide.md](docs/agent/hardware-modeling-guide.md)；
  - **仓库使用者硬件参考手册**：[docs/design/hardware.md](docs/design/hardware.md)。
- **可制造推进路线与进度清单**：[docs/design/manufacturing-roadmap-checklist.md](docs/design/manufacturing-roadmap-checklist.md)。推进制造、完成实物测量、单腿试装或放行加工包时，必须同步勾选更新该 checklist 并记录实测日期与结果。
- **以后只要有新增硬件或硬件参数变更（型号、尺寸、安装孔位、紧固件、电气接口、视场角、质量或确认状态），必须同步补充或更新**到上述三份文档与 `mechanical/src/params.json`，并在变更后运行 `mechanical/src/verify_hardware_spec.py` 核对一致性。
- 网络资料无法确认、来源冲突或必须依赖实物测量的硬件尺寸，必须记录到 [硬件尺寸不确定项](docs/design/hardware-measurement-gaps.md)，不得只写在对话或代码注释中。
- 只要后续遇到需要用户提供明确尺寸、型号、工程图或实物测量值的数据，先在该文档新增或更新条目，再使用 `params.json`、包络模型或 CAD 几何。
- 不确定尺寸只能用于包络、总体布局和筛选分析；在用户确认前，不得据此生成加工放行的精细 STEP 或工程图。
- 用户确认数据后，同时记录确认来源/日期，更新该文档的状态，并同步上述硬件文档、`params.json` 和网页可视化。
