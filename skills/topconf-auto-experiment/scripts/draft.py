"""Local manuscript intake, study preparation and traceable LaTeX output."""
import argparse
import tempfile
import hashlib
import os
import re
import subprocess
import sys
from pathlib import Path
from html import escape

import study
from experiment import digest, read, require, write

HERE = Path(__file__).resolve().parent
SIGNAL = re.compile(r"\b(?:we|our|improv\w*|outperform\w*|reduce\w*|increase\w*|better|propose\w*|hypothesize\w*|achieve\w*)\b|提出|本文|我们|提升|提高|优于|降低|改善|验证", re.I)
CHECKS = {
    "main": r"baseline|compared (?:to|with)|基线|对比实验",
    "ablation": r"ablat|without|消融|移除",
    "control": r"negative control|matched (?:budget|capacity)|负对照|等预算|等容量",
    "boundary": r"robust|out.of.domain|failure case|鲁棒|跨域|失效",
    "cost": r"latency|FLOPs|throughput|延迟|吞吐|开销",
    "uncertainty": r"confidence interval|standard deviation|置信区间|标准差",
}


def expand(path, base, visited):
    path = path.resolve()
    require(path.is_relative_to(base) and path.suffix.lower() == ".tex", "Unsafe include")
    if path in visited:
        return ""
    require(len(visited) < 100, "Too many includes")
    visited.add(path)
    text = re.sub(r"(?m)(?<!\\)%.*", "", path.read_text(encoding="utf-8-sig"))

    def include(match):
        name = match[1]
        child = base / (name if name.endswith(".tex") else name + ".tex")
        return expand(child, base, visited)
    return re.sub(r"\\(?:input|include)\{([\w./ -]+)\}", include, text)


def inspect(source, tex):
    text = re.sub(r"(?m)(?<!\\)%.*", "", source) if tex else source
    if tex:
        text = text.split(r"\begin{document}")[-1].split(r"\end{document}")[0]
    sections = re.split(r"\\(?:sub)*section\*?\{([^{}]+)\}", text)
    claims, observed = [], []
    for i in range(0, len(sections), 2):
        section = sections[i-1] if i else "Opening"
        if re.search(r"related work|references|bibliography|相关工作|参考文献", section, re.I):
            continue
        chunk = sections[i]
        if re.search(r"experiment|result|evaluation|analysis|实验|结果|分析", section, re.I):
            observed.append(chunk)
        plain = re.sub(r"\\(?:cite\w*|label|ref|begin|end)\{[^{}]*\}|\\[a-zA-Z]+|[{}]", "", chunk)
        for sentence in re.split(r"(?<=[.!?])\s+|(?<=[。！？])|\n\s*\n", plain):
            sentence = " ".join(sentence.split())
            if sentence and (SIGNAL.search(sentence) or not tex):
                claims.append((section, sentence))
    if not claims:
        claims = [("Review manually", " ".join(sections[0].split())[:400] or "No claim detected")]
    context = "\n".join(observed)
    candidates = []
    for section, claim in list(dict.fromkeys(claims))[:12]:
        needed = ["main", "uncertainty"]
        if re.search(r"component|module|feature|loss|attention|机制|模块|特征|消融|bigram|二元|normalization|归一化", claim, re.I):
            needed += ["ablation", "control"]
        if re.search(r"general|robust|transfer|泛化|迁移|鲁棒", claim, re.I):
            needed.append("boundary")
        if re.search(r"efficien|faster|speed|cost|效率|加速|成本", claim, re.I):
            needed.append("cost")
        hits = [k for k in needed if re.search(CHECKS[k], context, re.I)]
        candidates.append({"id": f"C{len(candidates)+1}", "section": section, "claim": claim,
                           "not_found": [k for k in needed if k not in hits], "mentions_only": hits})
    return candidates


def adapter(claim):
    if re.search(r"bigram|2-gram|二元词|二元组|双词", claim, re.I) and re.search(
            r"classif|sentiment|分类|情感", claim, re.I):
        return "classification"
    if re.search(r"bm25", claim, re.I) and re.search(
            r"normalization|normalisation|length|归一化|长度", claim, re.I):
        return "retrieval"
    return None


