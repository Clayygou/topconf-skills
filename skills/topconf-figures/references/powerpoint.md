# Figure 1 与 PowerPoint 对象验收

## 主图设计

| 论文主张 | 可采用的主图 | 面板逻辑 |
|---|---|---|
| 旧方法在关键条件失败 | 成对动机图 | 同输入同信息下显示旧输出、新输出与实际代价 |
| 新机制改变决策 | 架构图加关键局部 | 从输入到输出，突出唯一关键路径，补一个沿路径的真实小例 |
| 新评测或数据集 | 任务与评测协议图 | 一张真实样本、判分或标注过程、覆盖与输出 |
| 新诊断发现 | 观察到验证 | 典型反例、可判别操控、对应的观察量或实证结果 |

用 [Top-Conf Figure Gallery](https://qwdwqfwq.github.io/topconf-paper-figure-gallery/) 寻同类参考。记录每张图提供的构图借鉴和原论文链接。视频、品牌图、图标和第三方素材按相应授权使用。

## 路线

| 输入与需求 | 方法 | 依赖和边界 |
|---|---|---|
| 从材料新画，节点与箭头都要编辑 | 用 PowerPoint 原生形状、文本和连接符，或以结构化数据生成同类对象。应用可用时在本机编辑 | 保留组名和对象 ID。连接符用实际连接点。编辑后提交矢量版以同一确认版本导出 |
| 已有 SVG 架构图 | 许可适用时独立评估 [Vivid Illustration](https://github.com/yjz211/vivid-illustration-skill#原生可编辑-pptx) | 支持自由形状、路径、文本和组。部分 SVG 表达需改写，普通连线不会自动重接。遵守 [许可](https://github.com/yjz211/vivid-illustration-skill/blob/main/LICENSE) |
| 插画型示意图 | [Academic Figure Skills](https://github.com/Azhi-ss/academic-figure-skills/tree/main/fig-pptx) 辅助分层，关键结构需要编辑时补原生对象 | 文字框可编辑，背景、框架和图标可能是图片。记录图片层和可编辑层 |
| 已有截图、扫描页或图片型 PPT | [nature-image2ppt](https://github.com/Yuan1z0825/nature-skills/tree/main/skills/nature-image2ppt) 或手工对象重建 | 复杂视觉可用独立资产。允许外部处理之前确认材料使用范围 |

## 交付前检查

1. 在 PowerPoint 中选中并改一个文本、移动一个模块、编辑一个箭头。若要求自动重接，移动后复核连接关系。选定对象后单独编辑组内元素。
2. 保存、重开、检查字体和对象，导出 PDF。按实际单栏或双栏尺寸核对清晰度、标签、遮挡、箭头端点及透明图层。
3. 用 PPTX 包内对象结构辅助验收。文本框、形状、连接符与图片各按目标核对。实际 PowerPoint 渲染作为编辑与视觉结果的验证。
4. 交付 PPTX、对应向量稿、字体信息、可替换素材与图注。若本机缺 Office，记录完成的结构检查、所用渲染环境和仍待验证的动作。
