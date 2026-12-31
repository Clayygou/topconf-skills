"""Compile manuscript claims to study jobs, then rebuild the outline from raw results."""
import argparse
import re
import subprocess
import sys
from pathlib import Path

import study
from experiment import digest, read, require, write

ROLES = ("main", "mechanism", "control", "boundary", "cost")


def check_text(obj, fields):
    for key in fields.split():
        require(isinstance(obj.get(key), str) and obj[key].strip(), f"Missing {key}")


def build(root, base, spec):
    cfg, paper = read(base), read(spec)
    require(cfg["variants"] == [], "Start with an empty variants list")
    check_text(paper, "question gap scope")
    require(paper["claims"], "No claims")
    names = set()
    for claim in paper["claims"]:
        check_text(claim, "id hypothesis design alternative")
        name = claim["id"]
        require(re.fullmatch(r"C[1-9][0-9]*", name) and name not in names, "Claim ID")
        names.add(name)
        require(claim["tests"] and any(t["role"] == "main" for t in claim["tests"]), "Need main test")
        for i, t in enumerate(claim["tests"], 1):
            check_text(t, "question")
            require(t["role"] in ROLES and t["expect"] in ("full", "variant")
                    and study.number(t["minimum"]) and t["minimum"] > 0, "Test rule")
            require(("params" in t) != ("edits" in t) and (t.get("params") or t.get("edits")),
                    "Provide params or edits")
            params = t.get("params", {})
            require(params.keys() <= cfg["params"].keys(), "Unknown parameter")
            cfg["variants"].append({"name": f"{name}_T{i}", "params": params, "edits": t.get("edits", [])})
    src = base.resolve().parent
    files = {}
    for f in cfg["files"]:
        path = (src / f).resolve()
        require(re.fullmatch(r"(?:[\w-]+/)*[\w-]+\.py", f) and path.is_relative_to(src), "Unsafe path")
        files[f] = path.read_bytes()
    root.mkdir(parents=True, exist_ok=False)
    for f, data in files.items():
        path = root / "input" / f
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    config = root / "input/study.json"
    write(config, cfg)
    study.init(root / "run", config)
    link = {"study": digest(study.load(root / "run")), "paper": paper,
            "writer": digest(Path(__file__).read_text(encoding="utf-8"))}
    write(root / "claims.json", {"link": link, "id": digest(link)})


def classify(test, row):
    sign = 1 if test["expect"] == "variant" else -1
    gains = [sign * x for x in row["by_seed"]]
    mean = sign * row["paired_gain"]
    if min(gains) < 0 < max(gains):
        state = "MIXED"
    elif mean < 0:
        state = "OPPOSITE"
    elif mean < test["minimum"]:
        state = "BELOW"
    else:
        state = "MET"
    return {"state": state, "gain": mean, "by_seed": gains}


def render(root, link, report):
    paper = link["paper"]
    ready = report is not None and report["status"] == "COMPLETE"
    rows = {r["name"]: r for r in report["summary"]} if ready else {}
    status = "COMPLETE" if ready else "HOLD" if report else "PLANNED"
    lines = [f"# {status} · 开发集写作提纲", "", paper["question"], paper["scope"],
             "主张均为待检验假设。以下阈值只用于描述开发结果，不能证明因果或统计显著性。"]
    if report:
        lines.append(f'{report["metric"]} ({report["direction"]}), '
                     f'{report["completed_jobs"]}/{report["planned_jobs"]} jobs')
        if not ready:
            lines.append(f'缺件或失败 {report["gaps"]}。先核对 run/jobs 和评审包，暂停结论。')
    lines += ["## 摘要与引言", "1. 问题 " + paper["question"], "2. 缺口 " + paper["gap"],
              "3. 方法 说明决定性比较及其动机。", "4. 结果 只引用下方已经回传的主比较，保留反例。",
              "5. 含义 写明适用范围及仍需复验的决策。", "引言从具体偏差进入，核实最近邻、证据缺口与本文切入点。"]
    evidence = []
    for c in paper["claims"]:
        name = c["id"]
        lines += [f'## {name} · 假设 {c["hypothesis"]}', "设计依据 " + c["design"],
                  "竞争解释 " + c["alternative"]]
        tests = []
        for i, t in sorted(enumerate(c["tests"], 1), key=lambda x: ROLES.index(x[1]["role"])):
            key = f"{name}_T{i}"
            item = {"test": key, "role": t["role"], "state": status, "expect": t["expect"],
                    "minimum": t["minimum"]}
            lines += [f'### {key} · {t["role"]} · {t["question"]}',
                      f'预期 {t["expect"]} 优于另一方至少 {t["minimum"]}。']
            if ready:
                row = rows[key]
                item.update(classify(t, row))
                item.update(full=rows["full"]["mean"], variant=row["mean"], n=row["n"])
                lines.append(f'{item["state"]} · full {item["full"]:.6g} · {key} {item["variant"]:.6g} · '
                             f'预期方向差 {item["gain"]:.6g} · {item["n"]} 个种子。')
                lines.append("逐种子差 " + ", ".join(f"{g:.6g}" for g in item["by_seed"]))
            tests.append(item)
        unresolved = [x["test"] for x in tests if x["state"] != "MET"]
        evidence.append({"id": name, "tests": tests, "unresolved": unresolved})
        lines.append("收窄或暂缓该主张，检查 " + ", ".join(unresolved) if unresolved
                     else "各项开发判据满足。冻结方案后用独立留出集复验。")
        if not any(t["role"] == "control" for t in tests):
            lines.append("尚无独立控制实验，竞争解释仍待检验。")
        lines += ["讨论时对照原文，记录与已有结果的关系和仍需验证的解释。",
                  "| 比较 | 文献和页码 | 一致或冲突 | 替代解释及区分实验 | 适用边界 |\n"
                  "|---|---|---|---|---|\n" +
                  "\n".join(f'| {t["test"]} | 待核 | 待核 | 待核 | 待核 |' for t in tests)]
    lines += ["## 结论", "在上述条件下，读者的哪项决策会改变？列出仍缺的确认性证据。",
              "回查摘要、Figure 1、主表和结论的对象、方向、单位与分母。"]
    write(root / "evidence.json", {"status": status, "study": link["study"], "protocol": digest(link),
                                   "claims": evidence})
    (root / "outline.md").write_text("\n\n".join(lines) + "\n", encoding="utf-8")


