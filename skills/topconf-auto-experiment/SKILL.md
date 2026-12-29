---
name: topconf-auto-experiment
description: 为有标准标签的分类任务规划并运行 GPU 与 API 双端提示词实验，按预算迭代，遇到证据缺口暂停。
---

# 有预算的双端实验

1. 按[实验设计](../topconf-experiment-design/SKILL.md)冻结开发集、标签、两个模型版本、主指标和最小有用提升。记录每轮要排除的解释。若任务需要训练、开放生成评分或不同端不同样本，停止套用本评分器。
2. 复制[配置](examples/demo.json)到私有目录。每个变体仅追加一段提示，写出 strategy、可证伪 hypothesis 与 append。每轮重新测父方案。例子中检验否定词规则时，同时看普通句是否退化。每端先用获准的小样本做接口预检，另计预算。
3. 在本技能目录执行 `python scripts/experiment.py init private/demo examples/demo.json` 和 `python scripts/experiment.py loop private/demo`。离线预测只演示流程。真实运行按[部署说明](deployment.md)新建目录。预先写明 GO、HOLD、STOP 和实际费用上限。
4. 比较去除首尾空白后与 gold 完全相同的比例。按端计算相对当轮父方案的准确率差，再等权平均。两端均不降、平均提升达到 min_gain 的最高者 KEEP，同分取计划中较早者。否则沿用父方案。不得将端间均值解释为跨模型泛化。
5. GO 仅推进预定轮次。HOLD 先核账。STOP 表示开发预算内轮次结束。把[历史](../topconf-experiment-memory/SKILL.md)、[分支](../topconf-parallel-exploration/SKILL.md)和[报告](../topconf-experiment-dashboard/SKILL.md)交给[下一轮决策](../topconf-experiment-strategy/SKILL.md)。锁定方案后单独设计留出集复验，报告调参次数与不确定性。
