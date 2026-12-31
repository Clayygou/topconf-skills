# 主张、实验与写作联动 / Claims and evidence

## 先写可能被推翻的句子

每张卡绑定一项主张、设计理由和最强竞争解释。先回答“若结果反向，摘要中哪句话要改”。参考[主张卡](../../topconf-auto-experiment/examples/claims.json)和[执行器](../../topconf-auto-experiment/scripts/paper.py)。仅适用于能按相同任务与种子比较数值主指标的实证研究。理论命题仍须单独给出证明。

| 写作位置 | 先填内容 | 实验回传后复核 |
|---|---|---|
| 摘要 | 问题、缺口、做法、结果、含义五个信息位 | 未测处留空。明确主对手、变化量、单位和范围。独立阅读能否说出贡献 |
| 引言与 Figure 1 | 常见预期、已观察偏差、最近邻与切入点 | 偏差有可追溯数据。逐条区分前提、近邻、局限、反证，核实原文位置 |
| 方法 | 为什么这样选、另一种选择、对结论的影响 | 关键公平性条件留在正文，附录给出运行配置和复现入口 |
| 结果 | 每张图表回答一个决定下一步的问题 | 先写观察，再解释。区分机制检验与相关现象，交代异常、失败和不确定性 |
| 讨论 | 发现、文献定位、一致或冲突、区分两种解释所需实验 | 讨论冲突时核对切分、算力、模型和评价差异。缺少反证时降低表述强度 |
| 结论 | 这项证据改变了哪项决策 | 指明适用条件，避免超出已验证样本和设置 |

## 编译与执行

从仓库根目录执行，使用新目录。私人项目先复制[基础配置](../../topconf-auto-experiment/examples/base.json)与自己的训练入口。配置中 variants 置空。每项主张至少有一个 main 比较。测试编号按配置顺序分配，展示顺序按 main、mechanism、control、boundary、cost。每项测试选择 params 覆盖已有参数或 edits 精确替换源码。每项比较都与 full 配对。作用机制、成本等角色只负责组织论证，实际指标由基础配置统一决定。若指标或实验单位不同，应拆成独立研究。

```bash
base=skills/topconf-auto-experiment
paper=skills/topconf-auto-experiment/scripts/paper.py
python "$paper" plan private/paper "$base/examples/base.json" "$base/examples/claims.json"
python "$paper" run private/paper --execute
python "$paper" audit private/paper "$base/examples/draft.md"
```

- plan 保存输入副本、协议与研究指纹、代码差异和待验证提纲。评审 edits 是否改变数据或评分器。数据版本与外部依赖另行核验。仅在授权、预算、分母与条件明确后 GO。
- run 使用现有无人值守入口。CPU 示例用合成数据检查代码路径。CUDA 示例在支持 Slurm 的集群运行，未含任何个人集群参数。

```bash
python "$paper" plan private/neural-paper "$base/examples/neural-base.json" "$base/examples/neural-claims.json"
sbatch "$base/scripts/paper_job.sh" private/neural-paper
```

- finish 和 audit 都会重读 run/jobs 的结果并重建汇总。audit 面向普通 Markdown 草稿，按空行分段，提取首句和显式标记。对照反向大纲，检查重复、跳跃、必要定义及未解释的负结果。数字无标记提示可能误报。未自动验证语言含义、引文真实性或统计显著性。
- 证据不足时 HOLD，先检查 run/report.json 中 gaps 与任务日志。已预留的调用需先核账。超出预算或协议改变时 STOP，保留原目录，新建版本。

## 分端处理 / Separate evaluation

For an optional API judge, set the model aliases before plan and configure evaluation in the base file. Follow the [deployment contract](../../topconf-auto-experiment/study.md). Use the generated run directory with study.py, without another init. Transfer only the reviewed packet to the evaluator and return its results. External requests may incur charges. Never publish run files. Use the same packet for finish and audit.

```bash
study=skills/topconf-auto-experiment/scripts/study.py
python "$study" work private/paired/run --execute --device cuda
python "$study" export private/paired/run private/review
# On the authorized evaluation host only
python "$study" evaluate private/review --live
# Back on the coordinator
python "$paper" finish private/paired --packet private/review
python "$paper" audit private/paired private/draft.md --packet private/review
```

## 方向与边界 / Interpretation

The gain in evidence.json is oriented toward the expected winner. It reverses the study's variant gain when expect is full. For a lower-is-better metric and expected full win, subtract the full score from the variant score. Keep the primary metric separate from auxiliary judge scores. The number of seeds is not the number of independent test cases.

| 状态 | Interpretation | 写作处理 |
|---|---|---|
| PLANNED | No results yet | 只保留问题与预测 |
| HOLD | Incomplete or unverified records | 暂停数值结论，补齐证据 |
| MIXED | Both positive and negative seed differences | 保留逐种子差异，排查不稳定性 |
| OPPOSITE | Negative mean without mixed signs | 如实写反向发现，更新假设 |
| BELOW | Nonnegative mean below the threshold | 说明未达预期，不声称等效 |
| MET | Mean meets the preset threshold without mixed signs | 限于开发集描述，冻结后独立确认 |

COMPLETE 表示计划记录已齐。若撤掉某个组件后性能下降，只能说明该配置下出现差异。等容量替换、负对照及交互作用需要各自的数据。示例中只有两个开发点，无法据此声称广泛推广。
