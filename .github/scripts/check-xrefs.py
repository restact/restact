#!/usr/bin/env python3
"""Cross-reference checker for the REST:ACT spec drafts.

    python3 check-xrefs.py [--root DIR]

Checks every draft-*.md plus registries/*.md under the root (default: the current directory) and prints
`FAIL <rule> <file>: <message>` or `WARN <rule> <file>: <message>`. Exit 0 with no FAIL line, else 1.

Rules: anchors-unique, undeclared-ref, d6-target, uncited-ref, registry-ref, fence, form.
"""
import argparse
import pathlib
import re
import sys

import yaml

# A registry Reference cell that cites no draft section, or a section that no heading or more than one heading
# matches, fails. Set this to False to have those findings only warn while a row is being drafted.
REGISTRY_REF_STRICT = True

# Anchors of the standard sections (introduction, terminology, security, IANA) that the core and the independent
# drafts each carry. Each draft renders on its own, so these anchors may repeat across drafts. Other tools that
# rewrite or audit anchors keep the same list.
BOILERPLATE_ANCHORS = {"introduction", "terminology", "security", "iana"}

# Drafts that are edited independently and do not cite the others by local anchor.
# Matched as a docname prefix. Their anchors need to be unique only within the draft itself, so they take no part
# in the cross-draft anchor rule. This is not a boilerplate list: it exempts whole drafts, not anchor names.
INDEPENDENT_DRAFTS = ("draft-byrd-restact-presentation",)

# Docname prefix of the core protocol draft, which a registry cell calls just `draft`.
CORE_DRAFT = "draft-byrd-restact-protocol"

HEADING = re.compile(r"^(#{1,6})\s+(.*?)\s*$")
HEAD_ANCHOR = re.compile(r"\s*\{#([^}\s]+)\}\s*$")
REF = re.compile(r"\{\{([^{}\n]*)\}\}")
PLAIN_KEY = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.:-]*$")
# The D6 form names a section of another draft by its quoted heading. Accepted spellings: `"H" section of
# {{tag}}`, the plural `"A" and "B" sections of {{tag}}` (also comma-separated), and the possessive
# `{{tag}}'s "H" section`. A quoted heading may wrap across lines.
_QUOTED = r"[\"“][^\"”]{1,200}?[\"”]"
_QUOTED_LIST = _QUOTED + r"(?:(?:\s*,\s*and\s+|\s*,\s*|\s+and\s+)" + _QUOTED + r")*"
D6 = re.compile(r"(" + _QUOTED_LIST + r")\s+sections?\s+of\s+\{\{([^{}\n]*)\}\}")
D6_POSSESSIVE = re.compile(r"\{\{([^{}\n]*)\}\}['’]s\s+(" + _QUOTED_LIST + r")\s+sections?")
QUOTED = re.compile(_QUOTED)
# An inline code span stays inside one paragraph: its text may wrap across lines but never crosses a blank line.
CODE_SPAN = re.compile(r"(`+)(?!`)((?:(?!\n[ \t]*\n).)+?)(?<!`)\1(?!`)", re.S)
LIST_ITEM = re.compile(r"^\s*(?:[-*+]|\d+[.)])\s")
FENCE = re.compile(r"^\s*(```+|~~~+)")
LINK = re.compile(r"\]\(([^)\s]*)\)")
LINK_MD = re.compile(r"\[([^\]]*)\]\([^)\s]*\)")

out = []  # (level, rule, file, message)


def emit(level, rule, f, msg):
    out.append((level, rule, f, msg))


def norm(text):
    """Collapse runs of whitespace, so a heading wrapped across lines compares equal to its heading line."""
    return " ".join(text.split())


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
        prev_blank = True
        prev_code = False
        in_list = False
        for n in range(self.body_start, len(self.lines)):
            line = self.lines[n]
            blank = not line.strip()
            m = FENCE.match(line)
            if m:
                mark = m.group(1)
                if fence is None:
                    fence = mark[0]
                elif mark[0] == fence:
                    fence = None
                prev_blank, prev_code = False, False
                continue
            if fence:
                for r in REF.finditer(line):
                    self.refs.append((n + 1, r.group(1), True))
                continue
            if blank:
                prev_blank = True
                prose.append((n + 1, line))
                continue
            indented = re.match(r" {4}|\t", line) is not None
            # An indented block after a blank line is literal code unless it continues a list item.
            # kramdown-rfc leaves `{{x}}` there as plain text, so it is neither a reference nor a citation.
            code = indented and (prev_blank or prev_code) and not in_list
            if not indented:
                in_list = LIST_ITEM.match(line) is not None
            elif LIST_ITEM.match(line):
                in_list = True
            prev_blank, prev_code = False, code
            if code:
                prose.append((n + 1, ""))
                continue
            h = HEADING.match(line)
            if h:
                title = h.group(2)
                a = HEAD_ANCHOR.search(title)
                anchor = a.group(1) if a else None
                if a:
                    title = title[:a.start()]
                self.headings.append((n + 1, norm(title), anchor))
            prose.append((n + 1, line))
        # References and D6 forms in prose may wrap across lines: scan paragraph text joined by line.
        # Inline code spans are blanked first (newlines kept) because they are literal text too.
        raw = "\n".join(l for _, l in prose)
        joined = CODE_SPAN.sub(lambda m: re.sub(r"[^\n]", " ", m.group(0)), raw)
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
        # Blanking keeps every offset, so a quoted heading found in `joined` is read back from `raw`: a heading
        # may itself hold a code span, as "Model Completion (OPTIONAL, feature `llm-connector`)" does.
        for r in D6.finditer(joined):
            for q in QUOTED.findall(raw[r.start(1):r.end(1)]):
                self.d6.append((lineno(r.start()), norm(q[1:-1]), r.group(2).strip()))
        for r in D6_POSSESSIVE.finditer(joined):
            for q in QUOTED.findall(raw[r.start(2):r.end(2)]):
                self.d6.append((lineno(r.start()), norm(q[1:-1]), r.group(1).strip()))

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


