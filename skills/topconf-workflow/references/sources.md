# 经验与来源索引

本项目独立编写研究流程与示例。上游项目提供方法参考和可按需调用的工具。会议规则按目标届次官方原文执行。经验性的篇幅、分数、数据集数、种子数及审稿习惯只用于提示检查。

| 来源 | 采纳内容及边界 |
|---|---|
| [local-autoresearch](https://github.com/conglu1997/local-autoresearch) · [autoresearch](https://github.com/karpathy/autoresearch) | 参考父方案、保留或放弃、固定资源比较。此处用预设提示变体、请求上限和两端分项裁决。 |
| [Optuna](https://optuna.readthedocs.io/en/stable/tutorial/10_key_features/004_distributed.html) · [Ray Tune](https://docs.ray.io/en/latest/tune/tutorials/tune-fault-tolerance.html) | 参考分布式试验和恢复机制。这里用文件保留任务状态，无需安装这两个框架。 |
| [Slurm](https://slurm.schedmd.com/job_array.html) · [vLLM](https://docs.vllm.ai/en/latest/serving/openai_compatible_server/) | 作业数组分片和兼容接口部署，按本地集群与模型版本预检。 |
| [P-Accept](https://github.com/mikutyan4/P-Accept) · [验证结果](https://github.com/mikutyan4/P-Accept/blob/main/RESULTS.md) | 参考匿名相对排名、分维度评审和换序对决。仓库自带工具仅作文本编排与描述性汇总。上游模型、权重和论文数据由上游管理。 |
| [Supervisor-Skills](https://github.com/HKUSTDial/Supervisor-Skills) | 选题维度、技术稿与 Benchmark 稿设计、动机图/总览图、引言策略 |
| [K-Dense Scientific Agent Skills](https://github.com/K-Dense-AI/scientific-agent-skills/blob/main/docs/skills.md) | 分析与数据图审计、可访问性、多面板、缺失和不确定性 |
| [Academic Research Skills](https://github.com/Imbad0202/academic-research-skills) · [Codex 版](https://github.com/Imbad0202/academic-research-skills-codex) | 主张溯源、预审、修订、引用与 LaTeX 核查。按上游授权使用相关材料 |
| [ARIS](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep) | 实验桥接、监控、状态恢复、分析、交叉审查。并发、预算与权限由项目决定 |
| [Academic Figure Skills](https://github.com/Azhi-ss/academic-figure-skills) | 图意提取、参考驱动概念构图、分层 PPTX |
| [Paper Plot Skills](https://github.com/Trae1ounG/paper-plot-skills) | Matplotlib 数据图样式和参考版式 |
| [Nature Skills](https://github.com/Yuan1z0825/nature-skills) · [nature-image2ppt](https://github.com/Yuan1z0825/nature-skills/tree/main/skills/nature-image2ppt) | 脚本科学绘图、已有图像重建。适用于既有图像的对象级重建 |
| [Vivid Illustration](https://github.com/yjz211/vivid-illustration-skill) · [许可](https://github.com/yjz211/vivid-illustration-skill/blob/main/LICENSE) | 可编辑架构 PPTX，以独立工具候选评估。按使用范围核对许可 |
| [arXiv API](https://info.arxiv.org/help/api/index.html) · [使用条款](https://info.arxiv.org/help/api/tou.html) | 近期检索工具的数据来源，请求间隔至少 3 秒。Thank you to arXiv for use of its open access interoperability. |
| [Top-Conf Figure Gallery](https://qwdwqfwq.github.io/topconf-paper-figure-gallery/) | 同会同类 Figure 1 构图参考，图源回到论文 |
| [ARR 审稿表](https://aclrollingreview.org/reviewform) · [ARR 作者清单](https://aclrollingreview.org/authorchecklist) · [Responsible NLP](https://aclrollingreview.org/responsibleNLPresearch/) | 审查贡献与证据、程序性要求、伦理与披露 |
| [NeurIPS 论文清单](https://neurips.cc/public/guides/PaperChecklist) · [ICLR 作者指南示例](https://iclr.cc/Conferences/2027/AuthorGuidelines) · [ICML 作者指南示例](https://icml.cc/Conferences/2026/AuthorInstructions) · [CVPR 作者指南示例](https://cvpr.thecvf.com/Conferences/2027/AuthorGuidelines) | 会议规则入口。年份链接用于导航和示例 |
| [NLP 统计检验指南](https://aclanthology.org/P18-1128/) · [调参预算与结果报告](https://aclanthology.org/D19-1224/) · [后续方法审查](https://aclanthology.org/2020.acl-main.246/) | 按任务与指标选检验，报告调参和比较成本，核对估计方法 |
