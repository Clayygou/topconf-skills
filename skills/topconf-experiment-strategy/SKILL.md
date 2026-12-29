---
name: topconf-experiment-strategy
description: 在实验回传、预算变化或结果矛盾后，选择继续、暂停、转向或停止。
---

# 下一轮实验决策

使用[双端执行器](../topconf-auto-experiment/SKILL.md)时，先查[历史](../topconf-experiment-memory/SKILL.md)与[看板](../topconf-experiment-dashboard/SKILL.md)。区分脚本的轮次状态和研究方向的继续或停止。若需比较竞争解释，交给[并行探索](../topconf-parallel-exploration/SKILL.md)。

1. 逐条对照原判据，冻结已知结果。把机制失败、管道故障、问错问题和统计精度不足分开处理。

2. 双端执行按数据、切分、配置及评分器哈希合并。检查计划任务、缺测、重复、重试费用与两端重合。版本冲突先分层，写清可合并范围。

3. 列候选实验的正反两种结果及各自行动。若两种都不会改变判断，降低优先级。先测接口、输出格式、裁判和人工资源，再按预算估计信息量。

4. 交付本轮裁决、剩余预算、下一项实验及其判据。若转诊断稿，列竞争解释、独立干预和新留出集。保留原负结果与历史版本。
