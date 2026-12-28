# 近期检索与附录核对

用于立项、冻结协议和投稿前。目标是尽早找到能推翻选题的论文。脚本位于 `topconf-literature/scripts/arxiv_search.py`，只用 Python 标准库。检索词会发送给 arXiv，不要写入未公开的数据、方法名或机构信息。

## 一、按四类意思写检索词

每类至少一条，先用领域内的常见词，避开自造术语。

| 类别 | 要回答的问题 | 示例（检索重排选题） |
|---|---|---|
| 失败现象 | 谁已经报告过这个问题 | `"candidate recall" reranking` |
| 机制 | 谁用过同样的操作 | `"adaptive retrieval" depth` |
| 最简单的解法 | 谁证明过便宜规则就够用 | `reranking "strong baseline"` |
| 旧名称与邻域 | 换个叫法是否早已解决 | `"multi-stage ranking"` |

```bash
python scripts/arxiv_search.py search '"candidate recall" reranking' '"adaptive retrieval" depth' 'reranking "strong baseline"' '"multi-stage ranking"' --months 6 --cat cs.CL cs.IR --out private/recent.md
```

- 同一条里的词必须全部出现。词越多，漏检越多。零命中时先减词或换词。
- 可直接使用 arXiv 字段语法，例如 `ti:reranking AND abs:"candidate recall"`。
- `--cat` 会排除交叉领域。结果太少时去掉它再查一次。
- 时间按首次提交日期计算。旧论文的新版本不在窗口内，需要时用 `--since` 扩大范围。
- 状态为 `truncated` 时收窄检索词或提高 `--limit`。状态为 `FAILED` 时重跑，不能记作零命中。

## 二、读正文和附录

排序只反映检索词重合与 arXiv 相关度。先通读题目和摘要，自己挑出最像的 3 至 5 篇，再逐篇定位。

```bash
python scripts/arxiv_search.py read 2610.03130
python scripts/arxiv_search.py read 2610.03130 --find "candidate recall" "reranking"
```

第一条列出全部章节并标明附录。第二条查找词语，优先显示附录段落。默认匹配完整单词，查词形变化时加 `--regex`，例如 `"rerank\w*"`。

每篇至少查三组词：本题的触发条件、最简单的解法、作者声明的局限。定位后回原文读完整段落和表格。没有 HTML 版本时读 PDF，比较保持未决。

## 三、留档与判定

| 论文与版本 | 覆盖了哪部分主张 | 原文位置 | 最简单解法的结果 | 未覆盖条件 | 判定 |
|---|---|---|---|---|---|
| arXiv ID 与版本 | 问题、机制、证据或结论 | 节、表或附录编号 | 数值与设置 | 作者明说或本文核实 | 已覆盖／条件性增量／待核实／有分歧 |

- 已有论文测过本题的触发条件，且简单规则已经够用，判 STOP。
- 只读过摘要的论文不能支撑“无人做过”。
- 报告写清检索词、日期、时间窗和未覆盖来源。OpenReview、论文集和非 arXiv 论文另行检索。
