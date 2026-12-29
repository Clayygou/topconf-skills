"""Write a self-contained HTML development report without remote assets."""
from html import escape
import os
import tempfile


def chart(rows):
    if not rows:
        return ""
    lines = []
    for key, color in [("gpu", "#1461ad"), ("api", "#b44118"), ("best", "#167551")]:
        points = []
        best = 0
        for index, row in enumerate(rows):
            best = max(best, (row["gpu"] + row["api"]) / 2)
            value = best if key == "best" else row[key]
            x = 45 + index * 625 / max(1, len(rows) - 1)
            y = 175 - 150 * value
            points.append(f"{x},{y}")
            lines.append(f'<circle cx="{x}" cy="{y}" r="3" fill="{color}"/>')
        coords = " ".join(points)
        lines.append(f'<polyline points="{coords}" stroke="{color}" fill="none" stroke-width="2"/>')
    return ('<svg viewBox="0 0 720 200" role="img" aria-label="Development accuracy">'
            '<text x="0" y="30">1.0</text><text x="0" y="178">0.0</text>'
            '<path d="M35 25V175H680" stroke="gray" fill="none"/>' + "".join(lines) + "</svg>")


def render(root, report):
    history = report["history"]
    valid = [r for r in history if r["gpu"] is not None and r["api"] is not None]
    advice = {"GO": "Run the next frozen development round.",
              "HOLD": "Reconcile missing or failed records before selection.",
              "STOP": "Search complete. Freeze the candidate before independent confirmation."}
    mode = "LIVE" if report["live"] else "SYNTHETIC"
    status = report["status"]
    parts = ['<!doctype html><meta charset="utf-8"><title>Experiment report</title>',
             '<style>body{font:16px system-ui;max-width:1060px;margin:3em auto;padding:1em}'
             'td,th{padding:.5em;border-bottom:1px solid #ccc;text-align:left}svg{max-width:720px}'
             'td{overflow-wrap:anywhere}</style>',
             f"<h1>{mode} · {status}</h1><p>{advice[status]}</p>",
             f"<p>Completed {report['completed']} / {report['planned']} planned calls · "
             f"cap {report['cap']} · missing {len(report['missing'])} · failed {len(report['failures'])}</p>",
             "<h2>Accuracy by complete candidate</h2><p>Blue GPU · Orange API · "
             "Green running best mean (including unselected trials). Order follows the table.</p>",
             chart(valid), "<h2>Trial history</h2><table><tr>"]
    columns = ["round", "candidate", "strategy", "hypothesis", "parent", "gpu", "api",
               "calls", "seconds", "tokens", "unknown_usage", "decision"]
    parts.extend(f"<th>{key}</th>" for key in columns)
    parts.append("</tr>")
    for row in history:
        parts.append("<tr>")
        for key in columns:
            value = row[key]
            if key == "parent":
                value = value[:10]
            if isinstance(value, float):
                value = round(value, 4)
            parts.append(f"<td>{escape(str(value))}</td>")
        parts.append("</tr>")
    parts.append("</table><p>Seconds sum request durations. Tokens exclude unknown usage.</p>")
    for key in ("missing", "failures"):
        if report[key]:
            parts.append(f"<h2>{key}</h2><pre>{escape(str(report[key]))}</pre>")
    with tempfile.NamedTemporaryFile(dir=root, mode="w", encoding="utf-8", delete=False) as out:
        out.write("\n".join(parts))
    os.replace(out.name, root / "report.html")