def refresh(root, args):
    batch = root / "run"
    record = read(root / "claims.json")
    link = record["link"]
    plan = study.load(batch)
    require(digest(link) == record["id"] and link["study"] == digest(plan)
            and link["writer"] == digest(Path(__file__).read_text(encoding="utf-8")), "Protocol drift")
    if args.action == "plan":
        render(root, link, None)
        return
    render(root, link, {"status": "HOLD", "metric": plan["config"]["metric"],
                        "direction": plan["config"]["direction"], "planned_jobs": len(plan["jobs"]),
                        "completed_jobs": "?", "gaps": ["pending verification"]})
    folder = args.packet or batch / "evaluation"
    if args.action == "run":
        proc = subprocess.run([sys.executable, str(Path(__file__).with_name("autopilot.py")),
                               str(batch), str(root / "input/study.json"), "--execute", "--device", args.device])
        if proc.returncode not in (0, 2):
            raise SystemExit(proc.returncode)
    rows, gaps = study.results(batch, plan)
    try:
        study.report(batch, plan, rows, gaps, folder)
    except SystemExit as exc:
        if exc.code != 2:
            raise
    result = read(batch / "report.json")
    render(root, link, result)
    if result["status"] != "COMPLETE":
        raise SystemExit(2)


def audit(root, draft):
    evidence = read(root / "evidence.json")
    record = read(root / "claims.json")
    require(evidence["protocol"] == digest(record["link"]) == record["id"]
            and evidence["study"] == digest(study.load(root / "run")), "Stale outline")
    tests = {t["test"]: t["state"] for c in evidence["claims"] for t in c["tests"]}
    seen, uses, lines = set(), set(), ["# 反向大纲与引用检查"]
    lines.append(f'{evidence["status"]} · {digest(evidence)}')
    section, paragraphs = "", 0
    for block in re.split(r"\n\s*\n", draft.read_text(encoding="utf-8-sig").strip()):
        body = []
        for line in block.splitlines():
            if line.startswith("#"):
                section = line.lstrip("# ").strip()
            else:
                body.append(line)
        if not body:
            continue
        paragraphs += 1
        text = " ".join(body)
        first = re.split(r"(?<=[。！？])|(?<=[.!?])\s+", text)[0]
        lines.append(f"## P{paragraphs} · {section}\n\n{first}")
        if first in seen:
            lines.append("首句重复，检查段落分工。")
        seen.add(first)
        ids = re.findall(r"\[(C\d+_T\d+)\]", text)
        for key in ids:
            uses.add(key)
            lines.append(f"{key} · {tests.get(key, 'UNKNOWN')}")
        if not ids and re.search(r"\d", text):
            lines.append("有数字无实验标记，核对出处。")
        for key in re.findall(r"\[@([^\]]+)\]", text):
            lines.append(f"引用 {key} · 待核原文位置、支撑句与功能（背景、前提、近邻、边界或反证）。")
        lines.append("删去本段会丢失什么？")
    lines.append("未关联的计划比较 " + ", ".join(sorted(set(tests) - uses)))
    (root / "reverse.md").write_text("\n\n".join(lines) + "\n", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    for name in ("plan", "run", "finish", "audit"):
        p = sub.add_parser(name)
        p.add_argument("root", type=Path)
        if name == "plan":
            p.add_argument("base", type=Path)
            p.add_argument("claims", type=Path)
        if name == "run":
            p.add_argument("--execute", action="store_true", required=True)
            p.add_argument("--device", choices=["cpu", "cuda"], default="cpu")
        if name == "finish":
            p.add_argument("--packet", type=Path)
        if name == "audit":
            p.add_argument("draft", type=Path)
            p.add_argument("--packet", type=Path)
    args = parser.parse_args()
    root = args.root.resolve()
    if args.action == "audit":
        args.packet = args.packet or root / "run/evaluation"
        try:
            refresh(root, args)
        except SystemExit as exc:
            if exc.code != 2:
                raise
            audit(root, args.draft)
            raise
        audit(root, args.draft)
        return
    if args.action == "plan":
        build(root, args.base, args.claims)
    if args.action == "run":
        args.packet = None
    refresh(root, args)


if __name__ == "__main__":
    main()
