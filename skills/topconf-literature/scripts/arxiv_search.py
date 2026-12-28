"""Search recent arXiv papers and locate evidence in their full text, appendices included.

Standard library only. Queries are sent to arXiv, so keep confidential details out of them.
"""
import argparse
import calendar
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import date, datetime, timezone
from html.parser import HTMLParser
from pathlib import Path

API = "https://export.arxiv.org/api/query"
HTML = "https://arxiv.org/html/"
AGENT = "topconf-skills-literature-search"
NS = {
    "a": "http://www.w3.org/2005/Atom",
    "o": "http://a9.com/-/spec/opensearch/1.1/",
    "x": "http://arxiv.org/schemas/atom",
}
PAUSE = 3  # arXiv asks API clients to wait three seconds between requests
RRF = 60
ARXIV_ID = re.compile(r"(?:\d{4}\.\d{4,5}|[a-z-]+(?:\.[A-Z]{2})?/\d{7})(?:v\d+)?")


class FetchError(Exception):
    """A request that failed after retries. Never treat this as zero results."""

    def __init__(self, message, code=None):
        super().__init__(message)
        self.code = code


def fetch(url, attempts=4, timeout=40):
    for attempt in range(attempts):
        wait = PAUSE * 2 ** (attempt + 1)
        try:
            request = urllib.request.Request(url, headers={"User-Agent": AGENT})
            with urllib.request.urlopen(request, timeout=timeout) as response:
                return response.read()
        except urllib.error.HTTPError as error:
            if error.code != 429 and error.code < 500:
                raise FetchError(f"HTTP {error.code} for {url}", error.code) from error
            retry_after = error.headers.get("Retry-After", "") if error.headers else ""
            if retry_after.isdigit():
                wait = min(int(retry_after), 60)
            problem = f"HTTP {error.code}"
        except (OSError, ValueError) as error:
            problem = str(error)
        if attempt + 1 < attempts:
            time.sleep(wait)
    raise FetchError(f"{problem} after {attempts} attempts for {url}")


def months_before(day, months):
    index = day.year * 12 + day.month - 1 - months
    year, month = divmod(index, 12)
    return date(year, month + 1, min(day.day, calendar.monthrange(year, month + 1)[1]))


def build_query(text, since, until, categories=()):
    """Require every word or quoted phrase. Text with field prefixes passes through."""
    if re.search(r"\b(?:ti|abs|all|au|cat|co|jr|rn|id):", text):
        query = f"({text})"
    else:
        terms = re.findall(r'"[^"]+"|[^\s"]+', text)
        if not terms:
            raise ValueError("Empty query")
        query = "(" + " AND ".join(f"all:{term}" for term in terms) + ")"
    if categories:
        query += " AND (" + " OR ".join(f"cat:{name}" for name in categories) + ")"
    return f"{query} AND submittedDate:[{since:%Y%m%d}0000 TO {until:%Y%m%d}2359]"


def parse_feed(data):
    root = ET.fromstring(data)
    papers = []
    for entry in root.findall("a:entry", NS):
        def text(tag):
            return " ".join(entry.findtext(tag, "", NS).split())
        identifier = text("a:id")
        if "/abs/" not in identifier:
            raise FetchError(f"arXiv rejected the query: {text('a:summary') or identifier}")
        full_id = identifier.split("/abs/")[1]
        base, version = re.fullmatch(r"(.+?)(v\d+)?", full_id).groups()
        papers.append({
            "id": base,
            "version": version or "",
            "title": text("a:title"),
            "published": text("a:published")[:10],
            "updated": text("a:updated")[:10],
            "category": next((node.get("term", "") for node in
                              entry.findall("x:primary_category", NS)), ""),
            "comment": text("x:comment"),
            "abstract": text("a:summary"),
        })
    return int(root.findtext("o:totalResults", "0", NS)), papers


def run_query(query, limit):
    parameters = {"search_query": query, "start": 0, "max_results": limit, "sortBy": "relevance"}
    url = f"{API}?{urllib.parse.urlencode(parameters)}"
    for attempt in range(3):
        try:
            total, papers = parse_feed(fetch(url))
        except ET.ParseError as error:
            raise FetchError(f"Unreadable response from arXiv: {error}") from error
        if papers or not total:
            return total, papers
        time.sleep(PAUSE * (attempt + 1))  # arXiv sometimes serves an empty page with a nonzero total
    raise FetchError(f"arXiv reported {total} results but returned none")


def merge(results):
    """Fuse per-query relevance ranks so papers found by several queries rise."""
    merged = {}
    for number, papers in results:
        for rank, paper in enumerate(papers, 1):
            item = merged.setdefault(paper["id"], {**paper, "queries": [], "score": 0.0})
            item["queries"].append(number)
            item["score"] += 1 / (RRF + rank)
    return sorted(merged.values(), key=lambda item: (-item["score"], item["id"]))


