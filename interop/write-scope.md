# Limit what one call can write

You can update two food pantries. A volunteer wrote an action to count stock
at one of them. How do you keep that action from changing the other pantry
when it runs with your permissions?

**Check support before you call.** Read `GET $BASE/.well-known/restact` with
the caller’s credential. Include any mount prefix in `$BASE`. Look for
`invocation-write-scope` in `service.features`. If you need that limit and
discovery fails or the token is missing, stop. A server without the token
ignores the header.

## Send the narrowest scope you need

Suppose the first pantry is at `ws/1` and the second at `ws/10`. Both use the
[`recount` action](../concepts.md#record-a-delivery). Send the first pantry’s
path in double quotes, without the base URL or `/act/`.

```http
POST $BASE/act/ws/1:recount
Authorization: Bearer $TOKEN
Content-Type: application/json
Restact-Write-Scope: "ws/1"

{"name":"Beans","count":10}
```

The scope covers `ws/1` and descendants like `ws/1/a`. It excludes `ws/10`
because a prefix has to match whole path segments.
The action still needs permission to write each target.

Send `"ws/1"` without a leading slash. Under the
[core rules for write scope](../draft-byrd-restact-protocol-00.md#invocation-write-scope-optional-feature-invocation-write-scope-write-scope),
a server also accepts `"/ws/1"` and echoes it as `"ws/1"`. Older servers
may reject that form.

If you’re following the original pantry example, keep `POST $BASE/act/pantry:recount`
and add `Restact-Write-Scope: "pantry"` after checking support.

For several paths, send up to 16 quoted prefixes separated by commas. To
forbid all writes as you, send the unquoted token `none`. The quoted string
`"none"` names a path.

**Reads stay unchanged.** The action could still read stock from `ws/10`
and copy it into `ws/1` if its capabilities and your permissions allow both.
Check who can read the destination.

## Check the response

Look for `Restact-Write-Scope: "ws/1"` on the response. The server echoes
the scope it applied. If the echo is missing, treat the call as potentially
unbounded. Don’t retry it blindly. A replay with an idempotency key carries
the scope of the original call.

| What happened? | What to expect on a server that supports write scope |
|---|---|
| The scope is malformed or sent on a verb property such as `/code`. | `400 invalid-input`. Nothing runs and no scope is echoed. |
| You send a direct `PUT` to `ws/10` with scope `"ws/1"`. | `403 forbidden` with the echo, whether or not the target exists. |
| The action tries to write to `ws/10`. | The write fails with `forbidden`. The action can handle the error, so its HTTP response can still be a success. |

## What if the action calls something else?

The scope follows the caller through nested calls and asynchronous work started by the
request. A verb set to run as its owner stays within scope if you own it.
If someone else owns it, the server refuses to enter that verb.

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
