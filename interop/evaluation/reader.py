"""Run one private, instrumented documentation session. Python standard library only."""
import json
import re
import sys
import time
from pathlib import Path

base = Path(__file__).resolve().parent
docs = json.loads((base / "docs.json").read_text())
questions = (base / "questions.txt").read_text().splitlines()
log = base / "events.jsonl"
history = [json.loads(line) for line in log.read_text().splitlines()] if log.exists() else []
index = sum(event["action"] == "answer" for event in history)
if index == len(questions):
    sys.exit("Complete")
action, *args = sys.argv[1:]
marked = history and history[-1]["action"] == "mark"
if not history and action != "start":
    sys.exit("Run start first")
if marked and action != "answer":
    sys.exit("Record your answer first")
event = {"q": index + 1, "action": action, "args": args, "time": time.monotonic()}
output = []
if action == "start" and not history:
    output = ["Sources: " + ", ".join(docs), "Assume all other permissions, capabilities and required features are present. Judge each operation separately. Use the draft for protocol questions."]
    output += [f"registry:{i} {s}" for i, s in enumerate(docs["registry"], 1) if s.startswith("| `invocation-write-scope`")]
elif action in ("find", "read") and not marked:
    if action == "find":
        term, *sources = args
        lines = ((name, i, line) for name in sources or docs for i, line in enumerate(docs[name], 1)
                 if term.casefold() in line.casefold())
    else:
        name, start, end = args
        lines = ((name, i, docs[name][i-1]) for i in range(max(1, int(start)), min(int(end), len(docs[name])) + 1))
    for name, i, line in lines:
        if len(output) >= 70 or sum(map(len, output)) >= 6500:
            output.append("Truncated. Narrow the search or range.")
            break
        output.append(f"{name}:{i} {line}")
    if not output:
        output.append("No matches")
elif action == "mark" and not marked:
    seen = {ref for e in history for ref in e.get("lines", [])}
    if not args or any(ref not in seen for ref in args):
        sys.exit("Cite one or more displayed source:line references, separated by spaces.")
    output = ["Evidence recorded. Now answer using Y/N in order, confidence high/medium/low and one short explanation."]
elif action == "answer" and marked:
    decisions = len(re.findall(r"\(\d+\)", questions[index])) or 1
    if (len(args) != 3 or not re.fullmatch(f"[YN]{{{decisions}}}", args[0])
            or args[1] not in ("high", "medium", "low") or not args[2].strip()):
        sys.exit(f"Use answer CODE confidence 'explanation'. Expected {decisions} Y/N decisions.")
    index += 1
else:
    sys.exit("Use start, find 'literal' [source ...], read source first last, mark source:line [...], or answer CODE confidence 'reason'")
text = "\n".join(output)
event["lines"] = re.findall(r"^(\w+:\d+) ", text, re.M)
event["chars"] = len(text)
with log.open("a") as f:
    print(json.dumps(event), file=f)
if text:
    print(text)
if action in ("start", "answer"):
    print(f"Q{index+1}. {questions[index]}" if index < len(questions) else "Complete")
