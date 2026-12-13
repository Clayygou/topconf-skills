# 实验表格设计与核验

## 按目的选表

| 表型 | 推荐列 | 应注意的比较 |
|---|---|---|
| 主表 | 方法、主指标、差值/区间、任务数或护栏 | 同协议的强对手。不同切分、更多外部信息或论文引用值单列或标明 |
| 消融表 | 变体、独立改动、主指标、相对完整模型差值、资源 | 匹配算力、参数、训练或调用变化。需要时加入等资源替代 |
| 效率表 | 模型/硬件、质量、耗时、吞吐、峰值资源、预算 | 同负载、批大小、上下文与计费范围。分训练/推理，区分冷启动 |
| 鲁棒性与分组表 | 分组、独立任务数、基线、本方法、差值/区间 | 宏平均、微平均、最差组与小样本。覆盖率与性能一起看 |
| 数据或基准表 | 来源、版本、划分、去重后数量、标签分布、独立组数 | 许可、过滤及跨切分重合。报告验证和测试定义 |
| 错误分析表 | 失败类型、基线、本文、分母、代表样例 | 计数或频率的抽样框、分歧、多标签和罕见类 |

## 假想主表示例

| 方法 | 成功率 ↑ | 相对强基线的差值（百分点） | 平均调用 ↓ |
|---|---:|---:|---:|
| 简单规则 | 71.0% | −9.0 | 1.0 |
| 强基线 | 80.0% | 参照 | 3.0 |
| 本文方法 | 84.0% | +4.0 [−1.0, +9.0] | 3.2 |

示例 caption。冻结测试共 200 个独立任务。区间为相对强基线的任务级配对 95% 区间，示例仅展示格式。所有运行失败计为不成功。调用含重试。正文可以描述观测增益 4.0 个百分点，区间仍容许小幅损失，平均调用增加 0.2。

### 最小 LaTeX 片段

导言区按模板要求加载 booktabs。将片段中的合成数据替换为脚本生成的数字。若目标模板支持 siunitx，可用 S 列对齐单一数值列，区间列保留正常文本或数学排版。

```latex
\begin{table}[t]
\centering
\caption{Illustrative results on 200 independent test tasks.
Timeouts count as failures. The 95\% interval reports the paired
difference to the strong baseline in percentage points.
Calls include retries. All numbers are synthetic.}
\label{tab:main-results}
\small
\setlength{\tabcolsep}{4pt}
\begin{tabular}{@{}lrrr@{}}
\toprule
Method & Success (\%) & $\Delta$ (pp) & Calls \\
\midrule
Strong baseline & 80.0 & Ref. & 3.0 \\
Ours & 84.0 & $+4.0$ [$-1.0$, $+9.0$] & 3.2 \\
\bottomrule
\end{tabular}
\end{table}
```

## 生成与复核

- 机器表至少含实验 ID、方法、切分、指标、聚合、值、不确定性、独立单位数、失败数和原始来源。生成器用明确键连接，发现重复或缺行时标出。
- 重点复算摘要引用的格、强基线、最大增益、最差组、失败分母和每张消融的完整方法行。检查均值分组权重、计算方向、百分比换算和显示四舍五入。
- LaTeX 采用目标模板允许的表格方式。一致使用小数对齐、分组标题、少量水平线和可读的字号。允许时用 booktabs、siunitx。表宽吃紧先删冗余列、移明细到附录或改双栏。
- 不适用、未评测、无法复现、失败超预算分别留语义。来源结果不完整时明确可比性。导出同时核对 PDF、LaTeX 和机器可读数字。

[booktabs](https://ctan.org/pkg/booktabs) · [siunitx](https://ctan.org/pkg/siunitx)
