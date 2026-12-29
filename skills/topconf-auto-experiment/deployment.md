# GPU 集群与 API 分端执行 / Split deployment

从仓库根目录运行，Python 3.10+。以下命令使用 Bash。真实请求可能计费。只使用获准向两端发送的开发集。复制 [demo.json](examples/demo.json) 为 private/live.json，替换模型、任务、标签、提示和轮次。每次 init 用新目录。

Run from the repository root with Python 3.10+ and Bash. Live requests may incur charges. Copy the demo to private/live.json and replace both model names, approved development tasks, labels, baseline and rounds. Use a fresh directory per study.

- `max_calls` ≥ 2 × tasks × Σ(1 + variants per round). Includes the parent each round. This bounds planned calls within one study using one workspace per side. Enforce currency, GPU time and provider quotas separately. No automatic retries.
- `min_gain` is an absolute accuracy difference. 0.05 means five percentage points. Output must match one label after trimming. Both models must support system messages, temperature 0 and max_tokens.
- 请求上限只约束同一研究、每端唯一工作区内的计划调用。另设金额、机时和速率上限。模型须支持系统消息、温度 0 和 max_tokens。去首尾空白后精确匹配标签。min_gain 为准确率绝对差。
- Supply full HTTPS chat completion URLs ending in `/v1/chat/completions` via TOPCONF_API_URL and TOPCONF_GPU_URL. HTTP only on loopback. Inject optional bearer keys via TOPCONF_API_KEY and TOPCONF_GPU_KEY on the respective workers. Never put secrets in configs, commands or logs. Prompts and inputs leave the machine in live mode.
- 地址填完整接口路径，密钥仅由对应机器的环境注入。真实模式发送提示和输入。日志、状态、分片和报告都按私有数据保管。

## 同机可访问两端 / Both endpoints reachable

```bash
runner=skills/topconf-auto-experiment/scripts/experiment.py
python "$runner" init private/live private/live.json --live
python "$runner" loop private/live --live
```

## 两端隔离 / Separate workers

1. 协调端只执行 init。仅分发当前 plan.json 和同版本执行代码。计划含输入和提示，无 gold 字段。保留 state.json 在协调端。以下复制命令演示目录布局，跨机器用获准的传输渠道。

   Run init only on the coordinator. Distribute the same runner code and current plan.json only. The plan contains inputs and prompts. Keep state.json and gold labels on the coordinator. The copy commands illustrate the layout. Use approved transport across hosts.

```bash
runner=skills/topconf-auto-experiment/scripts/experiment.py
python "$runner" init private/run private/live.json --live
mkdir -p private/gpu-worker private/api-worker
cp private/run/plan.json private/gpu-worker/
cp private/run/plan.json private/api-worker/
```

2. GPU 节点需有支持对话模板的本地权重、vLLM、curl、Python 和共享工作目录。将 TOPCONF_MODEL_PATH 设为真实权重目录。按站点补充分区、账户、内存和时限。使用干净提交环境，避免 Slurm 继承 API 密钥。数组从零连续编号，端口为 TOPCONF_PORT（默认 8000）加分片号。

   On Slurm, set TOPCONF_MODEL_PATH to cached weights with a chat template. Install vLLM, curl and Python on the compute nodes. Use a clean submission environment without API credentials. Adjust site resources. Use contiguous zero-based indices and a shared directory supporting exclusive file creation. Each task launches one server on loopback at base port 8000 plus the array index. Change TOPCONF_PORT for concurrent studies.

```bash
sbatch --array=0-1%2 skills/topconf-auto-experiment/scripts/gpu_job.sh private/gpu-worker
```

3. API 端单独执行。已有 GPU 服务时可用第二条命令替代 sbatch，不能重复提交。

   Run the first command on the API worker. Use the second only for an existing GPU endpoint in place of sbatch.

```bash
python skills/topconf-auto-experiment/scripts/experiment.py work private/api-worker api --live
# Existing GPU service only
python skills/topconf-auto-experiment/scripts/experiment.py work private/gpu-worker gpu --live
```

4. 等两端结束，回传各自工作目录中的本轮指纹目录（含 .claim 文件）。在协调端保持下列目录布局，单进程顺序导入。

   After workers finish, transfer each fingerprint directory including claim files back under the corresponding worker directory shown below. Use a single coordinator. Identical returns are safe to import again. Conflicts stop import.

```bash
python "$runner" collect private/run private/gpu-worker gpu
python "$runner" collect private/run private/api-worker api
python "$runner" merge private/run
```

- **GO** 分发新 plan.json，重复执行与回传，勿重新 init。Distribute the updated plan and repeat work, collect and merge without reinitializing.
- **HOLD** 退出码 2。missing 可在原目录补跑。reserved 先核实在途任务与账单。失败或不明请求不会自动重发，核清后另立预算和版本。Exit 2. Resume unclaimed missing jobs on the original worker. Reconcile reserved requests and failures against logs and billing before starting a separately budgeted study. Preserve old records.
- **STOP** 开发轮次结束。冻结候选后在未使用样本上独立复验。Development rounds exhausted. Freeze the candidate and verify separately on untouched data.