def render(report, top):
    lines = ["# Recent arXiv search", "",
             f"Window: {report['since']} to {report['until']} (first submission). "
             f"Run: {report['run_at']}.", "",
             "| # | Query | Matches | Retrieved | Status |", "|---|---|---|---|---|"]
    for item in report["queries"]:
        cells = [item["number"], item["text"], item["total"], item["retrieved"], item["status"]]
        lines.append("| " + " | ".join(str("" if c is None else c).replace("|", "\\|")
                                       for c in cells) + " |")
    papers = report["papers"]
    lines += ["", f"{len(papers)} distinct papers. Showing {min(top, len(papers))}. "
              "Order reflects query overlap and arXiv relevance, not closeness to your claim.", ""]
    for index, paper in enumerate(papers[:top], 1):
        lines += [f"## {index}. {paper['title']}", "",
                  f"[{paper['id']}{paper['version']}](https://arxiv.org/abs/{paper['id']}) · "
                  f"{paper['published']} · {paper['category']} · "
                  f"queries {', '.join(map(str, paper['queries']))}"
                  + (f" · {paper['comment']}" if paper["comment"] else ""), "",
                  paper["abstract"], "", "Status: abstract only", ""]
    lines += ["Limits: arXiv metadata only. Venue-only papers, OpenReview submissions and other "
              "vocabulary are not covered. No match means no match for these queries.", ""]
    return "\n".join(lines)


