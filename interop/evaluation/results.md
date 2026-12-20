# Write scope evaluation, December 19–20, 2026

**Keep the shared-property clarification. Hold off on extending the guide
format to other features.** The first guide took longer to navigate overall
and readers explained the same number of scenarios correctly. The follow-up
found a faster way to explain one rule. The [targeted edits](#targeted-edits) that followed improved one
safety decision but did not meet both criteria overall.

## Eight scenarios

Twelve fresh model sessions answered the same [eight questions](questions.txt).
Each model read each version twice, with the order reversed on the second
pair. Readers started at the feature registry. They could search or open
source lines, reuse earlier evidence and consult the guide when available.
The original was the specification at `6cc8819`. The pilot added the guide
and its entry points. Both groups used the same drafts and runner sources.

| Measure | Original | Pilot guide |
|---|---:|---:|
| Median time to mark evidence | 4.81 s | 5.95 s |
| Searches and reads | 73 | 85 |
| Characters returned | 118,549 | 145,502 |
| All predictions correct | 37/48 | 38/48 |
| Explanation accepted by both judges | 40/48 | 40/48 |
| Both prediction and explanation correct | 35/48 | 34/48 |
| Both correct on security questions 1–7 | 31/42 | 30/42 |

| Reader | Original median | Guide median | Original fully correct | Guide fully correct |
|---|---:|---:|---:|---:|
| GPT-6 Luna | 3.17 s | 6.33 s | 3/16 | 2/16 |
| GPT-6.2 Sol | 5.96 s | 5.95 s | 16/16 | 16/16 |
| GPT-6.3 Astra | 5.85 s | 5.74 s | 16/16 | 16/16 |

Sol and Astra reached the maximum score on both versions. A harder task
would be needed to measure an improvement for those readers. Luna made
some fast mistakes. Counting only fully correct responses changes the
medians to 5.84 s and 5.75 s, respectively. This comparison excludes
different answers in each group, so it cannot establish a speed gain.

**The answer format affected the scores.** On 11 occasions Luna gave an
explanation both judges accepted but entered at least one conflicting
yes/no prediction. Five occurred with the original and six with the guide.
For a future run, ask for one labeled decision at a time. Preserve the
original scores here.

**The judges agreed on 94 of 96 explanations.** [Sol](pilot/judge-a.json)
and [Astra](pilot/judge-b.json) independently graded shuffled packets with
the same [rubric](rubric.txt). They saw no model names, version labels,
timings or prediction codes. In the [response table](pilot/responses.csv),
Sol accepted IDs 19 and 61. Astra wanted an explicit explanation of invalid
braces and of path segment boundaries, respectively. Accepting either
judge's approval would tie the combined score at 35/48 for both versions.

## One rule revised and retested

The shared-property question accounted for 10 of the 12 extra searches
and reads. Readers sometimes applied the scope to a concrete instance
instead of the path that declares the shared property. The
[earlier row](pilot/shared-row.txt) named the declaration but did not show
how to scope a wildcard. The [revised row](../write-scope.md#what-if-the-action-calls-something-else)
gives a concrete example and warns against widening the boundary.

Six new sessions, one per model and version, answered a
[different question](followup/questions.txt) about a shop total.
Both groups had the guide. Only the shared-property row changed.

| Measure | Earlier row | Revised row |
|---|---:|---:|
| Median time to mark evidence | 10.20 s | 5.23 s |
| Searches and reads | 19 | 8 |
| Characters returned | 42,400 | 24,913 |
| Fully correct | 3/3 | 3/3 |

Each model marked evidence sooner with the revised row. [All six answers](followup/responses.csv)
matched the key and both [Sol](followup/judge-a.json) and
[Astra](followup/judge-b.json) accepted the explanations. This is a
single-question result. The eight-scenario comparison used the earlier row.

## Targeted edits

Three models each read two versions in separate sessions. Both versions
included the guide with its revised shared-property row. Only the feature
registry, pantry permissions example and HTTP checklist changed. The
[five new questions](decisions/questions.txt) each asked for one decision
and an explanation. [Sol](decisions/judge-a.json) and [Astra](decisions/judge-b.json)
agreed on all 30 [responses](decisions/responses.csv).

| Measure | Before | After |
|---|---:|---:|
| Fully correct | 13/15 | 14/15 |
| Median time to mark evidence | 5.63 s | 5.96 s |
| Searches and reads | 26 | 27 |
| Characters returned | 66,460 | 40,755 |

Putting the missing-token behavior in the registry entry let all three
readers answer the first question without opening another source. Previously
one advised sending an action that depended on an unenforced limit. Median
lookup time on that question fell from 5.96 s to 2.11 s. On the read-only
object question, all answers were correct and searches rose from six to nine.
Less text returned did not guarantee a faster lookup.

**One owner check still caused confusion.** A reader treated the author of
the outer action as the owner of the nested verb. The final registry entry
now compares each owner-run verb’s owner with the original caller. A separate
test varied only that sentence group. Six fresh readers answered
[two questions](owners/questions.txt), swapping which person owned the child.
All [six answers per version](owners/responses.csv) passed both the
[Sol](owners/judge-a.json) and [Astra](owners/judge-b.json) reviews.
Searches and reads fell from four to two. Median times were nearly equal
at 2.40 s and 2.38 s. This small check does not establish a comprehension
gain or replace the five-question comparison.

## Limits

The sessions measure model lookup behavior through a text interface.
Timing includes inference and tool latency. A reader can mark an irrelevant
line quickly. Answers within a session share context, and the sample is
small. These results do not establish human comprehension, implementation
effort, runtime performance or a reduction in overall protocol complexity.
Reserve the [human review](../write-scope-review.md) for the end. Keep its
questions and answer key out of model sessions.
