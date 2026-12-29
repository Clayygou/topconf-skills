---
name: topconf-experiment-dashboard
description: 在双端实验回传后生成或解读离线看板，核查覆盖率、资源消耗、父方案和退化样本，形成下一轮建议。
---

# 实验看板

[通用实验](../topconf-auto-experiment/study.md)先看 report.json 的 gaps 和 completed_jobs，再查 summary.csv 的逐种子差值和样本标准差。paired_gain 为正表示变体更优。只有一个种子时不报告标准差。judge_mean 单列。下文适用于分类提示搜索。

- [执行器](../topconf-auto-experiment/SKILL.md)在 merge 或 loop 后写 report.html 和 report.json。直接打开 HTML，无需启动服务器。GO 已发布下一轮，复查已有报告时不要重复 merge。
- 先看 SYNTHETIC 或 LIVE 和轮次，再查 completed、planned、cap。planned 包含未来轮次，completed 含有返回记录的失败调用。HOLD 时按 missing 和 failures 分端列最小补件，保留失败分母。
- 蓝橙为两端准确率，绿线含未入选候选，按表格中完整候选顺序排列。沿 parent 与 KEEP 追踪实际路线，不能用绿线代替选中方案。结合 JSON 中 gpu_usage、api_usage、regressions 解释代价和受损样本。seconds 是请求耗时之和，unknown_usage 大于零时 token 只是已知部分。
- 交付一张表，每轮列父方案、两端准确率差、有效分母、退化数、调用数、缺失用量及决策。附最强反例和[独立验证建议](../topconf-analysis/SKILL.md)。报告可能含提示、假设或样本标识，公开前另做汇总。
