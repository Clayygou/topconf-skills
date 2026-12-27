"""Local prose review hints and before/after checks for UTF-8 manuscripts."""
import argparse
import re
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


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("draft", type=Path)
    parser.add_argument("revision", nargs="?", type=Path)
    args = parser.parse_args()
    before = args.draft.read_text(encoding="utf-8-sig")
    after = args.revision.read_text(encoding="utf-8-sig") if args.revision else before
    inspect_draft(after)
    if args.revision:
        changes = compare(before, after)
        for change in changes:
            print(change)
        print(f"Token changes for review: {len(changes)}")
        if changes:
            raise SystemExit(1)


if __name__ == "__main__":
    main()
