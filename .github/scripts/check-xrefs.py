#!/usr/bin/env python3
"""Cross-reference checker for the REST:ACT spec drafts.

Run by CI (.github/workflows/render.yml) beside check-links.py; needs PyYAML.

    python3 check-xrefs.py [--root DIR] [--strict-registries]

Checks every draft-*.md plus registries/*.md under the root (default: the current directory) and prints
`FAIL <rule> <file>: <message>` or `WARN <rule> <file>: <message>`. Exit 0 with no FAIL line, else 1.

Rules: anchors-unique, undeclared-ref, d6-target, uncited-ref, registry-ref, fence, form.
"""
import argparse
import pathlib
import re
import sys

import yaml

# Until S6 (PLAN S0) the registry-cell check only warns, because some registry rows cite no draft section yet.
# Flip this to True at S6; `--strict-registries` does the same from the command line.
REGISTRY_REF_STRICT = False

# Anchors of the standard skeleton sections that every draft carries (PLAN A.1, coordinator ruling 2026-11-03).
# Each draft renders on its own, so these may repeat across drafts. Keep in step with BOILERPLATE_ANCHORS in
# split.py and audit.py.
BOILERPLATE_ANCHORS = {"introduction", "terminology", "security", "iana"}

# Drafts the split never edits and that do not cite the others by local anchor (coordinator ruling 2026-11-03).
# Matched as a docname prefix. Their anchors need to be unique only within the draft itself, so they take no part
# in the cross-draft anchor rule. This is not a boilerplate list: it exempts whole drafts, not anchor names.
INDEPENDENT_DRAFTS = ("draft-byrd-restact-presentation",)

HEADING = re.compile(r"^(#{1,6})\s+(.*?)\s*$")
HEAD_ANCHOR = re.compile(r"\s*\{#([^}\s]+)\}\s*$")
REF = re.compile(r"\{\{([^{}\n]*)\}\}")
PLAIN_KEY = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.:-]*$")
D6 = re.compile(r"[\"“]([^\"”\n]+?)[\"”]\s+section\s+of\s+\{\{([^{}\n]*)\}\}")
FENCE = re.compile(r"^\s*(```+|~~~+)")
LINK = re.compile(r"\]\(([^)\s]*)\)")

out = []  # (level, rule, file, message)


def emit(level, rule, f, msg):
    out.append((level, rule, f, msg))


def split_front_matter(text):
    """Return (front matter text, body lines, index of the first body line)."""
    lines = text.split("\n")
    if lines and lines[0].strip() == "---":
        for i in range(1, len(lines)):
            # kramdown-rfc ends the front matter at `---` or at the first `--- abstract` / `--- middle` line.
            if lines[i].strip() == "---" or lines[i].startswith("--- "):
                return "\n".join(lines[1:i]), lines, i + 1
    return "", lines, 0


class Draft:
    def __init__(self, path, root):
        self.path = path
        self.name = path.relative_to(root).as_posix()
        text = path.read_text(encoding="utf-8")
        fm, self.lines, self.body_start = split_front_matter(text)
        try:
            self.meta = yaml.safe_load(fm) or {}
        except yaml.YAMLError as e:
            self.meta = {}
            emit("FAIL", "form", self.name, f"front matter is not valid YAML: {e}".replace("\n", " "))
        self.declared = {}
        for cls in ("normative", "informative"):
            entries = self.meta.get(cls) or {}
            if isinstance(entries, dict):
                for key, val in entries.items():
                    self.declared[str(key)] = val
        self.headings = []  # (lineno, text, anchor or None)
        self.refs = []      # (lineno, raw, in_fence)
        self.d6 = []        # (lineno, heading, tag)
        self.scan()

    def scan(self):
        fence = None
        prose = []
        for n in range(self.body_start, len(self.lines)):
            line = self.lines[n]
            m = FENCE.match(line)
            if m:
                mark = m.group(1)
                if fence is None:
                    fence = mark[0]
                elif mark[0] == fence:
                    fence = None
                continue
            if fence:
                for r in REF.finditer(line):
                    self.refs.append((n + 1, r.group(1), True))
                continue
            h = HEADING.match(line)
            if h:
                title = h.group(2)
                a = HEAD_ANCHOR.search(title)
                anchor = a.group(1) if a else None
                if a:
                    title = title[:a.start()]
                self.headings.append((n + 1, title.strip(), anchor))
            prose.append((n + 1, line))
        # References and D6 forms in prose may wrap across lines: scan paragraph text joined by line.
        joined = "\n".join(l for _, l in prose)
        starts = []
        pos = 0
        for n, l in prose:
            starts.append((pos, n))
            pos += len(l) + 1

        def lineno(off):
            ln = starts[0][1] if starts else 0
            for p, n in starts:
                if p > off:
                    break
                ln = n
            return ln

        for r in REF.finditer(joined):
            self.refs.append((lineno(r.start()), r.group(1), False))
        for r in D6.finditer(joined):
            self.d6.append((lineno(r.start()), r.group(1).strip(), r.group(2).strip()))

    def anchors(self):
        return {a for _, _, a in self.headings if a}

    def docname_of(self, tag):
        """The docname a declared reference's seriesinfo gives, or None."""
        ent = self.declared.get(tag)
        if isinstance(ent, dict):
            si = ent.get("seriesinfo")
            if isinstance(si, dict) and si.get("Internet-Draft"):
                return str(si["Internet-Draft"])
        return None