def title_forms(title):
    """The spellings by which a registry cell may cite a heading: the full text, the text without a trailing
    parenthetical, the text before the first colon, and the text before the first comma."""
    forms = {title}
    forms.add(norm(re.sub(r"\s*\([^()]*(?:\([^()]*\)[^()]*)*\)\s*$", "", title)))
    for sep in (":", ","):
        if sep in title:
            forms.add(norm(title.split(sep, 1)[0]))
    forms.discard("")
    return forms


def check_textual_cite(level, name, n, cell, drafts):
    """Resolve the textual `draft §Heading` / `<docname> §Heading` citations in a Reference cell.

    A cell may hold several, separated by `;`, each naming one or more headings: `draft §A, §B; other-doc §C`.
    A segment with no `§` (a file path, an ADR link) is not a draft citation and is skipped. `draft` means the
    core protocol draft; any other word is matched against a draft's docname or file stem, and a segment that
    starts at a `§` reuses the previous segment's document.

    Cells usually cite a section by a short title, so a citation matches a heading spelled in full, without a
    trailing parenthetical, or cut at its first colon or comma (see `title_forms`). Matching is case-sensitive. A
    citation that matches no heading, or two different ones, is reported.
    """
    who = None
    for seg in cell.split(";"):
        seg = LINK_MD.sub(r"\1", seg)
        if "\u00a7" not in seg:
            continue
        head, *pieces = seg.split("\u00a7")
        word = head.strip().strip("`").split()[-1:] if head.strip() else []
        if word:
            who = word[0].strip("`")
        if who is None:
            emit(level, "registry-ref", name, f"line {n}: citation {seg.strip()!r} names no draft")
            continue
        if who == "draft":
            found = [d for d in drafts if str(d.meta.get("docname") or d.path.stem).startswith(CORE_DRAFT)]
        else:
            found = [d for d in drafts if who in (str(d.meta.get("docname") or ""), d.path.stem)]
        if not found:
            emit(level, "registry-ref", name, f"line {n}: no draft matches {who!r}")
            continue
        # One entry per heading, so two headings with the same text stay two matches.
        titles = [t for d in found for _, t, _ in d.headings]
        for piece in pieces:
            heading = norm(piece.strip().strip(",").strip("`\"“”' "))
            if not heading:
                continue
            matches = [t for t in titles if heading in title_forms(t)]
            if not matches:
                emit(level, "registry-ref", name, f"line {n}: no heading \"{heading}\" in {found[0].name}")
            elif len(matches) > 1:
                emit(level, "registry-ref", name,
                     f"line {n}: \"{heading}\" is ambiguous in {found[0].name}: "
                     + " and ".join(f"\"{t}\"" for t in matches))


# A row whose defining section is not written yet carries this placeholder at the start of its Reference cell,
# naming the issue that tracks the section. The checker accepts exactly this form and nothing looser.
PLACEHOLDER = re.compile(r"none yet \(stackumi/restact#[1-9][0-9]*\)(;|$)")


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
            placeholder = PLACEHOLDER.match(cell)
            if placeholder:
                # The placeholder stands in for the draft section only; the rest of the cell is checked as usual.
                cell = cell[placeholder.end():]
            targets = [t for t in LINK.findall(cell) if t.startswith("../")]
            if "\u00a7" in cell:
                check_textual_cite(level, name, n, cell, drafts)
            elif not targets and not placeholder:
                emit(level, "registry-ref", name, f"line {n}: Reference cell cites no draft section")
            if not targets:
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
    args = ap.parse_args()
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
