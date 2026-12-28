"""Local prose review hints and before/after checks for UTF-8 manuscripts."""
import argparse
import re
import sys
from collections import Counter
from pathlib import Path

PATTERNS = {
    "number": r"(?<![0-9.])[+−-]?\d+(?:\.\d+)?(?:[eE][+-]?\d+)?(?:\\?%|％|\s*个百分点|\s*毫秒|\s*(?:ms|kg|GB|MB|Hz|pp)\b)?",
    "reference": r"\\(?:[a-zA-Z]*cite[a-zA-Z]*|ref|eqref|autoref|cref|Cref|label)\*?(?:\[[^\]]*\])*\{[^{}]+\}",
    "math": r"(?<!\\)\$\$.*?\$\$|(?<!\\)\$[^$\n]+?(?<!\\)\$|\\\(.*?\\\)|\\\[.*?\\\]",
    "qualifier": r"\b(?:not|no|never|only|may|might|could|significant(?:ly)?|causes?|associated)\b|未|不|仅|可能|显著|因果|相关",
}
HINTS = re.compile(
    r"值得(?:注意|指出)的是|众所周知|毋庸置疑|具有重要意义|卓越的性能|"
    r"\bit is (?:important|worth) (?:to (?:note|highlight)|noting) that\b|"
    r"\bin (?:the|today's) rapidly (?:evolving|changing) landscape\b", re.I
)


DEFENSIVE = re.compile(
    r"审稿人可能(?:会)?(?:质疑|认为)|我们(?:希望|必须)强调|我们已经尽力|"
    r"我们并未声称|可能似乎|受篇幅所限|"
    r"\b(?:reviewers? (?:may|might) (?:argue|question|object)|"
    r"we (?:wish to emphasize|do not claim)|might possibly suggest|"
    r"due to space (?:limitations|constraints))\b", re.I
)


def inspect_draft(text):
    for line_no, line in enumerate(text.splitlines(), 1):
        for match in HINTS.finditer(line):
            print(f"Line {line_no}: review wording: {match.group()}")
        for match in DEFENSIVE.finditer(line):
            print(f"Line {line_no}: check defensive framing in context: {match.group()}")


def compare(before, after):
    changes = []
    for label, pattern in PATTERNS.items():
        flags = re.DOTALL
        if label == "qualifier":
            flags |= re.IGNORECASE
        original = Counter(re.findall(pattern, before, flags))
        revised = Counter(re.findall(pattern, after, flags))
        for action, tokens in (("removed", original - revised), ("added", revised - original)):
            for token, count in tokens.items():
                changes.append(f"{label} {action} x{count}: {token!r}")
    return changes


HEADING = re.compile(
    r"^\s*(?:#{1,6}\s+(.+)|\\(?:section|subsection|chapter)\*?\{([^}]+)\}"
    r"|\\begin\{(abstract)\}|(Abstract|Introduction|Methods?|Results|Discussion|Conclusion|References))\s*$",
    re.I,
)


def inspect_voice(text, latex=False):
    """Approximate prose counts, retaining source lines across wrapped sentences."""
    section = "Body"
    counts = Counter()
    run = []
    boundary = True
    fence = None

    def finish_run():
        if len(run) >= 2:
            print(f"Lines {run[0]}-{run[-1]}: {len(run)} consecutive We openings")
        run.clear()

    def finish_section():
        finish_run()
        if counts["sentences"]:
            print(f"{section}: we={counts['we']} our={counts['our']} us={counts['us']} "
                  f"We openings={counts['starts']}/{counts['sentences']} estimated sentences")
        counts.clear()

    for line_no, line in enumerate(text.splitlines(), 1):
        stripped = line.strip()
        if fence:
            if stripped.startswith(fence):
                fence = None
            continue
        if stripped.startswith(("~~~", chr(96) * 3)):
            fence = stripped[:3]
            continue
        if stripped.startswith((">", "%")):
            continue
        if latex:
            line = re.sub(r"(?<!\\)%.*", "", line)
            stripped = line.strip()
            if stripped in {r"\begin{document}", r"\end{document}"}:
                continue
        if stripped.startswith((r"\bibliography{", r"\begin{thebibliography}", r"\printbibliography")):
            break
        heading = HEADING.match(line)
        if heading or stripped == r"\end{abstract}":
            finish_section()
            section = next(filter(None, heading.groups())) if heading else "Body"
            if section.lower() in {"references", "bibliography"}:
                break
            boundary = True
            continue
        if not stripped:
            finish_run()
            boundary = True
            continue
        line = re.sub(r"\\(?:emph|textbf|textit|textsc)\{([^{}]*)\}", r"\1", line)
        line = re.sub(r"\b(?:e\.g|i\.e|et al|Fig|Eq|Dr|Sec)\.", "abbr", line)
        for token in re.finditer(r"[A-Za-z]+|\d+(?:\.\d+)?|[.!?]+(?=\s|$)", line):
            word = token.group()
            if word[0] in ".!?":
                boundary = True
                continue
            if word.lower() in {"we", "our", "us"} and word != "US":
                counts[word.lower()] += 1
            if boundary:
                counts["sentences"] += 1
                if word.lower() == "we":
                    run.append(line_no)
                    counts["starts"] += 1
                else:
                    finish_run()
            boundary = False
        if re.search(r"\bwe (?:can see|find|observe|note|show) that\b", line, re.I):
            print(f"Line {line_no}: consider leading with the finding")
    finish_section()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("draft", type=Path)
    parser.add_argument("revision", nargs="?", type=Path)
    parser.add_argument("--voice", action="store_true", help="Review first-person use by section")
    args = parser.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        # Legacy code pages such as GBK cannot print every character in a manuscript.
        sys.stdout.reconfigure(errors="backslashreplace")
    before = args.draft.read_text(encoding="utf-8-sig")
    after = args.revision.read_text(encoding="utf-8-sig") if args.revision else before
    inspect_draft(after)
    if args.voice:
        if args.revision:
            print("Original")
            inspect_voice(before, args.draft.suffix.lower() == ".tex")
            print("Revision")
        inspect_voice(after, (args.revision or args.draft).suffix.lower() == ".tex")
    if args.revision:
        changes = compare(before, after)
        for change in changes:
            print(change)
        print(f"Token changes for review: {len(changes)}")
        if changes:
            raise SystemExit(1)


if __name__ == "__main__":
    main()
