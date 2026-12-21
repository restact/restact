# Write scope interoperability results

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
