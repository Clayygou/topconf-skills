# 中英文改写案例与依据

以下均为合成示例。只使用原文已经给出的信息。

## 结果段

原稿：值得注意的是，本文方法展现出了卓越的性能。在开发集上，准确率从 80% 提高到 84%，但尚未评估跨域表现。

改稿：开发集准确率从 80% 提高到 84%。跨域表现尚未评估。

去掉主观评价，保留开发集和外推限制。若写成“提高 4%”，会混淆百分点和相对变化。

## 讨论段

Original: It is important to highlight that the observed association between retrieval depth and recall may reflect differences in query difficulty.

Revision: Differences in query difficulty may explain the association between retrieval depth and recall.

保留 may 和相关关系。不能改成增加检索深度必然提高召回率。

## 复核清单

| 风险 | 如何判断 |
|---|---|
| 数字相同，方法名互换 | 对照每个方法和指标的原始表格单元格 |
| 引用键未变，引用移到另一主张 | 对照来源原句和引用所在分句 |
| 删除“不显著”“仅”“可能” | 恢复否定、限制和不确定性 |
| 工具高亮但内容准确 | 保留准确文字，记录复核结论 |
| 高亮涉及外部内容 | 核对引用、授权与原文，按需加引号或正确归属 |

## 研究与政策

- [Turnitin 报告说明](https://guides.turnitin.com/hc/en-us/articles/22774058814093-Using-the-AI-Writing-Report) 解释合格长篇散文的分母、误判及低比例显示规则。产品阈值只适用于对应报告。
- [RAID，ACL 2024](https://aclanthology.org/2024.acl-long.674/) 研究检测器在不同生成模型、领域和采样条件下的稳健性。
- [MULTITuDE，EMNLP 2023](https://aclanthology.org/2023.emnlp-main.616/) 和 [C-ReD，ACL Findings 2026](https://aclanthology.org/2026.findings-acl.2119/) 提供多语言与中文评测背景。具体语言、题材和工具应分别核验。
- [ICML 2026 作者政策](https://icml.cc/Conferences/2026/CallForPapers) 允许辅助写作并要求作者承担内容责任。其他会议与年份按当期政策核对。
