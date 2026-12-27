# 英文论文全文主语审查

先问“读者读完这句应记住谁做了什么”。贡献归属、研究取舍和责任由作者承担，保留 we。算法执行的动作、数据表现和限制可直接成为句子焦点。遵循目标刊会的人称要求，全文保持作者身份一致。

## 按章节选主语

| 章节 | 优先写什么 | 适合保留 we 的地方 |
|---|---|---|
| 摘要 | 问题、关键操作、主要发现和范围 | 首次明确提出、构建或发现了什么 |
| 引言 | 具体失败、缺口、研究问题 | 作者提出的假设与设计决策。贡献列表可用一个共同主句引出平行动词 |
| 相关工作 | 既有方法或前人及其发现 | 说明本文与最近邻共享或改变的假设，避免让读者误认成果归属 |
| 方法 | 模块、输入、变量和变换 | 解释为何选择某项约束。区分研究者手工操作与系统自动行为 |
| 理论 | 定义、命题、界与条件 | 证明中的路线提示和构造。连续推导可用 Let、Suppose 或直接给推论 |
| 实验设置 | 数据来源、切分、预算和指标 | 谁筛掉样本、选择阈值、标注争议或决定停止。保持责任可见 |
| 结果与图注 | 指标、差值、适用组和例外 | 需要区分本研究的新发现与前人结论时点明归属 |
| 讨论与限制 | 最强反例、可推广范围和不确定性 | 作者的解释、猜想或未执行的验证。保留必要的限定 |
| 结论 | 读者学到了什么、何时改变做法 | 简明归纳贡献，避免按项目时间线重述全文 |

## 全文操作

1. 在合并的正文上按章节统计 we、our、us、句首 We 和连续起句位置。单独看摘要与正文。多文件 LaTeX 按主文件顺序阅读。统计时排除引语、访谈、提示词、代码和参考文献。脚本提供初筛，人工核对例外。
2. 先圈出连续 We 起句和不同段落反复出现的同一开头。给每处标记“作者选择、系统动作、实验发现、解释、行文提示”。读者需要知道执行者时，即使相邻两句都是 We 也可以保留。
3. 同一主体、同一目的的相邻动作可合并。让上句末尾的新概念成为下句主语。若对象是读者正在追踪的主题，允许用被动语态保持连贯。不要把每个 we 换成 this paper、our method 或无施事者被动句。
4. 对 We observe that、We find that、We can see that 做删前缀测试。观察可直接报告时前置结果。作者推测仍用 We hypothesize 或带限定的表达。归因、否定、统计量、时间顺序和信息权限逐项核对。
5. 交付按章热点、代表性原句与替换、保留理由和净稿。读每段首句，检查是否连成研究论证。次数变化只作描述，不设每页上限或合格百分比。

## 同一段如何改

合成原稿

> We set a budget of three calls per query. We use a router to select difficult queries. We find that recall rises from 71% to 76% on these queries. We believe the gain may reflect better coverage.

改稿

> We capped each query at three calls. The router selects difficult queries. On these queries, recall rose from 71% to 76%. Better coverage may explain the gain.

第一句保留作者选择，第二句说明系统行为，第三句保留困难样本这一范围，最后一句仍是推测。若难度是人工标注的，必须写明实际标注者。

**应保留的情况**　“We excluded incomplete records before fitting the model.” 改成 “The model excludes incomplete records.” 会把人工预处理错写成模型能力。把 “We did not evaluate other languages.” 改成 “The method fails in other languages.” 则把未测写成失败。

## 实例与依据

- [BERT 摘要](https://aclanthology.org/N19-1423/) 由作者引入模型，随后围绕模型及其可用性展开。[BART 摘要](https://aclanthology.org/2020.acl-main.703/) 在介绍和评估选择时使用作者视角，在训练与性能描述中切换主语。
- [Duke 科学写作指南](https://sites.duke.edu/scientificwriting/lesson-1-subjects-and-actions/) 强调主语与主题的一致性。[Gopen 与 Swan](https://www.cs.tufts.edu/comp/150FP/archive/george-gopen/sci.html) 讨论读者如何从句首衔接已知信息。[Purdue OWL](https://owl.purdue.edu/owl/research_and_citation/apa_style/apa_formatting_and_style_guide/apa_stylistics_basics.html) 说明第一人称对交代研究行为的作用。这些是写作参考，具体会议规则另查。
