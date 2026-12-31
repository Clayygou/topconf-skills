---
name: topconf-auto-experiment
description: 从 LaTeX 初稿或研究想法提取候选主张、找出实验缺口、生成代码并回填图表和结果分析。运行无人值守训练、多种子消融、开放生成评测与 GPU/API 双端实验。
---

# 有预算的双端实验

只有 LaTeX、文本或 idea 时先读[初稿入口](draft.md)。运行 [draft.py](scripts/draft.py) 提取候选主张和实验缺口。超出内置模板时按指南从项目实现生成可信训练入口及配置，先用最小数据验证分母、方向和对照公平性，再交付集群脚本。

从稿件反推实验时用 [paper.py](scripts/paper.py) 和[联动指南](../topconf-writing/references/claims.md)。plan 固定假设与比较，run 调用本地执行器，finish 从逐任务结果重算，audit 复核带编号的草稿。保留所有反例。

## 默认路径

1. 读[通用实验指南](study.md)，冻结数据版本、独立实验单位、主指标及方向、假设、种子、执行环境、预算与停线。训练入口只接入受信代码。没有外部调用授权时选本地执行。
2. 选 [CPU](examples/study.json)、[神经网络](examples/neural.json) 或[本地生成](examples/local.json)。用 [grid](examples/grid.json) 生成单因素消融。预检差异和小任务。让变体共享数据、主评分器和预算，禁止改动评测代码抬高成绩。
3. 运行 scripts/autopilot.py 或一次提交 scripts/unattended.sh。分片、外部 API 评分走 scripts/study.py。GO 表示可按冻结协议执行。HOLD 时列出失败任务和补件。超过成本、数据许可或预设停线则 STOP。
4. 核对报告、逐种子差异、消融方向和成本，检查独立留出及人工复核。COMPLETE 仅说明预定记录齐全。生成评审分单列，尤其标记生成器与裁判相同的自评偏差。

## 可选路径，双端分类提示搜索

1. 按[实验设计](../topconf-experiment-design/SKILL.md)冻结开发集、标签、两个模型版本、主指标和最小有用提升。记录每轮要排除的解释。若任务需要训练、开放生成评分或不同端不同样本，停止套用本评分器。
2. 复制[配置](examples/demo.json)到私有目录。每个变体仅追加一段提示，写出 strategy、可证伪 hypothesis 与 append。每轮重新测父方案。例子中检验否定词规则时，同时看普通句是否退化。每端先用获准的小样本做接口预检，另计预算。
3. 在本技能目录执行 `python scripts/experiment.py init private/demo examples/demo.json` 和 `python scripts/experiment.py loop private/demo`。离线预测只演示流程。真实运行按[部署说明](deployment.md)新建目录。预先写明 GO、HOLD、STOP 和实际费用上限。
4. 比较去除首尾空白后与 gold 完全相同的比例。按端计算相对当轮父方案的准确率差，再等权平均。两端均不降、平均提升达到 min_gain 的最高者 KEEP，同分取计划中较早者。否则沿用父方案。不得将端间均值解释为跨模型泛化。
5. GO 仅推进预定轮次。HOLD 先核账。STOP 表示开发预算内轮次结束。把[历史](../topconf-experiment-memory/SKILL.md)、[分支](../topconf-parallel-exploration/SKILL.md)和[报告](../topconf-experiment-dashboard/SKILL.md)交给[下一轮决策](../topconf-experiment-strategy/SKILL.md)。锁定方案后单独设计留出集复验，报告调参次数与不确定性。
