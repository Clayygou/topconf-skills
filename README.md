# TopConf Skills

[English](README.en.md) · 简体中文

**28 个中文研究技能，覆盖计算机论文从选题到终稿的全过程。** 面向 ACL、ICLR、ICML、NeurIPS、CVPR 等会议的研究者。适合与能读取 Markdown 的 AI 助手配合，也可以作为人工研究检查表。

[从全流程开始](skills/topconf-workflow/SKILL.md) · [运行示例](#运行示例) · [方法与来源](skills/topconf-workflow/references/sources.md) · [MIT 许可](LICENSE)

## 从一个研究问题开始

假设一个检索系统的最终准确率偏低。你想训练更强的排序器，但正确答案可能根本没进入候选集合。先统计候选覆盖率和排序错误各占多少，再决定把实验预算花在检索还是排序上。

1. **找到可推翻的解释。** 用同一批任务测量正确答案进入候选池的比例，以及已经入池却被排错的比例。
2. **估算改进上限。** 固定候选池，假设排序总能选出池中正确答案。这个上限与当前结果的差距，决定纯排序策略还有多少空间。
3. **决定下一步。** 若上限不足以达到事先定义的实用收益，停止这条排序路线。若标签不完整，先补真值。若提升空间充足，再用同一候选池比较强基线。

## 使用方式

从 GitHub 的 **Code** 菜单克隆或下载仓库。保留完整目录，让助手能读取跨技能引用。技能文档可直接使用，Python 只用于运行脚本。

安装到 Claude Code 的个人技能目录，或用 `--target` 指定其他助手的目录：

```bash
python tools/install.py
python tools/install.py --check
```

第一条安装缺少的技能并更新有差异的技能，旧版移到技能目录旁的 `skills_backup`。第二条只报告差异，有差异时返回 1。拉取新版本后重跑即可同步。

在仓库根目录打开助手，复制以下任一请求。把示例问题换成自己的研究问题。

```text
读取 skills/topconf-workflow/SKILL.md，根据现有材料判断我处在哪个阶段。
列出最可能推翻研究假设的证据，以及下一项最便宜的验证。
```

```text
读取 skills/topconf-novelty-audit/SKILL.md，检查这份提案。
按问题、机制、实验条件和结论对照最近邻，给出原文位置与待核实项。
```

```text
读取 skills/topconf-adversarial-review/SKILL.md，预审这份匿名稿。
优先检查那些会改变主结论的证据缺口。每个问题给页码和最小修复。
```

## 选用技能

| 研究阶段 | 技能入口 | 产出 |
|---|---|---|
| 开始研究 | [全流程与交接](skills/topconf-workflow/SKILL.md) · [论文经验提取](skills/topconf-paper-learning/SKILL.md) · [创新发现](skills/topconf-idea-generation/SKILL.md) · [候选筛选](skills/topconf-topic-discovery/SKILL.md) | 提炼经验，提出能用廉价反例区分的候选 |
| 确认贡献 | [查新与核引](skills/topconf-literature/SKILL.md) · [创新性审计](skills/topconf-novelty-audit/SKILL.md) · [定题与停线](skills/topconf-proposal/SKILL.md) · [投稿潜力](skills/topconf-paper-potential/SKILL.md) | 核对最近邻，确定新意、证据要求和终止条件 |
| 开展实验 | [实验设计](skills/topconf-experiment-design/SKILL.md) · [执行与复现](skills/topconf-experiment-execution/SKILL.md) · [下一轮决策](skills/topconf-experiment-strategy/SKILL.md) · [统计与错误分析](skills/topconf-analysis/SKILL.md) | 冻结协议，检查分母与效应，决定是否追加预算 |
| 组织证据 | [实验表格](skills/topconf-tables/SKILL.md) · [论文配图](skills/topconf-figures/SKILL.md) · [可编辑 PPT](skills/topconf-figure-pptx/SKILL.md) · [论文叙事](skills/topconf-storytelling/SKILL.md) | 制作可追溯的主表、主图和首页提纲 |
| 成稿投稿 | [去 AI 味](skills/topconf-author-voice/SKILL.md) · [逐节写作](skills/topconf-writing/SKILL.md) · [对抗式预审](skills/topconf-adversarial-review/SKILL.md) · [投稿检查](skills/topconf-submission/SKILL.md) · [回复与终稿](skills/topconf-rebuttal/SKILL.md) | 把核心主张落实到正文，预审、回复并复核终稿 |
| 同行比较 | [同领域对标](skills/topconf-peer-benchmark/SKILL.md) · [匿名盲评](skills/topconf-blind-ranking/SKILL.md) · [校准审计](skills/topconf-acceptance-calibration/SKILL.md) | 建立参照组、定位短板、核对录用概率的验证依据 |

## 从 LaTeX 初稿或研究想法开始

[初稿入口](skills/topconf-auto-experiment/draft.md)提取候选主张、列出可能缺失的实验、生成实验代码，并将表格、矢量图和结果分析写入 LaTeX 副本。在仓库根目录用 Bash 和 Python 3.10+ 运行以下两个离线示例，数据均为合成样例。

```bash
base=skills/topconf-auto-experiment
draft="$base/scripts/draft.py"
python "$draft" "$base/examples/intake/paper.tex" --out private/draft --execute
python "$draft" --idea "Reranking improves retrieval quality." --data "$base/examples/scores" --out private/idea --execute
```

打开各自输出目录的 `filled.tex`、`gain.svg`、`gaps.md` 和 `trace.json`。原稿保持不变。去掉 `--execute` 可先看计划。每次新建计划使用新目录。

在 Slurm 集群放好获准使用的项目和数据后，提交一次即可完成执行与回填。默认使用 CPU。

```bash
sbatch "$base/scripts/draft_job.sh" private/main.tex --out private/remote
```

内置词二元组分类、BM25 长度归一化和逐样本配对分数三类实验。自定义训练可用 `--project path/to/study.json` 接入可信代码。缺少必要输入时暂停。主张提取依赖文本线索，需复核方法、证据与数据范围。

## 从写作主张到实验，再回到论文

在[主张卡](skills/topconf-auto-experiment/examples/claims.json)中声明假设、竞争解释、对照改动、预期方向和最小有用差异。以下示例在仓库根目录用 Bash 和 Python 3.10+ 运行，离线训练完整模型和两个对照，各三个种子，再检查 Markdown 草稿。

```bash
base=skills/topconf-auto-experiment
paper="$base/scripts/paper.py"
python "$paper" plan private/paper "$base/examples/base.json" "$base/examples/claims.json"
python "$paper" run private/paper --execute
python "$paper" audit private/paper "$base/examples/draft.md"
```

查看 `private/paper/outline.md` 的写作提纲与文献对话表、`evidence.json` 的逐种子差异、`reverse.md` 的段落首句与遗漏比较。草稿用 `[C1_T1]` 关联实验、`[@key]` 标记引用。脚本按标记检查，论述含义和引用真实性仍需人工核实。

远程 CUDA 训练可沿用上方变量。预装 PyTorch 和 Slurm 后，一次提交即可完成训练与提纲回填。

```bash
python "$paper" plan private/neural-paper "$base/examples/neural-base.json" "$base/examples/neural-claims.json"
sbatch "$base/scripts/paper_job.sh" private/neural-paper
```

只执行可信代码与修改。脚本按论证功能排序，保留反向和混合结果。缺件时暂停数值回填。达到开发阈值仍需独立复验。分端评审与裁决说明见[联动指南](skills/topconf-writing/references/claims.md)。

## GPU 集群与 API 双端实验

[自动实验](skills/topconf-auto-experiment/SKILL.md) · [实验记忆](skills/topconf-experiment-memory/SKILL.md) · [并行探索](skills/topconf-parallel-exploration/SKILL.md) · [实验看板](skills/topconf-experiment-dashboard/SKILL.md)

### 无人值守科研实验

**远程只提交一次**。在仓库根目录执行下列命令，默认用一张 GPU 跑 PyTorch 训练、去偏置消融和 Tanh 改 ReLU 的代码实验，每种设置三个种子。需预装 Python 3.10+ 和 CUDA 版 PyTorch。

```bash
sbatch skills/topconf-auto-experiment/scripts/unattended.sh private/neural
```

任务结束后直接查看 `private/neural/` 中的 `summary.csv`、`report.html` 和 `report.json`。同时保留权重、日志和代码差异。无人值守入口拒绝外部 API 评测。默认示例无需密钥或下载权重。集群机时和存储是否计费由站点决定。

**本地零依赖试跑**，使用 Python 标准库训练回归模型。

```bash
python skills/topconf-auto-experiment/scripts/autopilot.py private/cpu skills/topconf-auto-experiment/examples/study.json --execute
```

[通用实验指南](skills/topconf-auto-experiment/study.md) · [PyTorch 适配示例](skills/topconf-auto-experiment/examples/neural.py) · [自动消融配置](skills/topconf-auto-experiment/examples/grid.json) · [本地生成与评审](skills/topconf-auto-experiment/examples/local.json)

可接入自定义 Python 训练入口和数值指标。执行器在独立副本中自动应用预设代码改动，按相同种子计算配对收益。开放式评测可用本地模型，也可单独启用可能收费的 API 端。

### 分类提示词示例

在仓库根目录用 Python 3.10+ 运行。示例仅用标准库，两轮共模拟 40 次调用，无需联网、显卡或密钥。

```bash
python skills/topconf-auto-experiment/scripts/experiment.py init private/demo skills/topconf-auto-experiment/examples/demo.json
python skills/topconf-auto-experiment/scripts/experiment.py loop private/demo
```

打开 `private/demo/report.html` 查看趋势，查 `report.json` 追溯分端用量和退化样本。示例中，否定词规则让四条合成样本的准确率从 50% 升至 100%，第二轮沿用该方案。数字仅用于检查流程。

[真实部署指南](skills/topconf-auto-experiment/deployment.md) 包含 Slurm 数组、vLLM、兼容对话接口、分端回传和恢复命令。真实初始化与执行都要显式加 `--live`。仅发送已获授权的数据，另设费用上限。运行产物保留在私有目录。

脚本用于有标准标签的分类任务，逐轮测试预设提示改动。两端均不退化且平均提升达标时，选增益最高者。缺件或失败则暂停。开发结束后冻结方案，另用独立留出集复验。

## 近期查新

立项前先查最近 6 个月的预印本，再读最近邻的附录。决定性对照有时只出现在附录表格里。只需 Python 标准库。检索词会发送给 arXiv，不要写入未公开内容。

```bash
python skills/topconf-literature/scripts/arxiv_search.py search '"candidate recall" reranking' '"multi-stage ranking"' --months 6 --out private/recent.md
python skills/topconf-literature/scripts/arxiv_search.py read 2610.03130 --find "candidate recall" "reranking"
```

`search` 合并多条检索词的结果，保存 Markdown 与 JSON，记录每条的命中数、截断和失败。`read` 在 arXiv 的 HTML 全文中查词，附录段落优先显示。没有 HTML 版本时需手动读 PDF。工具不判断新颖性，也不覆盖 OpenReview 和仅见于论文集的论文。检索词写法与判定标准见[近期检索与附录核对](skills/topconf-literature/references/recent-search.md)。

## 中英文论文去 AI 味

英文全文可运行 `python skills/topconf-author-voice/scripts/check_revision.py --voice private/draft.tex`，或再追加改稿路径进行前后对照。按章节查看 we、our、us 次数、连续 We 起句行号和可前置的结果。分句与章节识别为启发式，单次读取一个版本文件，不展开 LaTeX 子文件。参见[全文主语审查](skills/topconf-author-voice/references/first-person.md)。

写初稿可先做[论文主线与实验论证](skills/topconf-storytelling/references/story.md)，再画[Figure 1 两版草图](skills/topconf-figures/references/figure-one.md)。润色时按[避免防御性写作](skills/topconf-author-voice/references/direct-writing.md)把预设质疑改成可核验的设计理由。脚本会提示部分常见自辩措辞，最终按语境判断。

使用 [作者风格与证据保真](skills/topconf-author-voice/SKILL.md) 精修现稿。可直接要求助手“按我的原有术语逐段删除模板化表达，保留数字、引文和结论强度，给出净稿和需核对的改动”。

```bash
python skills/topconf-author-voice/scripts/check_revision.py private/before.tex
python skills/topconf-author-voice/scripts/check_revision.py private/before.tex private/after.tex
```

单文件模式提示可复核的中英文套话。双文件模式还会比较数字、部分单位、常见 LaTeX 引文、公式和限定词的出现次数，发现差异时返回 1。只需 Python 标准库，支持 UTF-8 纯文本、Markdown 和 LaTeX。请人工核对数值归属、语义与引用位置。工具不估算 AI 生成比例。[示例与研究依据](skills/topconf-author-voice/references/editing.md)

## 匿名盲评

借鉴 [P-Accept](https://github.com/mikutyan4/P-Accept) 的相对排名方法。开题时比较同类论文的证据要求，成稿时用固定组修订，最后用独立留出组复评。上游项目可选，完整多模态评审和概率模型请按上游说明另行运行。

准备已脱敏的 UTF-8 稿件 `private/draft.txt` 和参照目录 `private/peers/`，每篇参照一个 `.txt` 文件。默认建议 10 篇，工具最低支持 2 篇。以下命令使用标准库，输入留在本机。

```bash
python skills/topconf-blind-ranking/scripts/blind_review.py prepare private/draft.txt private/peers private/review --rounds 3
```

1. 每轮只给隔离的评审者该轮目录副本。检查正文内的身份线索，协调者私存 `private-key.json`。工具只改文件名和顺序，正文脱敏由使用者负责。
2. 按[六维评审流程](skills/topconf-blind-ranking/SKILL.md)分别评议并记录页码。协调者把每轮每维从强到弱的完整编号写进 `private/review/ballot.json`，例如三篇时填 `["Paper_02", "Paper_01", "Paper_03"]`。换序对决和未评原因另记。
3. 运行 `python skills/topconf-blind-ranking/scripts/blind_review.py summarize private/review` 获取各轮名次、中位数与范围。工具只做文本编排和排名汇总。仅有已录用参照时，不能从名次推导个人录用概率。

## 运行示例

建议使用 Python 3.10+ 和独立虚拟环境。在仓库根目录执行以下命令。示例使用 8 个合成任务，无需模型密钥或远程集群。

```bash
python -m pip install -r requirements.txt
python tools/report.py examples/paired.csv out --expected 8 --plot
python tools/audit.py examples/paired.csv out out/table.tex
python skills/topconf-figure-pptx/scripts/build_pptx.py out/diagram.pptx Input Retrieval Decision
```

| 输出 | 内容 |
|---|---|
| `out/summary.json` | 任务数、两组均值、配对差值与 95% 区间 |
| `out/table.tex` | 可用 `\input{out/table.tex}` 嵌入论文的表格 |
| `out/effect.pdf` | 含零参考线的差值及区间图 |
| `out/diagram.pptx` | 由原生矩形、可编辑标签和连接箭头组成的线性示意图，支持 2 至 5 个短标签 |

示例基线均值 50%，方法均值 57.5%，差值 **+7.5 个百分点**，配对自助法 95% 区间约为 **[−1.25, 17.50]**。区间包含零，这组演示数据仍容许小幅损失。

### 换成自己的数据

- 按 [CSV 示例](examples/paired.csv) 提供三列 `task,baseline,method`。每行一个独立任务，两种方法的得分均在 0 到 1 之间，任务等权。先根据实验协议处理重复、超时和缺失，再生成输入。
- 将 `--expected` 改为计划的独立任务数。脚本检查数量、重复 ID 和分数范围。另行核对任务身份、数据版本与预登记清单。
- 脚本按任务成对重抽 5,000 次，固定随机种子 42。聚类抽样、多层效应或需要从计数重算的指标应按 [分析指南](skills/topconf-analysis/references/analysis.md) 调整。
- 仅生成 JSON 与 LaTeX 时可省略 `--plot`，报告与核对只用标准库。重复运行会更新同名产物，不同实验使用不同输出目录。
- `audit.py` 复算示例报告并核对表中各行。可追加多个 UTF-8 稿件路径以提示邮箱、本机路径及部分作者命令。仍需人工核对匿名 PDF、图像、链接和元数据。

## 管理研究记录

复制模板到独立研究目录，按项目需要填写。[研究状态](templates/research_state.json) 记录当前决定与已查看的切分，[主张证据表](templates/claim_evidence.csv) 关联结论与来源，[实验账本](templates/experiment_ledger.jsonl) 给出单次运行记录示例。

远程实验采用三个阶段决定。**GO** 只推进已通过的阶段，**HOLD** 写明最小缺件，**STOP** 记录反证或资源上限。详见[远程验证规范](skills/topconf-experiment-execution/references/remote.md)。

## 贡献与许可

欢迎提交可复现的失败案例、跨学科改进或工具修复。提交前运行 `python -m unittest discover tests`，测试不联网。请用合成或获准公开的数据，附触发请求、实际结果和预期行为。会议规则引用当届官方原文。

本仓库原创文档与代码采用 [MIT](LICENSE) 许可。设计参考与方法来源见[来源索引](skills/topconf-workflow/references/sources.md)。链接的外部项目与素材遵循各自的许可。
