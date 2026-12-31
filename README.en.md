# TopConf Skills

English · [简体中文](README.md)

**28 Chinese-language research skills for computer science papers**, from choosing a question to preparing the camera-ready version. Use them with a Markdown-capable assistant or as checklists for your own work. This guide is in English. You can ask the assistant to respond in English.

[Start with the workflow](skills/topconf-workflow/SKILL.md) · [Blind review](#blind-review) · [Run the examples](#run-the-examples) · [Sources](skills/topconf-workflow/references/sources.md) · [MIT license](LICENSE)

## Start with a research decision

Suppose a retrieval system often returns the wrong answer. Should you train a stronger reranker?

1. Measure how often the correct answer enters the candidate pool and how often the ranker misses an answer already in the pool.
2. Hold the pool fixed. An oracle that always picks a correct answer when one exists gives an upper bound on reranking gains.
3. Compare the headroom with your minimum useful gain. If the ceiling is too low, investigate retrieval. If labels are incomplete, validate them first. Otherwise, compare strong rankers on the same candidates.

## Use the skills

Clone the repository or download it from the GitHub **Code** menu. Keep the directory structure intact for cross-references. The Markdown workflows work without installing Python.

Install the skills for Claude Code, or pass `--target` for another assistant's skill directory:

```bash
python tools/install.py
python tools/install.py --check
```

The first command adds missing skills and updates those that differ, moving old copies to `skills_backup` next to the skill directory. The second only reports differences and exits with 1 if it finds any. Rerun after pulling a new version.

Open the repository in your assistant and try one of these prompts.

```text
Read skills/topconf-workflow/SKILL.md. Identify the current research stage,
the strongest evidence against my hypothesis, and the cheapest decisive test.
```

```text
Read skills/topconf-novelty-audit/SKILL.md. Compare this proposal with its
closest predecessors by question, mechanism, conditions and conclusion.
Cite specific passages and flag unresolved comparisons.
```

```text
Read skills/topconf-adversarial-review/SKILL.md. Review this anonymous draft.
Prioritize gaps that could change the main conclusion. Give a page reference
and the smallest useful fix for each issue.
```

## Skill directory

| Stage | Skills | What you get |
|---|---|---|
| Discovery | [Workflow](skills/topconf-workflow/SKILL.md) · [Learn from papers](skills/topconf-paper-learning/SKILL.md) · [Generate ideas](skills/topconf-idea-generation/SKILL.md) · [Screen topics](skills/topconf-topic-discovery/SKILL.md) | Candidate questions with inexpensive falsification tests |
| Contribution | [Literature](skills/topconf-literature/SKILL.md) · [Novelty audit](skills/topconf-novelty-audit/SKILL.md) · [Proposal](skills/topconf-proposal/SKILL.md) · [Venue fit](skills/topconf-paper-potential/SKILL.md) | Closest work, defensible claims and stopping conditions |
| Experiments | [Design](skills/topconf-experiment-design/SKILL.md) · [Execution](skills/topconf-experiment-execution/SKILL.md) · [Next experiment](skills/topconf-experiment-strategy/SKILL.md) · [Analysis](skills/topconf-analysis/SKILL.md) | A frozen protocol, reproducible estimates and a budget decision |
| Presentation | [Tables](skills/topconf-tables/SKILL.md) · [Figures](skills/topconf-figures/SKILL.md) · [Editable slides](skills/topconf-figure-pptx/SKILL.md) · [Narrative](skills/topconf-storytelling/SKILL.md) | Traceable tables, figures and a first-page outline |
| Submission | [Author voice](skills/topconf-author-voice/SKILL.md) · [Writing](skills/topconf-writing/SKILL.md) · [Adversarial review](skills/topconf-adversarial-review/SKILL.md) · [Submission checks](skills/topconf-submission/SKILL.md) · [Rebuttal](skills/topconf-rebuttal/SKILL.md) | Evidence-backed revisions and final checks |
| Peer comparison | [Benchmark](skills/topconf-peer-benchmark/SKILL.md) · [Blind ranking](skills/topconf-blind-ranking/SKILL.md) · [Calibration audit](skills/topconf-acceptance-calibration/SKILL.md) | Matched peers, weaknesses by dimension and a check on probability claims |

## Start with a LaTeX draft or an idea

The [draft runner](skills/topconf-auto-experiment/draft.md) extracts candidate claims, flags possible evidence gaps, prepares experiment code and inserts a table, a vector chart and a short results analysis into a new TeX file. Run these offline examples from the repository root with Bash and Python 3.10+. Both use synthetic fixtures.

```bash
base=skills/topconf-auto-experiment
draft="$base/scripts/draft.py"
python "$draft" "$base/examples/intake/paper.tex" --out private/draft --execute
python "$draft" --idea "Reranking improves retrieval quality." --data "$base/examples/scores" --out private/idea --execute
```

Open `filled.tex`, `gain.svg`, `gaps.md` and `trace.json` in the output directory. The original source stays unchanged. Omit `--execute` to inspect the plan first. Use a fresh output directory for each new plan.

On Slurm, put the approved project and data on the cluster and submit once. The default job uses CPU.

```bash
sbatch "$base/scripts/draft_job.sh" private/main.tex --out private/remote
```

The built-in recipes cover bigram text classification, BM25 length normalization and paired scores. Use `--project path/to/study.json` for trusted custom training code. Missing inputs produce HOLD. Claim detection uses text cues and requires review. Development numbers alone cannot establish a scientific claim.

## From a claim to an experiment and back

Define a hypothesis, competing explanation, comparison, expected winner and minimum useful difference in [claims.json](skills/topconf-auto-experiment/examples/claims.json). From the repository root, run the offline example with Bash and Python 3.10+. It trains three variants across three seeds and checks a Markdown draft. No API credentials are required.

```bash
base=skills/topconf-auto-experiment
paper="$base/scripts/paper.py"
python "$paper" plan private/paper "$base/examples/base.json" "$base/examples/claims.json"
python "$paper" run private/paper --execute
python "$paper" audit private/paper "$base/examples/draft.md"
```

Read `private/paper/outline.md` for the argument and literature prompts, `evidence.json` for paired differences, and `reverse.md` for paragraph openings, citations and missing test links. Mark comparisons as `[C1_T1]` and citations as `[@key]`. These checks use explicit markers. Verify the prose, references and interpretation yourself.

For one unattended CUDA job with PyTorch and Slurm, reuse the variables above.

```bash
python "$paper" plan private/neural-paper "$base/examples/neural-base.json" "$base/examples/neural-claims.json"
sbatch "$base/scripts/paper_job.sh" private/neural-paper
```

Only run trusted sources and edits. The script orders planned tests by purpose, preserves mixed and opposite outcomes, and withholds numerical conclusions on incomplete returns. A threshold match is descriptive development evidence. Use independent confirmation before making broader claims. See the [workflow guide](skills/topconf-writing/references/claims.md) for split evaluation and status codes. The generated editorial prompts are in Chinese.

## GPU and API experiments

[Automatic trials](skills/topconf-auto-experiment/SKILL.md) · [Experiment memory](skills/topconf-experiment-memory/SKILL.md) · [Parallel exploration](skills/topconf-parallel-exploration/SKILL.md) · [Dashboard](skills/topconf-experiment-dashboard/SKILL.md)

### Unattended research jobs

**One Slurm submission** runs PyTorch training, a bias ablation and a Tanh-to-ReLU source edit across three seeds. Run from the repository root on a cluster with Python 3.10+, CUDA PyTorch and one available GPU.

```bash
sbatch skills/topconf-auto-experiment/scripts/unattended.sh private/neural
```

The job writes checkpoints, logs, a source diff, `summary.csv`, `report.html` and `report.json` under `private/neural/`. The autopilot rejects external API evaluation. The supplied training example needs no credentials or model downloads. Check cluster charges and quotas separately.

**CPU quick start** trains a regression model using only the Python standard library.

```bash
python skills/topconf-auto-experiment/scripts/autopilot.py private/cpu skills/topconf-auto-experiment/examples/study.json --execute
```

[Study guide](skills/topconf-auto-experiment/study.md) · [PyTorch adapter](skills/topconf-auto-experiment/examples/neural.py) · [Ablation grid](skills/topconf-auto-experiment/examples/grid.json) · [Local generation and judging](skills/topconf-auto-experiment/examples/local.json)

Bring a trusted Python entry point and numeric metrics. The runner applies declared edits to per-job copies and computes paired gains across seeds. Open-ended evaluation supports local model scoring or an optional separate API worker. External requests require explicit opt-in and may cost money.

### Classification prompt demo

Run a two-round prompt comparison from the repository root with Python 3.10+ and the standard library. The fixture simulates 40 calls without network access or credentials.

```bash
python skills/topconf-auto-experiment/scripts/experiment.py init private/demo skills/topconf-auto-experiment/examples/demo.json
python skills/topconf-auto-experiment/scripts/experiment.py loop private/demo
```

Open `private/demo/report.html` and inspect `report.json`. The synthetic negation rule raises accuracy from 50% to 100% on four examples. Round two retains that parent. These values test the workflow only.

[Live deployment guide](skills/topconf-auto-experiment/deployment.md) covers Slurm arrays, vLLM, compatible chat endpoints, separate returns and recovery. Both initialization and execution require `--live` for real calls. Use approved inputs and enforce spending limits externally. Keep all run files private.

The runner tests predefined prompt additions on labeled classification tasks. It promotes the best mean gain above or at the threshold only if neither endpoint regresses. Missing or failed records pause selection. Freeze the final prompt before independent confirmation.

## Recent literature

Before committing to a topic, search the last six months of preprints and read the appendices of the closest papers. Decisive controls are sometimes reported only there. The script uses the Python standard library. Queries are sent to arXiv, so leave out unpublished details.

```bash
python skills/topconf-literature/scripts/arxiv_search.py search '"candidate recall" reranking' '"multi-stage ranking"' --months 6 --out private/recent.md
python skills/topconf-literature/scripts/arxiv_search.py read 2610.03130 --find "candidate recall" "reranking"
```

`search` merges several queries, saves Markdown and JSON, and records match counts, truncation and failures for each query. `read` locates terms in arXiv's HTML full text and lists appendix passages first. Papers without an HTML version need a manual PDF check. The tool does not judge novelty and does not cover OpenReview or venue-only papers. See the [query and decision guide](skills/topconf-literature/references/recent-search.md) (in Chinese).

## Editing for author voice

Run `python skills/topconf-author-voice/scripts/check_revision.py --voice private/draft.tex` and optionally append a revision path. The [first-person review](skills/topconf-author-voice/references/first-person.md) counts we, our and us by section, locates repeated We openings and flags possible result-first edits. Sentence and heading detection are approximate. Supply one consolidated file per version. LaTeX includes are not expanded.

Start with the [central claim and experimental argument](skills/topconf-storytelling/references/story.md), sketch [two Figure 1 layouts](skills/topconf-figures/references/figure-one.md), then [revise defensive prose](skills/topconf-author-voice/references/direct-writing.md). The local checker flags some common defensive phrases for contextual review.

Use [Author voice and evidence preservation](skills/topconf-author-voice/SKILL.md) to revise Chinese or English drafts. Try “Remove generic phrasing paragraph by paragraph. Preserve my terminology, numerical results, citations and strength of claims. Return clean prose and flag substantive changes.”

```bash
python skills/topconf-author-voice/scripts/check_revision.py private/before.tex
python skills/topconf-author-voice/scripts/check_revision.py private/before.tex private/after.tex
```

With one file, the local tool flags common stock phrases. With two, it also compares counts of numbers, selected units, common LaTeX citations, math spans and qualifiers. Exit code 1 means a difference needs review. It uses only the Python standard library and reads UTF-8 text, Markdown and LaTeX. Check attribution, meaning and citation placement manually. It does not estimate an AI percentage. See [examples and research](skills/topconf-author-voice/references/editing.md).

## Blind review

This workflow draws on [P-Accept](https://github.com/mikutyan4/P-Accept). Compare evidence requirements at the proposal stage, use a fixed peer group for revisions and reserve a disjoint group for final evaluation. For the full multimodal protocol and prediction model, run the optional upstream project separately.

Prepare a de-identified UTF-8 draft at `private/draft.txt` and one UTF-8 `.txt` file per peer under `private/peers/`. Aim for ten peers. The local utility accepts at least two and uses only the Python standard library.

```bash
python skills/topconf-blind-ranking/scripts/blind_review.py prepare private/draft.txt private/peers private/review --rounds 3
```

1. Give each isolated reviewer a copy of only their round directory. The coordinator keeps `private-key.json` private. The utility randomizes filenames and order. Remove identifying information from the text yourself.
2. Collect separate rankings for novelty, methodology, experiments, clarity, resistance to critical objections and overall quality. Ask for supporting passages. Fill each array in `private/review/ballot.json` with every ID once, strongest first. For three documents an example is `["Paper_02", "Paper_01", "Paper_03"]`. Record swapped-order comparisons and abstentions separately.
3. Run `python skills/topconf-blind-ranking/scripts/blind_review.py summarize private/review` to print per-round ranks, medians and ranges. The tool handles text preparation and aggregation only. An accepted-only comparison group cannot establish an individual acceptance probability. Check [calibration requirements](skills/topconf-acceptance-calibration/SKILL.md) before reporting predictions.

## Run the examples

Use Python 3.10+ in a virtual environment. Run from the repository root. The eight synthetic tasks require no API keys or remote infrastructure.

```bash
python -m pip install -r requirements.txt
python tools/report.py examples/paired.csv out --expected 8 --plot
python tools/audit.py examples/paired.csv out out/table.tex
python skills/topconf-figure-pptx/scripts/build_pptx.py out/diagram.pptx Input Retrieval Decision
```

| File | Contents |
|---|---|
| `out/summary.json` | Task count, group means, paired difference and 95% interval |
| `out/table.tex` | LaTeX table for `\input{out/table.tex}` |
| `out/effect.pdf` | Paired difference and interval with a zero reference line |
| `out/diagram.pptx` | Editable linear diagram with native shapes and connected arrows, supporting two to five short labels |

The example goes from 50% to 57.5%. The paired difference is **+7.5 percentage points** with a bootstrap 95% interval of approximately **[−1.25, 17.50]**. The interval also allows a small loss.

### Use your own data

- Follow the [CSV example](examples/paired.csv) with columns `task,baseline,method`. Supply one equally weighted independent task per row and scores between 0 and 1. Resolve repeated runs, missing observations and timeouts according to your protocol first.
- Set `--expected` to the planned task count. The script checks counts, duplicate IDs and score ranges. Verify identities and versions against the frozen manifest separately.
- The script resamples paired tasks 5,000 times with seed 42. Adapt the [analysis plan](skills/topconf-analysis/references/analysis.md) for clustered data, multilevel effects or metrics recomputed from counts.
- Omit `--plot` for standard-library-only JSON and LaTeX generation. Use a distinct output directory for each experiment because repeated runs update files with the same names.
- The audit recomputes results and checks the generated table. Append UTF-8 manuscript paths to flag potential emails, local paths and selected author commands. Review the rendered PDF, images, links and metadata manually.

## Research records

Copy the [research state](templates/research_state.json), [claim–evidence map](templates/claim_evidence.csv) and [experiment ledger](templates/experiment_ledger.jsonl) to a private project directory. Replace the sample entry with your own records.

For remote experiments, **GO** authorizes the next specified stage, **HOLD** identifies missing evidence, and **STOP** records a falsifying result or resource limit. See the [remote validation protocol](skills/topconf-experiment-execution/references/remote.md).

## Contributions and license

Contributions are welcome. Run `python -m unittest discover tests` first. The tests work offline. Include a reproducible request, observed behavior and expected outcome using synthetic or shareable data. Link to the official edition-specific source for conference policies.

Original code and documentation are available under the [MIT license](LICENSE). See the [source index](skills/topconf-workflow/references/sources.md) for design influences. External projects and assets retain their respective licenses.
