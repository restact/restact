#!/usr/bin/env python3
"""Fail if a relative Markdown link does not resolve inside the repo."""
import pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
LINK = re.compile(r"\]\(([^)\s]*)(?:\s+\"[^\"]*\")?\)|^\[[^\]]+\]:\s*(\S+)", re.M)
bad = []
for md in sorted(ROOT.rglob("*.md")):
    if ".git" in md.parts:
        continue
    text = re.sub(r"```.*?```|~~~.*?~~~|`[^`\n]*`", "", md.read_text(), flags=re.S)
    for m in LINK.finditer(text):
        target = m.group(1) or m.group(2) or ""
        if not target or re.match(r"([a-z][a-z0-9+.-]*:|#)", target):
            continue
        dest = (md.parent / target.split("#")[0]).resolve()
        if ROOT not in (dest, *dest.parents) or not dest.exists():
            bad.append(f"{md.relative_to(ROOT)}: {target}")
if bad:
    print("\n".join(bad))
    sys.exit(1)
print("relative links ok")