def generate(folder, kind, data, direction):
    classification = kind == "classification"
    names = ["train.csv", "dev.csv"] if classification else ["retrieval.jsonl"]
    if kind == "paired":
        names = ["paired.csv"]
    missing = [n for n in names if not (data / n).is_file()]
    body = (HERE / "adapters.py").read_text(encoding="utf-8")
    a, b, p, c = [body.index("def " + f + "(") for f in ("classification", "retrieval", "paired", "run")]
    code = body[:a] + (body[a:b] if classification else (body[b:p] if kind == "retrieval" else body[p:c])) + body[c:]
    metric = "accuracy" if classification else "mrr"
    if kind == "paired":
        metric = "score"
    snapshot = {n: hashlib.sha256((data / n).read_bytes()).hexdigest() for n in names if n not in missing}
    code += f"\nSNAPSHOT = {snapshot!r}\nrun({kind}, {metric!r})\n"
    if missing:
        code = 'raise RuntimeError("Missing data. Re-plan after providing inputs.")\n' + code
    (folder / "generated.py").write_text(code, encoding="utf-8")
    if missing:
        return None, missing
    key, values = ("mode", ["both", "single", "pairs"]) if classification else ("b", [0.75, 0, 1])
    variants = ["unigram", "bigram"] if classification else ["no_norm", "max_norm"]
    if kind == "paired":
        key, values, variants = "column", ["proposed", "baseline"], ["baseline"]
    cfg = {"files": ["generated.py"], "entry": "generated.py", "params": {key: values[0]},
           "seeds": [0], "variants": [{"name": n, "params": {key: v}, "edits": []}
                                     for n, v in zip(variants, values[1:])],
           "metric": metric, "direction": direction if kind == "paired" else "max", "max_jobs": 3, "timeout": 600,
           "evaluation": None, "data_version": digest(snapshot)}
    path = folder / "generated.json"
    write(path, cfg)
    return path, []


def prepare(root, args):
    tex = args.idea is None and args.source.suffix.lower() == ".tex"
    source = args.idea if args.idea is not None else args.source.read_text(encoding="utf-8-sig")
    require(source.strip(), "Empty input")
    if tex:
        require(r"\end{document}" in source, "Use a complete main TeX file")
    claims = inspect(expand(args.source, args.source.resolve().parent, set()) if tex else source, tex)
    root.mkdir(parents=True, exist_ok=False)
    (root / "source.txt").write_text(source, encoding="utf-8")
    check = ["# Candidate claims · manual verification required"]
    for entry in claims:
        check += [f'## {entry["id"]} · {entry["section"]}', entry["claim"],
                  "No matching result cue: " + ", ".join(entry["not_found"]),
                  "Mention only, inspect evidence: " + ", ".join(entry["mentions_only"])]
        prompts = {
            "main": "Compare against the closest competitive baseline on identical inputs.",
            "ablation": "Remove one component while keeping the training schedule fixed.",
            "control": "Replace the component with a matched-capacity alternative.",
            "uncertainty": "Collect paired outputs and identify independent sampling units.",
            "boundary": "Test a held-out domain and record failure cases.",
            "cost": "Measure latency, memory and quality on matched hardware.",
        }
        check.extend("- " + prompts[k] for k in entry["not_found"])
    config = args.project
    missing, linked = [], []
    kind = "project"
    if config is None:
        kinds = [adapter(x["claim"]) for x in claims]
        kind = next((k for k in kinds if k), None)
        if not kind and (args.data / "paired.csv").is_file():
            kind = "paired"
        if kind:
            linked = [x["id"] for x, k in zip(claims, kinds) if k == kind]
            config, missing = generate(root, kind, args.data, args.direction)
        else:
            kind = "paired"
            config, missing = generate(root, kind, args.data, args.direction)
            missing += ["Or supply a trusted --project study.json."]
    if config:
        cfg = read(config)
        if kind == "project" and not cfg["variants"]:
            flags = [k for k, v in cfg["params"].items() if v is True and k.startswith("use_")]
            require(flags, "Provide variants or enabled use_ flags")
            cfg["variants"] = [{"name": "without_" + k, "params": {k: False}, "edits": []}
                               for k in flags]
        folder = root / "input"
        folder.mkdir()
        for name in cfg["files"]:
            src = (config.parent / name).resolve()
            require(re.fullmatch(r"(?:[\w-]+/)*[\w-]+\.py", name)
                    and src.is_relative_to(config.parent.resolve()), "Invalid project source")
            dst = folder / name
            dst.parent.mkdir(parents=True, exist_ok=True)
            dst.write_bytes(src.read_bytes())
        write(folder / "study.json", cfg)
        study.init(root / "run", folder / "study.json")
        check += ["## Planned contrasts against full", *[v["name"] for v in cfg["variants"]]]
    check += ["## Review", "Candidate links only: " + ", ".join(linked),
              "Verify the task, baseline, metric, paired units and scope before making a claim.",
              *missing]
    (root / "gaps.md").write_text("\n\n".join(check), encoding="utf-8")
    plan = {"claims": claims, "linked": linked, "kind": kind, "tex": tex, "source": digest(source),
            "study": digest(study.load(root / "run")) if config else None, "missing": missing}
    write(root / "intake.json", {"plan": plan, "id": digest(plan)})
    if missing:
        print("HOLD", *missing)
        raise SystemExit(2)


