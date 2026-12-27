# Write scope model evaluation

Test whether an agent can find and apply the rules using the original
documentation or the same material with the [guide](../write-scope.md).
These runs measure model lookup and reasoning on specific questions.
They can’t tell us how easily a newcomer learns REST:ACT or what keeps
them interested. No model service, credential or network access is needed
to prepare or score a run.

## Replay the saved scores

Read the [findings and limitations](results.md). To verify the totals
locally, run these commands from this directory. You only need the saved response
tables and both judges’ grades.

```sh
python3 score.py report pilot
python3 score.py report followup
python3 score.py report decisions
python3 score.py report owners
```

| Study | `original` | `guide` | Questions |
|---|---|---|---:|
| `pilot` | Baseline | First guide and links | 8 |
| `followup` | First guide | Revised shared-property row | 1 |
| `decisions` | Revised shared-property row | Registry, concepts and HTTP checklist edits | 5 |
| `owners` | Those edits | Explicit caller and owner comparison | 2 |

## Run the comparison

Use Python 3 from this directory with `restactd` checked out beside
`restact`. For a new comparison, [preparation](prepare.py) reads the registry,
concepts, interop page and drafts at `bbc64da`. The guide version replaces
the three entry points with working copies and adds the current guide.
Both versions use the same drafts, runner README and checks (restactd
`be8ec7c40`). Neither includes review notes or an answer key.

The saved studies used an earlier MCP draft with one invocation tool,
`invoke_verb`. Selecting a study restores the earlier drafts at `6cc8819`
and uses the guide and entry points saved at `1b10ac0` for the revisions
below. New comparisons use `call_function` and `call_action`.

Create a fresh directory per experiment. Use a new session ID per reader.
This example sets up one pair. Add pairs for each model and repetition
before collecting the answers.

```sh
run=$(mktemp -d)
printf '%s\n' 'r14 Luna original' 'r52 Luna guide' > "$run/sessions.txt"
while read -r id model version; do
  python3 prepare.py "$version" "$run/$id"
done < "$run/sessions.txt"
```

By default this compares the baseline with the current guide. For a study
above, add `--study NAME` to the preparation command. If the study has its
own `questions.txt` and `rubric.txt`, copy both from that study’s directory
into the run directory before collecting. Keep the answer key outside the
reader directories. Ask for one decision per numbered part, or one per
question when there are no numbered parts.

The [pilot links](pilot/entry-points.json) apply to the pinned baseline.
The [earlier shared-property wording](pilot/shared-row.txt) and
[earlier owner wording](decisions/scope-row.txt) restore the rows used in
their respective comparisons. Keep the remaining documents fixed when
replaying an experiment.

Give each reader a fresh context, its own session path and the following
instructions. Substitute the absolute path to its copy of `reader.py`.
Use the same tools and model settings within a pair. Alternate which
version runs first. Keep the questions in the same order within a pair.

> You are an independent documentation reader in a timed study. Only use
> functions.exec to call tools.exec_command with this command prefix
> `python3 SESSION/reader.py`. Do not read any files directly, inspect the
> script, search the web, delegate, or consult others. Run `start` first.
> Work sequentially through all prompts using only the provided sources.
> Use `find 'literal' [source ...]` for case-insensitive substring search and
> `read source first last` for numbered lines. As soon as you locate the
> governing evidence, run `mark source:line [source:line ...]` citing the
> best displayed lines, including previously displayed lines when useful.
> Then use `answer CODE high|medium|low 'brief explanation'` with one Y or N
> per decision and up to 55 words explaining the rules and outcomes,
> without source names or citations in the prose. Each answer reveals the
> next prompt. Prioritize accuracy and efficient lookup. Do not pause for
> feedback. Once Complete, return only Complete.

The reader records elapsed time from revealing each question to marking
evidence, including tool latency. It verifies the lines were shown. A
reader can cite irrelevant text or reuse a previous lookup, so inspect
citations alongside correctness. Lookups count search and read commands.
Characters count the text returned by those commands and the starting
registry view. The count excludes questions and gives a rough estimate of how much text a reader saw.
Sessions use separate document sets and instructions in a shared workspace.
They rely on the readers following those instructions.

## Score independently

```sh
python3 score.py collect "$run"
python3 score.py packet "$run" 23 > "$run/a.txt"
python3 score.py packet "$run" 71 > "$run/b.txt"
```

Give each packet to a separate fresh judge. Use different model levels.
Each packet contains the questions, rubric and explanations in shuffled
order. Judges cannot see the version labels, reader identities, predictions
or timing in the packets. Save the returned JSON objects as `judge-a.json`
and `judge-b.json` in the run directory. Keep all response IDs.

```sh
python3 score.py report "$run"
```

A scenario passes when every prediction matches the key and both judges
accept the explanation. Report predictions and explanations separately
too. Inspect disagreements and high-confidence errors. The first seven pilot questions and all the shorter
studies cover security boundaries. Pilot question 8 covers interpreting
conformance results and publication behavior. Compare each model with itself before
pooling results. Repeated answers from the same session are correlated.