def check_drafts(drafts):
    by_doc = {}
    for d in drafts:
        by_doc[str(d.meta.get("docname") or d.path.stem)] = d

    # Anchors are unique inside a draft, and across drafts except for the boilerplate anchors.
    owner = {}
    for d in drafts:
        seen = {}
        for ln, _, a in d.headings:
            if not a:
                continue
            if a in seen:
                emit("FAIL", "anchors-unique", d.name, f"line {ln}: anchor {{#{a}}} also on line {seen[a]}")
            seen.setdefault(a, ln)
            if a in BOILERPLATE_ANCHORS or d.path.name.startswith(INDEPENDENT_DRAFTS):
                continue
            if a in owner and owner[a] != d.name:
                emit("FAIL", "anchors-unique", d.name, f"line {ln}: anchor {{#{a}}} is also in {owner[a]}")
            owner.setdefault(a, d.name)

    for d in drafts:
        local = d.anchors()
        cited = set()
        for ln, raw, in_fence in d.refs:
            if in_fence:
                emit("FAIL", "fence", d.name, f"line {ln}: {{{{{raw}}}}} inside a fenced block")
                continue
            if not PLAIN_KEY.match(raw):
                emit("FAIL", "form", d.name, f"line {ln}: {{{{{raw}}}}} is not the plain {{{{key}}}} form")
                continue
            if raw in d.declared:
                cited.add(raw)
            elif raw not in local:
                emit("FAIL", "undeclared-ref", d.name,
                     f"line {ln}: {{{{{raw}}}}} is neither a local anchor nor a declared reference")
        for key in d.declared:
            if key not in cited:
                emit("FAIL", "uncited-ref", d.name, f"declared reference {key} is never cited")
        for ln, heading, tag in d.d6:
            if not PLAIN_KEY.match(tag):
                continue  # reported by the form rule
            if tag in local and tag not in d.declared:
                continue
            docname = d.docname_of(tag)
            if tag not in d.declared:
                continue  # reported by undeclared-ref
            if not docname:
                emit("FAIL", "d6-target", d.name,
                     f"line {ln}: reference {tag} gives no Internet-Draft docname")
                continue
            target = by_doc.get(docname)
            if target is None:
                emit("FAIL", "d6-target", d.name,
                     f"line {ln}: \"{heading}\" section of {{{{{tag}}}}}: no draft with docname {docname}")
                continue
            if heading not in {t for _, t, _ in target.headings}:
                emit("FAIL", "d6-target", d.name,
                     f"line {ln}: no heading \"{heading}\" in {target.name} (tag {tag})")


def check_registries(root, drafts):
    level = "FAIL" if REGISTRY_REF_STRICT else "WARN"
    by_file = {d.name: d for d in drafts}
    for path in sorted((root / "registries").glob("*.md")):
        name = path.relative_to(root).as_posix()
        in_ref_table = False
        fence = None
        for n, line in enumerate(path.read_text(encoding="utf-8").split("\n"), 1):
            m = FENCE.match(line)
            if m:
                fence = None if fence == m.group(1)[0] else (fence or m.group(1)[0])
                continue
            if fence:
                continue
            s = line.strip()
            if not s.startswith("|"):
                in_ref_table = False
                continue
            cells = [c.strip() for c in re.split(r"(?<!\\)\|", s.strip("|"))]
            if re.fullmatch(r"[\s:|-]+", s):
                continue
            if not in_ref_table and cells and cells[-1].lower() == "reference":
                in_ref_table = True
                continue
            if not in_ref_table:
                continue
            cell = cells[-1]
            targets = [t for t in LINK.findall(cell) if t.startswith("../")]
            if not targets:
                if "\u00a7" not in cell:  # a textual `draft §Section` citation is accepted for now
                    emit(level, "registry-ref", name, f"line {n}: Reference cell cites no draft section")
                continue
            for t in targets:
                file, _, anchor = t[3:].partition("#")
                dest = root / file
                if not dest.is_file():
                    emit(level, "registry-ref", name, f"line {n}: {t} names a document that does not exist")
                elif anchor:
                    d = by_file.get(file)
                    if d is None:
                        d = Draft(dest, root) if file.startswith("draft-") else None
                    anchors = d.anchors() if d else set(
                        re.findall(r"\{#([^}\s]+)\}", dest.read_text(encoding="utf-8")))
                    if anchor not in anchors:
                        emit(level, "registry-ref", name, f"line {n}: {t} names a heading that does not exist")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--root", default=".")
    ap.add_argument("--strict-registries", action="store_true",
                    help="make registry-ref findings fail instead of warn")
    args = ap.parse_args()
    global REGISTRY_REF_STRICT
    REGISTRY_REF_STRICT = REGISTRY_REF_STRICT or args.strict_registries
    root = pathlib.Path(args.root).resolve()
    drafts = [Draft(p, root) for p in sorted(root.glob("draft-*.md"))]
    check_drafts(drafts)
    check_registries(root, drafts)
    for level, rule, f, msg in out:
        print(f"{level} {rule} {f}: {msg}")
    fails = sum(1 for o in out if o[0] == "FAIL")
    warns = len(out) - fails
    if fails:
        print(f"{fails} failure(s), {warns} warning(s)")
        sys.exit(1)
    print(f"cross-references ok ({warns} warning(s))")


if __name__ == "__main__":
    main()