def tex_escape(value):
    specials = {"\\": r"\textbackslash{}", "^": r"\textasciicircum{}", "~": r"\textasciitilde{}"}
    return "".join(specials.get(ch, "\\" + ch if ch in "&%$#_{}" else ch) for ch in str(value))


def interval(values):
    import random
    rng = random.Random(42)
    n = len(values)
    if n < 2:
        return None
    samples = sorted(sum(rng.choices(values, k=n))/n for _ in range(1000))
    return [samples[24], samples[974]]


def publish(root, intake, report, rows):
    data = report["summary"]
    require(len(data) > 1, "No contrasts")
    metric = tex_escape(report["metric"])
    direction = report["direction"]
    sign = 1 if direction == "max" else -1
    kind = intake["kind"]
    details = {"classification": "Multinomial naive Bayes with unigram and bigram features.",
               "retrieval": "BM25 over supplied candidate lists with expected reciprocal rank under random tie breaking. Full uses $b=0.75$, no norm uses zero and max norm uses one.",
               "paired": "Full denotes the supplied proposed scores paired by input row.",
               "project": "Full denotes the configured reference implementation."}
    label = report["study"][:10]
    traces = []
    analysis = [details[kind], f"The primary metric is {metric} ({'higher' if sign == 1 else 'lower'} is better)."]
    table = [r"\begin{table}[htbp]\centering\small", r"\begin{tabular}{lrrr}\hline",
             r"Setting & Mean & Seed SD & Full gain \\\hline"]
    chart = [r"\begin{figure}[htbp]\centering\small", r"\begin{tabular}{rcl}"]
    vmax = max(abs(x["paired_gain"]) for x in data) or 1
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="800" height="{80+44*len(data)}">',
           '<rect width="100%" height="100%" fill="white"/>',
           f'<text x="20" y="24" font-family="sans-serif">Full gain · {escape(report["metric"])} · positive favors full</text>',
           f'<path d="M470 40 V{50+44*len(data)}" stroke="#718096"/>']
    for i, item in enumerate(data):
        name = tex_escape(item["name"])
        sd = "--" if item["sd"] is None else f'{item["sd"]:.4g}'
        gain = -item["paired_gain"] if item["paired_gain"] else 0
        table.append(f'{name} & {item["mean"]:.5g} & {sd} & {gain:.5g}' + r" \\")
        if not i:
            continue
        indices = [r["index"] for r in rows if r["index"] // data[0]["n"] == i]
        record = {"variant": item["name"], "full_gain": gain, "jobs": indices,
                  "full_jobs": list(range(data[0]["n"]))}
        text = f"Against {name}, the direction-adjusted gain of full was {gain:.5g}."
        if kind != "project":
            a, b = [rows[j]["output"]["scores"] for j in (0, i)]
            require(len(a) == len(b) > 0 and all(study.number(x) for x in a+b), "Unpaired output")
            for j, values in ((0, a), (i, b)):
                require(sum(values)/len(values) == data[j]["mean"], "Score mismatch")
            diff = [sign*(x-y) for x, y in zip(a, b)]
            ci = interval(diff)
            record.update(n=len(diff), interval=ci)
            text += f" Full won on {sum(x>0 for x in diff)} of {len(diff)} paired items."
            if ci:
                text += f" The paired 95\\% bootstrap interval was [{ci[0]:.5g}, {ci[1]:.5g}]."
                if ci[0] <= 0 <= ci[1]:
                    text += " The interval includes zero."
        else:
            text += f' Full won on {sum(x<0 for x in item["by_seed"])} of {item["n"]} paired seeds.'
        traces.append(record)
        analysis.append(text)
        w = abs(gain)/vmax
        bar = r"\rule{" + f"{w*0.15:.5f}" + r"\linewidth}{1.2ex}"
        chart.append(r"\makebox[.16\linewidth][r]{" + (bar if gain < 0 else "") +
                     r"} & $|$ & \makebox[.16\linewidth][l]{" + (bar if gain > 0 else "") + r"} \\")
        chart.append(r"\multicolumn{3}{c}{" + name + f" ({gain:.4g})" + r"} \\")
        y = 55 + 44*i
        color = "#117864" if gain >= 0 else "#b74b25"
        svg.extend([f'<rect x="{470-max(0,-gain)/vmax*210}" y="{y-16}" width="{w*210}" height="19" fill="{color}"/>',
                    f'<text x="20" y="{y}" font-family="sans-serif">{escape(item["name"])}</text>',
                    f'<text x="696" y="{y}" font-family="monospace">{gain:.5g}</text>'])
    table += [r"\hline\end{tabular}", r"\caption{Development results for " + metric +
              f' over {data[0]["n"]} seed setting(s). Positive gain favors full.' +
              r"}\label{tab:tc" + label + "}", r"\end{table}"]
    chart += [r"\end{tabular}", r"\caption{Paired differences in " + metric +
              r". Bars share a zero origin. Right favors full.}\label{fig:tc" + label + "}", r"\end{figure}"]
    if kind != "project":
        analysis.append("Intervals, when shown, use 1,000 resamples assuming independent items.")
    analysis.append("These development comparisons require independent confirmation.")
    block = "\n".join([r"\subsection*{Development comparisons}", *table, *chart, *analysis])
    source = (root / "source.txt").read_text(encoding="utf-8")
    if not intake["tex"]:
        source = (r"\documentclass{article}" + "\n" + r"\begin{document}" + "\n"
                  + r"\section*{Research idea}" + "\n" + tex_escape(source) + "\n" + r"\end{document}")
        if re.search(r"[\u3400-\u9fff]", source):
            source = source.replace("{article}", "{ctexart}", 1)
    markers = dict(TABLE=table, FIGURE=chart, ANALYSIS=analysis)
    pattern = r"(?m)^[ \t]*%[ \t]*TOPCONF_(TABLE|FIGURE|ANALYSIS|RESULTS)[ \t]*$"
    tags = re.findall(pattern, source)
    marker = re.search(pattern, source)
    insert = re.search(r"(?im)^[ \t]*\\(?:section\*?\{(?:discussion|conclusions?|limitations|讨论|结论)\}|bibliography\{|printbibliography|appendix\b)", source)
    pos = (marker or insert).start() if marker or insert else source.rfind(r"\end{document}")
    if tags and tags != ["RESULTS"]:
        require(sorted(tags) == sorted(markers), "Use one RESULTS marker or all three component markers")
        merged = re.sub(pattern, lambda m: "\n".join(markers[m[1]]), source)
    else:
        merged = source[:pos] + "\n" + block + "\n" + source[marker.end() if marker else pos:]
    for key, part in markers.items():
        (root / (key.lower() + ".tex")).write_text("\n".join(part) + "\n", encoding="utf-8")
    (root / "results.tex").write_text(block, encoding="utf-8")
    (root / "gain.svg").write_text("\n".join(svg + ["</svg>"]), encoding="utf-8")
    (root / "filled.tex").write_text(merged, encoding="utf-8")
    write(root / "trace.json", {"study": report["study"], "report": digest(report),
                                "source": intake["source"], "comparisons": traces,
                                "candidate_links": intake["linked"], "status": "DEVELOPMENT"})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, nargs="?")
    parser.add_argument("--idea")
    parser.add_argument("--out", type=Path, default=Path("private/manuscript"))
    parser.add_argument("--data", type=Path)
    parser.add_argument("--project", type=Path)
    parser.add_argument("--device", choices=["cpu", "cuda"], default="cpu")
    parser.add_argument("--direction", choices=["min", "max"], default="max")
    parser.add_argument("--packet", type=Path)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--execute", action="store_true")
    mode.add_argument("--fill", action="store_true")
    args = parser.parse_args()
    root = args.out.resolve()
    require(not (args.idea is not None and args.source), "Choose a draft or an idea")
    args.data = (args.data or (args.source.parent if args.source else Path.cwd())).resolve()
    if args.source or args.idea is not None:
        prepare(root, args)
    record = read(root / "intake.json")
    if args.execute or args.fill:
        write(root / "trace.json", {"status": "HOLD"})
        outputs = ("filled.tex", "results.tex", "gain.svg", "table.tex", "figure.tex", "analysis.tex")
        previous = [root / n for n in outputs if (root / n).exists()]
        if previous:
            archive = Path(tempfile.mkdtemp(dir=root, prefix="previous-"))
            for path in previous:
                path.rename(archive / path.name)
    intake = record["plan"]
    require(record["id"] == digest(intake) and digest((root / "source.txt").read_text(
        encoding="utf-8")) == intake["source"], "Source drift")
    require(intake["study"], "Missing inputs. Review gaps.md")
    run = root / "run"
    plan = study.load(run)
    require(digest(plan) == intake["study"], "Wrong study")
    if not (args.execute or args.fill):
        print("Review gaps.md and run/changes.diff before execution")
        return
    write(root / "trace.json", {"status": "HOLD", "study": intake["study"]})
    if args.execute:
        os.environ["TC_DATA_DIR"] = str(args.data)
        proc = subprocess.run([sys.executable, str(HERE / "autopilot.py"), str(run),
                        str(root / "input/study.json"), "--execute", "--device", args.device])
        if proc.returncode:
            raise SystemExit(proc.returncode)
    rows, gaps = study.results(run, plan)
    study.report(run, plan, rows, gaps, args.packet or run / "evaluation")
    publish(root, intake, read(run / "report.json"), rows)
    print("DEVELOPMENT · filled.tex · gain.svg · trace.json")


if __name__ == "__main__":
    main()