def search(args):
    until = args.until or datetime.now(timezone.utc).date()
    since = args.since or months_before(until, args.months)
    if since > until:
        raise ValueError("The start date is after the end date")
    queries = [build_query(text, since, until, args.cat) for text in args.query]
    records, results = [], []
    for number, (text, query) in enumerate(zip(args.query, queries), 1):
        if number > 1:
            time.sleep(PAUSE)
        record = {"number": number, "text": text, "sent": query, "total": None, "retrieved": None}
        try:
            total, papers = run_query(query, args.limit)
        except FetchError as error:
            record["status"] = f"FAILED: {error}"
        else:
            record.update(total=total, retrieved=len(papers))
            record["status"] = ("no match, try fewer or other words" if not total else
                                "truncated" if total > len(papers) else "complete")
            results.append((number, papers))
        records.append(record)
    report = {"since": str(since), "until": str(until),
              "run_at": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
              "queries": records, "papers": merge(results)}
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(render(report, len(report["papers"])), encoding="utf-8")
        args.out.with_suffix(".json").write_text(
            json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
        for record in records:
            print(f"[{record['number']}] {record['text']}: {record['total']} matches, "
                  f"{record['retrieved']} retrieved, {record['status']}")
        for paper in report["papers"][:args.top]:
            print(f"{paper['id']}  {paper['published']}  {paper['title']}")
        print(f"{len(report['papers'])} papers saved to {args.out}")
    else:
        print(render(report, args.top))
    failed = sum(record["status"].startswith("FAILED") for record in records)
    if failed:
        print(f"{failed} of {len(records)} queries failed. Rerun them before drawing conclusions.",
              file=sys.stderr)
        return 1
    return 0


class PaperText(HTMLParser):
    """Collect text blocks from an arXiv HTML page under their section headings."""

    BLOCKS = {"p", "tr", "li", "figcaption", "div", "section", "blockquote", "dt", "dd", "table"}
    SKIP = {"script", "style", "nav", "button", "footer", "annotation", "annotation-xml"}

    def __init__(self):
        super().__init__()
        self.blocks = []  # (section, in_appendix, text)
        self.headings = []  # (level, in_appendix, title)
        self.section = "Front matter"
        self.appendix = False
        self.active = True
        self.buffer = []
        self.heading = None
        self.skip = []
        self.math = 0

    def flush(self):
        text = " ".join("".join(self.buffer).split()).strip("| ")
        self.buffer = []
        if text and self.active:
            self.blocks.append((self.section, self.appendix, text))

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        if tag == "math":
            if not self.math and not self.skip:
                self.buffer.append(f" {attributes.get('alttext') or ''} ")
            self.math += 1
        elif tag in self.SKIP:
            self.skip.append(tag)
        elif re.fullmatch(r"h[1-6]", tag):
            self.flush()
            self.heading = (int(tag[1]), attributes.get("class") or "")
        elif tag in self.BLOCKS:
            if self.heading is None:
                self.flush()
        elif tag in {"td", "th"}:
            self.buffer.append(" | ")
        elif tag == "br":
            self.buffer.append(" ")

    def handle_endtag(self, tag):
        if tag == "math":
            self.math = max(0, self.math - 1)
        elif self.skip and tag == self.skip[-1]:
            self.skip.pop()
        elif self.heading and tag == f"h{self.heading[0]}":
            level, classes = self.heading
            title = " ".join("".join(self.buffer).split())
            self.buffer, self.heading = [], None
            # Headings without a LaTeXML class belong to the arXiv page, not the paper.
            self.active = "ltx_title" in classes
            if not self.active or not title:
                return
            if "ltx_title_appendix" in classes:
                self.appendix = True
            elif "ltx_title_section" in classes or "ltx_title_bibliography" in classes:
                self.appendix = False
            self.section = title
            self.headings.append((level, self.appendix, title))
        elif tag in self.BLOCKS and self.heading is None:
            self.flush()

    def handle_data(self, data):
        if not self.math and not self.skip:
            self.buffer.append(data)

    def close(self):
        super().close()
        self.flush()


def parse_paper(html):
    parser = PaperText()
    parser.feed(html)
    parser.close()
    if not any(section != "Front matter" for section, _, _ in parser.blocks):
        raise FetchError("No readable sections in this page")
    return parser


def excerpt(text, match, width=220):
    start, end = max(0, match.start() - width), min(len(text), match.end() + width)
    return ("…" if start else "") + text[start:end] + ("…" if end < len(text) else "")


def normalize_id(value):
    value = re.sub(r"^https?://(?:www\.)?arxiv\.org/(?:abs|pdf|html)/", "", value.strip())
    value = re.sub(r"\.pdf$", "", value)
    if not ARXIV_ID.fullmatch(value):
        raise ValueError(f"Not an arXiv ID: {value}")
    return value


def term_pattern(term, regex=False):
    """Match whole words, so that "late" does not hit "template"."""
    if not term.strip():
        raise ValueError("Empty search term")
    body = term if regex else (r"(?<!\w)" + r"\s+".join(map(re.escape, term.split())) + r"(?!\w)")
    return re.compile(body, re.I)


def read(args):
    identifier = normalize_id(args.paper)
    patterns = [(term, term_pattern(term, args.regex)) for term in args.find]
    try:
        page = fetch(HTML + identifier).decode("utf-8", errors="replace")
    except FetchError as error:
        if error.code == 404:
            raise FetchError(f"No HTML version of {identifier}. Read https://arxiv.org/pdf/"
                             f"{identifier} by hand and keep the comparison open.", 404) from error
        raise
    paper = parse_paper(page)
    appendices = sum("ppendix" in title or flag for _, flag, title in paper.headings)
    print(f"{identifier}: {len(paper.headings)} headings, {appendices} in appendices")
    if not patterns:
        for level, flag, title in paper.headings:
            print("  " * max(0, level - 1) + title + (" [appendix]" if flag else ""))
        return 0
    for term, pattern in patterns:
        hits = [(section, flag, text, match) for section, flag, text in paper.blocks
                if (match := pattern.search(text))]
        print(f"\n== {term}: {len(hits)} passages, {sum(hit[1] for hit in hits)} in appendices")
        # Show appendix passages first: abstracts and introductions rarely mention them.
        ordered = sorted(hits, key=lambda hit: not hit[1])
        for section, flag, text, match in ordered[:args.show]:
            print(f"- [{'appendix' if flag else 'main'}] {section}\n  {excerpt(text, match)}")
        if len(hits) > args.show:
            print(f"  {len(hits) - args.show} more. Raise --show to list them.")
    print("\nKeyword hits locate passages. Read the surrounding text before judging coverage.")
    return 0


def positive(value):
    number = int(value)
    if number < 1:
        raise argparse.ArgumentTypeError("must be at least 1")
    return number


def page_size(value):
    number = positive(value)
    if number > 200:
        raise argparse.ArgumentTypeError("must be at most 200, narrow the query instead")
    return number


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    find = commands.add_parser("search", help="Run several queries over a recent window")
    find.add_argument("query", nargs="+", help='Words are ANDed. Quote phrases: \'"tool use" retry\'')
    find.add_argument("--months", type=positive, default=6)
    find.add_argument("--since", type=date.fromisoformat, help="YYYY-MM-DD, overrides --months")
    find.add_argument("--until", type=date.fromisoformat, help="YYYY-MM-DD, default today (UTC)")
    find.add_argument("--cat", nargs="+", default=[], help="Categories such as cs.CL cs.LG")
    find.add_argument("--limit", type=page_size, default=50, help="Papers kept per query")
    find.add_argument("--top", type=positive, default=20, help="Papers printed")
    find.add_argument("--out", type=Path, help="Save Markdown here and JSON next to it")
    find.set_defaults(run=search)
    deep = commands.add_parser("read", help="Outline a paper or find terms in its full text")
    deep.add_argument("paper", help="arXiv ID or URL")
    deep.add_argument("--find", nargs="+", default=[], help="Terms to locate")
    deep.add_argument("--regex", action="store_true", help="Treat terms as patterns, e.g. stale\\w*")
    deep.add_argument("--show", type=positive, default=5, help="Passages printed per term")
    deep.set_defaults(run=read)
    args = parser.parse_args(argv)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    try:
        return args.run(args)
    except (FetchError, ValueError, re.error) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
