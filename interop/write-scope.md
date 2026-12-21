# Limit what one call can write

Priya counts ten cans of beans at the north branch. She can update
both branches. How can her client make sure this call to
[`recount`](../concepts.md#record-a-delivery) can’t change south’s stock
with her permissions?

**Check support before you call.** Read `GET $BASE/.well-known/restact` with
the caller’s credential. Include any mount prefix in `$BASE`. Look for
`invocation-write-scope` in `service.features`. If you need that limit and
discovery fails or the token is missing, stop. A server without the token
ignores the header.

## Send the narrowest scope you need

Both branches [share one action](../concepts.md#how-does-a-verb-find-its-object)
defined at `pantry`. Send the path of the inventory Priya wants to
change, in double quotes. A scope of `"pantry"` would cover both branches.

```http
POST $BASE/act/pantry/north:recount
Authorization: Bearer $TOKEN
Content-Type: application/json
Restact-Write-Scope: "pantry/north"

{"name":"Beans","count":10}
```

The scope includes `pantry/north` and descendants like `pantry/north/shelf`.
It excludes `pantry/south` and `pantry/northeast`. A prefix matches whole
path segments. For the same reason, `"ws/1"` excludes `ws/10`.

If someone [edits the action to write to south](write-scope-review.md#what-if-someone-edits-the-action),
the server blocks that write. Priya can still update south in a separate
request. The usual permissions apply to every write.

**Reads stay unchanged.** The action could still read south’s stock and
copy it into north if its capabilities and Priya’s permissions allow
both. Check who can read the destination.

For the [single pantry](../concepts.md#record-a-delivery), use `POST $BASE/act/pantry:recount`
with `Restact-Write-Scope: "pantry"` after checking support.

<details>
<summary>How to write other scopes</summary>

Use paths without the base URL or `/act/`. Under the
[core rules](../draft-byrd-restact-protocol-00.md#invocation-write-scope-optional-feature-invocation-write-scope-write-scope),
a server also accepts `"/ws/1"` and echoes it as `"ws/1"`.
For several paths, send up to 16 quoted prefixes separated by commas.
To forbid all writes as you, send the unquoted token `none`. The
quoted string `"none"` names a path.

</details>

## Check the response

Look for `Restact-Write-Scope: "pantry/north"` on the response. The server echoes
the scope it applied. If the echo is missing, treat the call as potentially
unbounded. Don’t retry it blindly. A replay with an idempotency key carries
the scope of the original call.

| What happened? | What to expect on a server that supports write scope |
|---|---|
| The scope is malformed or sent on a verb property such as `/code`. | `400 invalid-input`. Nothing runs and no scope is echoed. |
| Priya sends a direct `PUT` to `pantry/south` with scope `"pantry/north"`. | `403 forbidden` with the echo, whether or not the target exists. |
| The action tries to write to `pantry/south` with the same scope. | The write fails with `forbidden`. The action can handle the error, so its HTTP response can still be a success. |

## What if the action calls something else?

The scope follows Priya through nested calls and asynchronous work the
request starts. For each verb with `runsAs: "owner"`, compare its owner
with Priya. If she owns it, the scope still applies. If Luis owns it,
the server refuses to enter it, even if it’s a function or would write
only inside north. The same check applies to the first verb she calls.

| Operation | Which limit applies? |
|---|---|
| [Write a shared property](../draft-byrd-restact-objects-00.md#object-data-access-object-data) | Check the declaration path. For `shelves/{id}`, the narrowest scope is `"shelves"`. It covers every shelf. `"shelves/3"` misses the declaration and braces are invalid in a scope. Stop if that boundary is too broad. |
| [Publish an event](../draft-byrd-restact-events-00.md#publishing-events-event-publish) | The topic must be in scope. A refused event is neither retained nor delivered. |
| [Call a model or send a webhook](../draft-byrd-restact-connectors-00.md#model-completion-optional-feature-llm-connector-llm) | You must own the connector. The usual permissions and budgets still apply. |
| [Invoke a verb over MCP](../draft-byrd-restact-mcp-00.md#model-context-protocol-facet-optional-feature-mcp-facet-mcp-facet) | The client sets the header on the HTTP `POST` carrying `call_function` or `call_action`. Other tools reject the header with a tool error carrying a `400` problem. |

A [lifecycle hook](../draft-byrd-restact-events-00.md#events-triggers-and-scheduling-events)
triggered by a write runs separately under its registrant’s authority. Your
scope ends at that boundary.

## Check an implementation

The [write scope checks](https://github.com/restact/restactd/blob/main/conformance/src/write_scope.rs)
use IDs starting with `OPT/WSCOPE-`. Look at the reason for each skip.
For example, `OPT/WSCOPE-PUBLISH` needs `event-subscriptions`, and
`OPT/WSCOPE-PATCH` needs both `active-properties` and `bare-path-accessor-dispatch`.
A server can enforce write scope and still skip either check. See the
[results from both servers](write-scope-review.md) for examples.

<details>
<summary>Summarize a saved run</summary>

Keep the [runner’s original JSON output](https://github.com/restact/restactd/blob/main/conformance/README.md#output)
and exit status. From the repository root, run the optional
[summary filter](write-scope.jq) on the saved file.

```sh
jq -sc -f interop/write-scope.jq results.jsonl
```

The summary counts passes, failures, warnings and skips separately.
Only passes without notes go into `folded`, which lists their IDs.
The filter flags duplicate IDs and shows all other rows in full.
Four zero counts mean there were no write scope results.

To see the original write scope rows, run
`jq -c 'select(.id | startswith("OPT/WSCOPE-"))' results.jsonl`.

</details>
