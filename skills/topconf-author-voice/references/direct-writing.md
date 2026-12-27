# 避免防御性写作

让正文直接解释问题、设计选择和证据。把预演审稿人反驳的内容留给内部预审。主动澄清真实歧义、披露限制和报告负结果仍然必要。

| 发现的写法 | 先问 | 改写动作 |
|---|---|---|
| “审稿人可能质疑……” | 读者需要知道哪个设计条件 | 去掉假想对话，直接给设计理由与可核验对照 |
| “受篇幅所限”“我们已经尽力” | 缺失内容是否影响判断 | 有材料就指向确切位置，未测则说明影响范围 |
| “我们并未声称……”反复出现 | 主张具体覆盖什么 | 在首次陈述时限定对象、条件、时间或数据范围 |
| “显然”“无可争议”“充分证明” | 哪项观察能支撑这句话 | 用效应量、反例或证明条件替代评价 |
| “可能似乎在一定程度上暗示” | 哪一层存在不确定性 | 观察用直接陈述，解释保留必要的限定。多个独立不确定性分别交代 |
| 先列长串例外再给发现 | 哪个条件会改变结论 | 关键条件与结果同句，次要边界合并到讨论或限制 |

## 中英文例子

**设计理由**

- 初稿：“有人可能会质疑，提升是否仅仅因为更多调用。我们希望强调，这一质疑已被充分考虑。”
- 若有等预算对照：“为分离调用预算的影响，我们将两种方法的调用上限都设为三次，并报告实际调用次数。”
- 若没有对照：“本文方法使用了更多调用。当前比较无法分离额外预算与策略变化的作用。”

**适用范围**

- 原句：We do not claim that our method generalizes to every language, and we readily acknowledge this limitation.
- 已知只测了英语时：We evaluated the method on English tasks. Its performance in other languages remains unknown.

**结论强度**

- 原句：Our results might possibly suggest that longer queries could be harder.
- 若观察到准确率差异：Accuracy was lower for longer queries. Differences in topic may explain the association.
- 第二句需要有主题差异这一合理解释的依据，缺证据时只保留第一句。若连观察方向也不确定，保留原始不确定性并报告区间。

## 交付前反查

- 删除自辩后，读者还能知道失败条件、限制、反方证据和未验证事项吗？
- 能否用稿件位置核对新增的对照、预算、分母或因果表达？缺证时退回原事实。
- 否定词用于真实负结果时保留。引用原话、复现说明、伦理声明与真实审稿回复按各自语境处理。
- 交付替换段落和需要补实验的问题。区分语言问题与研究缺口，后者转[实验策略](../../topconf-experiment-strategy/SKILL.md)。

参考 [Oxford 对限定语的说明](https://lifelong-learning.ox.ac.uk/hedging/)、[Monash 的科学不确定性表达](https://www.monash.edu/student-academic-success/improve-your-academic-english/strategies-for-writing-academic-english/express-uncertainty-in-writing) 和 [ARR 审稿表](https://aclrollingreview.org/reviewform)。
