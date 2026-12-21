"""Prepare a fresh session outside the repository, without the answer key."""
import argparse
import json
import shutil
import subprocess
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[1]
original = "6cc8819107a510ae1a059a3744e9c56c2afd745d"
saved_guide = "1b10ac0f886326ba5779800ea047be623e85c5ee"
current_baseline = "bbc64da68f66dbe77fb2a992a09cecc357581118"
runner = "be8ec7c407b109f389b5cf97cf1e035f2c0cef62"


def show(repo, rev, path):
    return subprocess.check_output(["git", "-C", repo, "show", f"{rev}:{path}"], text=True)


# Each pair names the sources seen by the control and treatment readers.
studies = {
    "current": ("baseline", "working"),
    "pilot": ("baseline", "first_guide"),
    "followup": ("first_guide", "shared_row"),
    "decisions": ("shared_row", "first_edits"),
    "owners": ("first_edits", "working"),
}
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("version", choices=("original", "guide"))
parser.add_argument("dest", type=Path)
parser.add_argument("--study", choices=studies, default="current")
args = parser.parse_args()
control, treatment = studies[args.study]
variant = control if args.version == "original" else treatment
names = "protocol objects events connectors mcp delegation presentation http-verbs".split()
files = {"registry": "registries/feature-tokens.md", "concepts": "concepts.md", "interop": "interop/README.md"}
files.update({name.replace("-", "_"): f"draft-byrd-restact-{name}-00.md" for name in names})
# Keep the original MCP invocation tool with its questions and guide.
current = args.study == "current"
baseline = current_baseline if current else original
docs = {k: show(root, baseline, path) for k, path in files.items()}


def guide_source(path):
    return (root / path).read_text() if current else show(root, saved_guide, path)



if variant != "baseline":
    if variant in ("working", "first_edits"):
        for k in ("registry", "concepts", "interop"):
            docs[k] = guide_source(files[k])
        if variant == "first_edits":
            old_row = (here / "decisions/scope-row.txt").read_text()
            scope_row, = (line for line in docs["registry"].splitlines(True)
                          if line.startswith("| `invocation-write-scope`"))
            docs["registry"] = docs["registry"].replace(scope_row, old_row)
    else:
        # Restore the pilot links against the pinned sources, independently of later edits.
        for edit in json.loads((here / "pilot/entry-points.json").read_text()):
            source = edit["source"]
            lines = docs[source].splitlines(True)
            lines[edit["start"]:edit["stop"]] = edit["lines"]
            docs[source] = "".join(lines)
    docs["write_scope"] = guide_source("interop/write-scope.md")
    if variant == "first_guide":
        old_row = (here / "pilot/shared-row.txt").read_text()
        current_row, = (line for line in docs["write_scope"].splitlines(True)
                        if line.startswith("| [Write a shared property]"))
        docs["write_scope"] = docs["write_scope"].replace(current_row, old_row)
for name, path in [("checks", "src/write_scope.rs"), ("runner", "README.md")]:
    docs[name] = show(root.parent / "restactd", runner, "conformance/" + path)
dest = args.dest
dest.mkdir(mode=0o700, parents=True)
(dest / "docs.json").write_text(json.dumps({k: v.splitlines() for k, v in docs.items()}))
shutil.copy(here / "reader.py", dest)
cases = here / args.study if (here / args.study / "questions.txt").exists() else here
shutil.copy(cases / "questions.txt", dest)
