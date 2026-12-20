# Review the write scope guide

**Faster navigation along with improved comprehension** is the goal.
This sheet is for the facilitator. Give readers one question at a time.
Keep the other set, the answer key and the results below out of view.
The [model evaluation](evaluation/results.md) used separate questions.

## Run two rounds

Start each question at the `invocation-write-scope` entry in the
[original registry](https://github.com/restact/restact/blob/6cc8819107a510ae1a059a3744e9c56c2afd745d/registries/feature-tokens.md)
or the [registry with the guide](../registries/feature-tokens.md). Use the
same viewer, search tools and time limit in both rounds. Preload the pages.
Rotate through these assignments to balance practice and question difficulty.

| Reader | First round | Second round |
|---|---|---|
| 1 | Original A | Guide B |
| 2 | Guide B | Original A |
| 3 | Original B | Guide A |
| 4 | Guide A | Original B |

Start timing when you reveal the question. Stop when the reader points to
the rule or check that settles it. The registry itself can count. If the
reader never finds it, record the time limit. Count distinct sections opened
after the starting entry. Then ask what happens and why. Record the answer
before giving any feedback. Wait until both rounds end to discuss answers.

Copy this row for each question. Use a reader number rather than a name.

| Reader | Round | Version | Set | Question | Seconds | Sections | Rule found or timeout | Prediction and reason | Correct (0/1) |
|---|---|---|---|---|---|---|---|---|---|
| | | | | | | | | | |

## Questions

Assume the server advertises write scope unless stated otherwise. The caller
and action have the permissions and capabilities they need. Judge each
attempted operation independently.

| Question | Set A | Set B |
|---|---|---|
| Can the client rely on the limit? | Discovery omits `invocation-write-scope`. Is it safe to send an action that requires a scope with the header set to `none`? | The client requires a write limit but discovery failed. Can it send the action and check the echo afterwards? |
| Which operations can succeed? | With scope `"team/4"`, an action reads `team/42`. It tries to write `team/4/log` and `team/42`. | With scope `"box/a"`, an action reads `box/ab/item`. It tries to write `box/ab/item` and `box/a/log`. |
| Can the child run? | Alice calls an action with scope `"inbox"`. It calls Bob’s `runs_as=owner` verb to write `inbox/a`. | Bob calls Alice’s action with scope `"outbox"`. It runs as the caller and calls Bob’s `runs_as=owner` verb to write `outbox/b`. |
| What does the skip establish? | `OPT/WSCOPE-PUBLISH` skipped because `event-subscriptions` was absent. Did write scope fail? | `OPT/WSCOPE-PATCH` skipped because `active-properties` was absent. Did write scope fail? |

<details>
<summary>Facilitator’s answer key and scoring</summary>

1. Stop before sending. An unsupported server ignores the header. Checking
   after execution comes too late to prevent a write.
2. The scope allows the read and the write to the log. It blocks the
   other write because the prefix ends in the middle of a path segment.
3. In A the server refuses to enter Bob’s verb because Bob is not the
   caller. In B Bob is the caller, so his verb can run and the scope still
   applies. Both targets are inside the scope.
4. The check needed another feature. The skip establishes neither success
   nor failure of write scope.

Give one point only when both the prediction and explanation are correct.
Include every question in the denominator, including timeouts. Calculate
the median lookup time and the percentage of correct explanations for each
version across the same readers. Report the number of sections opened to
help identify detours.

| Measure | Original | Guide | Required to expand |
|---|---|---|---|
| Median lookup time in seconds | | | Lower |
| Correct explanations across all four questions | | | Higher |
| Correct security answers (questions 1–3) | | | 100% with the guide |

A tie, even at 100%, leaves the comprehension gain unproven. If either
measure stalls or any security answer is wrong, revise the guide and
retest. Confirm that every conformance result survives expansion before
adding another feature.

</details>

## Check the saved results

Run the [summary and expansion commands](write-scope.md#check-an-implementation)
on the same file. Compare each expanded ID, outcome and detail with the
original. Check that skips, warnings, failures and passes with notes stay
visible, including when an ID repeats. Never substitute the filter’s exit
code for the runner’s.

The [archived JavaScript run](https://github.com/restact/restact-js/blob/35402d05be6821603360e615b9f6619f0ac2cd5d/packages/hono/test/conformance/pinned-run.txt)
had 25 write scope passes and five skips. Check the runner revision as well
as the IDs. The same check can exercise different inputs in different versions.

On December 19, 2026, the guide’s `/act/ws/1:recount` request succeeded on
both local hosts. The stock at `ws/1` changed from 8 to 10 and `ws/10`
stayed at 8. The following counts cover only the 30 `OPT/WSCOPE-` checks
with the [runner that accepts one leading slash](https://github.com/restact/restactd/blob/be8ec7c407b109f389b5cf97cf1e035f2c0cef62/conformance/src/write_scope.rs).
Both hosts used temporary in-memory stores and authenticated requests.
The JavaScript host used the Hono conformance harness’s default core
configuration. To repeat the selection on a disposable test host, set up
the [tokens and fixtures](https://github.com/restact/restactd/blob/be8ec7c407b109f389b5cf97cf1e035f2c0cef62/conformance/README.md)
first. The checks write objects and deploy verbs.

```sh
RESTACT_CONFORMANCE_ONLY=OPT/WSCOPE- \
RESTACT_CONFORMANCE_NO_SETUP=1 \
RESTACT_CONFORMANCE_REQUIRE_FEATURES=invocation-write-scope \
restact-conformance --profile core --format json > results.jsonl
```

| Local host | Pass | Fail | Warn | Skip | Runner exit |
|---|---:|---:|---:|---:|---:|
| restactd debug build from the leading-slash worktree (`be8ec7c40`) | 30 | 0 | 0 | 0 | 0 |
| restact-js [`/act` branch](https://github.com/restact/restact-js/tree/9444103d075c748a8b3b4a41fe344aa85d603411) | 24 | 1 | 0 | 5 | 1 |
| Temporary copy of that branch with the [writeScope.ts change](https://github.com/restact/restact-js/commit/8322c47776bec3da5cb06e9d6635d1f599dd511e) applied | 25 | 0 | 0 | 5 | 0 |

The JavaScript branch returned `400` for a prefix with a leading slash in
`OPT/WSCOPE-ECHO`. The temporary copy accepted the prefix and echoed it
without the slash. Both skipped two binary writes, a shared property,
event publication and a patch through an accessor. Only the temporary
copy included both changes.
