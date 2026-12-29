---
name: topconf-experiment-memory
description: 在实验中断、复盘负结果或交接时，重建父方案、每项变化、退化样本与失败原因，避免重复试错。
---

# 实验记录与复盘

[通用实验](../topconf-auto-experiment/study.md)按 study、任务序号、种子关联 study.json、changes.diff、jobs 下的 result.json、日志和权重。复用前确认数据、权重和依赖版本。保留失败目录。以下字段仅适用于分类提示搜索。

- 读取[执行器](../topconf-auto-experiment/SKILL.md)目录中的 state.json、plan.json、report.json 和按轮指纹保存的两端记录。state 含答案，只在协调端保管。指纹用于发现错配，不能证明远端模型身份。另记实际权重版本、服务版本和数据许可。
- 按 study、round、candidate 取 history，按 parent 找回当轮基线。输出一行一试验的私有记录，包含假设、唯一改动、两端分母与差值、regressions、用量、裁决和下一步。将任务 ID 对齐原始任务顺序后再比较 hits。缺测时禁止用缩短的 hits 定位样本。
- 区分 NEGATIVE（平均无增益）、BRANCH（两端反向）、RETEST（正增益不足）、ALTERNATIVE（合格但未选中）。INVALID 和 PENDING 不能作科学结论。例子中若提示只帮助 API，先核对 GPU 模板和分词，再在新样本上检验差异。
- 续跑前查找相同父提示、改动、数据与模型。重复仅用于预先设计的复验或故障恢复。保留旧目录和负结果，给新运行记录前序 study、变更原因和新增预算。公开汇报仅保留脱敏汇总。
