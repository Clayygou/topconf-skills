# 通用科研实验 / General studies

本页命令在仓库根目录执行。Python 3.10+，Bash。预先安装训练所需依赖。仅运行可信代码和配置。副本提供文件隔离，程序仍有当前用户权限。严格离线时使用禁外网节点和无密钥环境。数据、日志、模型和报告放在 private/。

Run from the repository root with Python 3.10+ and Bash. Install training dependencies in advance. Review source files and replacements as executable code. Copies are not a security sandbox. For strict offline use choose a node with egress disabled and no credentials. Keep all run artifacts private.

## 一次提交 / Single submission

```bash
base=skills/topconf-auto-experiment
sbatch "$base/scripts/unattended.sh" private/neural
```

- 默认顺序执行 [neural.json](examples/neural.json)，一张 CUDA GPU，Slurm 两小时时限。按站点预设队列、账户、内存、Python 环境和配额。任务结束读取 private/neural/report.html。运行中无需交互。不会自动购买资源、申请额外预算或重提作业。
- Defaults to nine PyTorch jobs in sequence on one CUDA GPU with a two-hour Slurm limit. Configure site resources and the Python environment first. Read private/neural/report.html after completion. No external API requests by the built-in autopilot. GPU hours, storage and custom code may still incur costs.
- CPU，无 Slurm / CPU without Slurm

```bash
python "$base/scripts/autopilot.py" private/cpu "$base/examples/study.json" --execute
```

- 本地开放生成与评审需预装 vLLM，提前将 TOPCONF_MODEL_PATH 设置为支持对话模板的本地权重目录。只在回环地址启动服务。示例用同一模型自评，正式论文需独立裁判及人工抽查。
- For local generation and judging, install vLLM and export TOPCONF_MODEL_PATH pointing to cached chat weights before submission. The worker starts a loopback service after jobs finish. Self-judging is a development check. Validate with independent judges and human review.

```bash
sbatch "$base/scripts/unattended.sh" private/local "$base/examples/local.json"
```

## 适配项目 / Adapter contract

- 将[训练入口](examples/train.py)和[配置](examples/study.json)复制到私有目录。files 仅列配置所在目录内的 Python 源文件，保留子目录。数据和依赖另行挂载。data_version 填实际数据快照哈希，另记权重版本与环境。执行器不校验外部挂载内容。
- List Python sources relative to the config. Mount data separately and record immutable versions. External dependencies, data and weights are not hashed automatically. Each job runs `python entry.py input.json output.json` in its own directory. Read seed, params, device and data_version. Save checkpoints in that directory. Honor the requested device and seed.
- 输出必须包含 metrics，所有指标为有限数值。metric 指定主指标，direction 为 min 或 max。生成评审关闭时 evaluation 填 null。生成评审开启时所有任务共享有序样本 ID 和原始问题。
- Return finite numeric metrics such as `{"metrics":{"mse":0.1,"mae":0.2}}`. For local answers add samples with id, prompt and answer, as in [judge.json](examples/judge.json). For endpoint generation provide id, prompt and instruction as in [generate.py](examples/generate.py). Keep IDs and questions identical across jobs. The generation demo tracks prompt length as a cost proxy and reports judgment separately.
- 每个变体继承 full，params 浅层覆盖。edits 按顺序在副本内唯一精确替换，每次编译检查在该变体全部替换完成后进行。代码修改由配置定义，不会自主编写任意新算法。
- Every variant starts from full. Parameter overrides are shallow. Each old string must match exactly once. The runner compiles the final Python sources and records changes.diff. Review edits that might change the scoring protocol. Use the grid below to generate one-factor variants without an LLM.

```bash
mkdir -p private/grid
cp "$base/examples/"{base.json,grid.json,train.py} private/grid/
python "$base/scripts/expand.py" private/grid/base.json private/grid/grid.json private/grid/expanded.json
python "$base/scripts/autopilot.py" private/grid-run private/grid/expanded.json --execute
```

## 可选并行与 API / Optional arrays and external scoring

作业数组使用共享目录，按任务序号取模分片。数组从零连续编号。下例两片结束后自动汇总。首次提交前确认 GO 判据、站点费用及资源上限。

Use a shared filesystem with exclusive creation. Submit a zero-based contiguous array. The dependent job also runs after failures so missing records are visible.

```bash
runner="$base/scripts/study.py"
python "$runner" init private/array "$base/examples/neural.json"
jid=$(sbatch --parsable --array=0-1%2 "$base/scripts/train_job.sh" private/array)
sbatch --dependency="afterany:${jid%%;*}" --wrap="python $runner merge private/array"
```

仅在允许外部请求时使用以下流程。初始化前设置 TOPCONF_API_MODEL。评审端用 TOPCONF_API_URL 指定完整 HTTPS 对话路径，TOPCONF_API_KEY 由环境注入。需要 GPU 服务生成时使用 [generate.json](examples/generate.json) 和对应 TOPCONF_GPU_MODEL、TOPCONF_GPU_URL、TOPCONF_GPU_KEY。可将 generator 和 judge 设为 api 仅使用 API。不同角色共用同端时使用同一个模型。

External scoring can cost money. Set TOPCONF_API_MODEL before init. Supply TOPCONF_API_URL ending in /v1/chat/completions and optional TOPCONF_API_KEY only on the evaluation host. For GPU generation set the matching TOPCONF_GPU variables. HTTPS is required except on loopback. Freeze models before init. The example below trains on CPU and calls an API judge. Adapt the training entry and device for CUDA.

```bash
python "$runner" init private/paired "$base/examples/judge.json"
python "$runner" work private/paired --execute
python "$runner" export private/paired private/review
# Review packet.json before transferring it to the evaluation host.
python "$runner" evaluate private/review --live
# Return the review directory to the coordinator.
python "$runner" merge private/paired --packet private/review
```

只传评审包和同版本执行器。评审包含问题、回答或指令及评分标准，人工确认可发送。每题一次评分，如需生成再加一次。裁判须返回 0 到 1 范围的 JSON 数值，如 `{"score":0.8}`。限制 max_jobs、max_calls、max_tokens 和 timeout。金额与 GPU 时长另行控制。

Transfer only the reviewed packet and matching runner files. Prompts, answers or instructions and rubric are sensitive. Budget one judge request per sample plus one optional generation request. Set provider limits separately. Keep the same evaluation directory to avoid duplicate calls.

## 验收 / Acceptance

- GO 只在数据授权、预算、调试对照和停线均明确后执行。HOLD 时查看 gaps、job.log 和 .claim。重新执行相同命令会跳过已完成和已预留的工作。确认失败和在途成本后另建新版本。触及预算或协议失效时 STOP。
- COMPLETE indicates complete records. Check planned_jobs, completed_jobs, gaps, calls_returned and unknown_usage. A failed or reserved job blocks aggregation. Reuse an unchanged directory for unclaimed work only. Reconcile interrupted attempts before allocating a new run. A scheduler hard kill can prevent report creation. Run merge after interruption to inspect gaps.
- 每个种子相对 full 配对。正收益代表变体更优，样本标准差按种子计算。主指标与 judge_mean 分开报告。开发集最优结果需冻结后另用留出集复验。
- Positive paired_gain favors the variant for either metric direction. Sample SD uses seeds. Keep judge scores separate and verify development selections on untouched data.
