---
name: topconf-workflow
description: 规划、接续或复盘计算机顶会论文全流程，从选题到录用后按现有证据定位下一步。适用于顶会论文路线图、卡点诊断、阶段交接和多环节协同。
---

# 顶会论文全流程

用户只给 LaTeX 初稿或研究想法时，优先使用[初稿入口](../topconf-auto-experiment/draft.md)。主动读取同项目内的代码与数据说明，生成可运行的适配代码和比较方案，保留原稿。

起草实证稿或补实验时，按[主张与实验联动指南](../topconf-writing/references/claims.md)先生成待验证提纲，完成实验后从原始结果重建证据，再复核段落。

涉及远程实验时读 [远程验证规范](../topconf-experiment-execution/references/remote.md)。先确定目标读者、稿型、当前阶段、已有证据、资源约束及必须做出的决定。目标会议未定时记录暂定读者和可接受稿型，定稿前核对当届规则。

| 当前问题 | 读对应技能 | 进入下一步的条件 |
|---|---|---|
| 有哪些值得验证的问题 | [选题](../topconf-topic-discovery/SKILL.md) | 有真实失败、独立真值、廉价反证 |
| 前人已经做到哪一步 | [文献](../topconf-literature/SKILL.md) | 近 6 个月检索已留档，最近邻能对齐信息、设置与适用范围 |
| 该押哪一题 | [定题](../topconf-proposal/SKILL.md) | 核心主张、最强反方、成功与停线标准可检查 |
| 怎么测与怎么执行 | [设计](../topconf-experiment-design/SKILL.md) · [执行](../topconf-experiment-execution/SKILL.md) | 协议、公平对照、留出与预算齐备 |
| 如何训练、消融、自动改代码或评测生成 | [自动实验](../topconf-auto-experiment/SKILL.md) · [并行探索](../topconf-parallel-exploration/SKILL.md) | 已冻结协议、代码改动、数据与预算，默认使用集群本地资源 |
| 如何判断是否继续搜索 | [实验记忆](../topconf-experiment-memory/SKILL.md) · [看板](../topconf-experiment-dashboard/SKILL.md) | 两端记录完整、负结果可查、独立复验与开发分离 |
| 能从结果推出什么 | [分析](../topconf-analysis/SKILL.md) | 主估计与边界可从逐次数据重算 |
| 怎样让审稿人读懂 | [表格](../topconf-tables/SKILL.md) · [配图](../topconf-figures/SKILL.md) · [写作](../topconf-writing/SKILL.md) | 摘要、图表与复现材料来自同一版本 |
| 能提交或回复了吗 | [投稿](../topconf-submission/SKILL.md) · [回复](../topconf-rebuttal/SKILL.md) | 否决性缺口和硬性规则逐项有处置 |

- 交接时给出本阶段一句结论、证据指针、最强反证、未证项、下一项决定和所需代价。远程轮以 GO／HOLD／STOP 和首包要求为准。
- 一次只推进能改变当前判断的任务。主终点或设计改动写版本、时间、原因和已看过的数据范围。
- 复用已经有来源、版本和适用范围的材料。查新、实验、正文与 rebuttal 共享主张编号和证据路径。
- 接手旧项目时，先从真实产物重建状态，再对照 [阶段记录模板](references/handoff.md)。核对某条经验的来源或适用边界时读 [经验与来源索引](references/sources.md)。

## 专项入口

- 建立[同领域参照组](../topconf-peer-benchmark/SKILL.md)，修订和最终复评分别用两组材料。完整匿名稿可做[多轮盲评](../topconf-blind-ranking/SKILL.md)，再按[校准审计](../topconf-acceptance-calibration/SKILL.md)决定报告范围。

- 方向尚宽时先做 [论文经验提取](../topconf-paper-learning/SKILL.md) 和 [创新发现](../topconf-idea-generation/SKILL.md)。
- 立项前做 [创新审计](../topconf-novelty-audit/SKILL.md) 和 [投稿潜力判断](../topconf-paper-potential/SKILL.md)。
- 结果矛盾或预算变化时做 [下一轮决策](../topconf-experiment-strategy/SKILL.md)。
- 写作前用 [叙事设计](../topconf-storytelling/SKILL.md) 组织首页。需可编辑主图时读 [原生 PPT 主图](../topconf-figure-pptx/SKILL.md)。
- 提交前用 [对抗式预审](../topconf-adversarial-review/SKILL.md) 复核最强反方。


已有草稿需要去 AI 味、解释检测高亮或核对改写时，使用[作者风格与证据保真](../topconf-author-voice/SKILL.md)。复核数字归属、引用位置、限定条件与真实使用披露。
