---
name: topconf-figure-pptx
description: 将架构、方法或对比主图落实为可编辑 PowerPoint 形状、标签和连接符。
---

# 原生 PPT 主图

1. 明确哪些对象必须独立编辑、移动后是否重连。用对象表记录 ID、名称、文字、坐标、层级、连接端点与图注用语。

2. 先画语义骨架。简单线性流程可运行本技能目录的 `scripts/build_pptx.py`，需先安装 `python-pptx`。多分支图根据端点表创建原生形状及连接符，复杂模块按语义分组，局部插画单独标明。

3. 检查每条连接的起终点、遮挡、字号与裁切。用 PowerPoint 移动模块、修改文字和箭头、保存重开。若只检查包内 XML，明确实机验证仍待完成。

4. 交付可编辑源、经核对的导出和对象验收记录。详见[原生对象验收](../topconf-figures/references/powerpoint.md)。
