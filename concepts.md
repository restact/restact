# How REST:ACT works

In early online worlds like LambdaMOO, you could build a room and give its door a
`knock` verb. The next person to visit could knock. You could even change what
happened when they did.

REST:ACT brings that idea to websites. On a site that allows it, you can add a
little program to something you use and give other people a way to run it. The
program lives with the site, so it’s still there when you close your laptop or
end a chat with the agent that helped you write it.

This guide follows the [food pantry example](README.md#try-it). You can read it
without running a server. If you have the example open, keep the terminal where
you set `BASE` and [record a delivery](#record-a-delivery).

[Permissions](#whose-permissions-count) · [Discovery](#what-does-this-server-support) · [Writing verbs](#what-runs-on-the-server) · [Specification index](README.md#specification-documents)

## One inventory, two kinds of change

The pantry keeps its stock at `/act/pantry`. That’s an **object**, a resource with a
path. Its `stock` property holds an array of items. The volunteer who created the
donation list attached a **verb** called `needed` to that object.

| Request | What happens |
|---|---|
| `GET /act/pantry` | Read the inventory. |
| `GET /act/pantry:needed` | Run the program that makes the donation list. |
| `GET /act/pantry:needed/code` | Read the program itself, if the site allows it. |
| `PUT /act/pantry:needed/code` | Replace the program. |
| `POST /act/pantry:recount` | Run an action to save a new count, once we add it below. |

The colon separates the object from the verb. The part after the next slash
names a property of the verb. That’s why the volunteer can change how the
pantry calculates shortages without touching anyone’s inventory data.

The distinction works the other way too. A delivery changes the inventory.
The program that makes the list can stay exactly as it is.

## Record a delivery

Two cans of beans just came in. There are now ten on the shelf. We’ll give the
volunteer who counts stock an **action** called `recount`. It accepts the item
name and the new total, checks both and saves the revised stock.

Run this on the local [README server](README.md#try-it) after adding `needed`
and updating it to show quantities. As before, keep this unauthenticated server
on your machine.

```sh
curl -sS "$BASE/act/modules?verb=pantry:recount&kind=action&lang=text/javascript&produces=application/json" \
  -H 'Content-Type: text/javascript' \
  --data 'function invoke(input) {
    const { name, count } = JSON.parse(input)
    const stock = obj.get("stock")
    const item = stock.find(row => row.name === name)
    if (!item || !Number.isSafeInteger(count) || count < 0) {
      throw new Error("Choose a stocked item and a nonnegative whole number")
    }
    item.have = count
    obj.set("stock", stock)
    return item
  }'
```

Send the new total in the body of a `POST`.

```sh
curl -sS "$BASE/act/pantry:recount" -H 'Content-Type: application/json' \
  --data '{"name":"Beans","count":10}'
```

```json
{"name":"Beans","have":10,"target":10}
```

Open the link from Friday’s message again.

```sh
curl -sS "$BASE/act/pantry:needed"
```

```text
Tomatoes (4)
```

Try changing the count to `-1`. The action rejects it before saving anything.
Or count ten cans of tomatoes and check the list again. It should say
`All stocked up`.

If you can edit the pantry page, you can add the link with one line of HTML.
This example assumes REST:ACT runs at the root of the same site.

```html
<a href="/act/pantry:needed">What should I bring?</a>
```

Installing a verb gives it a URL. The site chooses how to show it. A page can
fetch the answer, a form can submit a recount, and a client that supports
[presentation verbs](presentation-verbs.md) can display a view the volunteer designs.

### Why use two verbs?

People open links by accident. Browsers and preview tools can fetch them before
anyone clicks. That’s why **functions** use `GET` and the server blocks observable
changes all the way through the call. A function can’t save a count, publish an
event or call an action. It can take input in the URL, as in
`GET /act/shelf:fits?input=5` in the [game club example](https://github.com/restact/restact-js#try-it).

**Actions** use `POST` and take input in the request body. Calling one can change
things. Check what an action does before running it, especially when an agent
found it through a description written by someone else.

### What if two volunteers count at once?

The example reads and rewrites the whole `stock` array. Two volunteers working
from the same old list could overwrite each other’s changes. A busy pantry
could give each item its own object and check the server’s **consistency** level
before relying on a read followed by a write.

| `service.consistency` | What a client can count on |
|---|---|
| `eventual` | A read may still see an older value after a write. |
| `conditional` | Single-object writes are visible immediately. Clients can send an `ETag` back in `If-Match` to detect stale edits. |
| `atomic-invocation` | A single invocation’s changes commit together or all roll back. |
| `transactional` | A call and the verbs it calls on the same server form one serializable transaction. |

All-or-nothing writes alone don’t prevent two writers from using the same old
count. For a direct write to one object, look for `atomic-conditional` or the
`transactional` level to make the check and the write one atomic step.
An action such as `recount` can’t take an `If-Match` header. Its code can use
a compare-and-swap operation if the host offers `object-cas`. See “Consistency” in the
[core draft](draft-byrd-restact-protocol-00.md).

## Whose permissions count?

The local demo treats everyone as the same anonymous visitor. On a shared site
with sign-in, the server knows who made each request. That identity is called a
**principal**. It can come from the site’s existing sign-in or a bearer token.

Suppose Luis owns the inventory and Priya helps count cans. A neighbor wants
to see the list. The pantry might arrange access like this.

| Person | Read stock and run `needed` | Run `recount` and write stock | Change the code |
|---|---|---|---|
| Neighbor | Yes | No | No |
| Priya | Yes | Yes | No |
| Luis | Yes | Yes | Yes |

These are choices for this example. The server checks three things when a verb
uses data.

1. **Who called it?** By default the verb acts as that person. If Priya calls
   Luis’s action, the server checks Priya’s access to the stock.
2. **What can the code use?** The host grants the verb specific operations,
   called capabilities. A verb without object access can’t read stock, even
   when Luis runs it.
3. **What does the target allow?** The pantry’s policy controls who can read
   and write its data. A verb also has its own policy for execution, code
   changes and other operations.

Giving the neighbor permission to run `needed` doesn’t let the function read
private stock on their behalf. In this example the stock is readable. Keep
private information, such as donor addresses, in a separately protected object
or property. Hiding a field in a view or a custom getter leaves other ways to
read the underlying data.

For a live example, try [one verb, two callers in restactd](https://github.com/restact/restactd/blob/main/docs/guides/caller-walkthrough.md)
or [two callers in restact-js](https://github.com/restact/restact-js/tree/main/examples/two-principal-node).

### Sharing a verb and sharing authority

A site can check `owner`, `public`, a user such as `sub:priya`, or a role, group,
scope or claim in a policy. On a host advertising `verb-private-default`, a new
verb starts out private to its owner unless the deployment opens it up.
Check the execution policy before sending a link to someone else.

For ordinary calls the server checks the real caller’s permissions even when
the code came from someone else. This matters in both directions. An action you
run could use **your** write access. Check its source and capabilities. On a host
advertising `invocation-write-scope`, you can restrict the paths one call can
write or send `Restact-Write-Scope: none` to forbid writes.

Some hosts let an owner explicitly lend their authority to a verb. Look for
`runsAs: "owner"` in its descriptor. The server still checks who may run the
verb and charges the caller for the work. The code uses the owner’s subject
without the owner’s roles, groups, scopes or claims. Review who may call such
a verb, what input it accepts and what it can reveal or change.

A scheduled job or event handler has no person making the request. It runs with
the limited authority of whoever registered it. For example, a low-stock alert
can run as the coordinator who set it up, even when Priya’s count triggered it.
See [Events](draft-byrd-restact-events-00.md) for hooks, subscriptions and schedules.

### What an agent needs

An agent can help without signing in at all. Give it sample rows and ask it to
draft a function. You can inspect and upload the code yourself. If you want it
to work on the site directly, start by letting it look for an existing verb.
Give it permission to publish code only where you want it to make changes.

- A client using HTTP can read discovery, call a verb and, where supported,
  deploy one. The [interoperability guide](interop/README.md) shows the requests.
- The optional [MCP endpoint](draft-byrd-restact-mcp-00.md) lets an agent list
  and call verbs and read objects. Calling an action can still change data.
  The separate [`restact mcp` bridge](https://github.com/restact/restactd/blob/main/cli/docs/mcp/README.md)
  also offers deployment tools.
- [Delegation](draft-byrd-restact-delegation-00.md) lets a site issue limited
  credentials. See [how to give an agent a revocable grant](https://github.com/restact/restactd/blob/main/docs/guides/ai-agents.md#limit-what-an-agent-can-change).

## What does this server support?

A REST:ACT client starts with the site’s **base URL**. Keep any path prefix.
For `https://shop.example/restact`, discovery lives at
`https://shop.example/restact/.well-known/restact`. On the local server, try
these requests.

```sh
curl -sS "$BASE/.well-known/restact"
curl -sS -i -X OPTIONS "$BASE/act/pantry:needed/code"
```

The API root `/act` goes between the base URL and an object, verb or verb
property. For example, the route `pantry:needed` on the shop would be
`https://shop.example/restact/act/pantry:needed`. Discovery, `/mcp` and
`/operations` sit directly under the base URL.

Discovery is a JSON document. Its `verbs` array lists the verbs visible to this
caller. Look for `route: "pantry:needed"` and `verb.kind: "function"`. A client
can also look for descriptions and input and output schemas on servers with
`verb-schemas`. The verb still needs to check its input.

Under `service`, look for the following fields.

| Field | What to check |
|---|---|
| `features` | Which [feature tokens](registries/feature-tokens.md) does the server advertise? |
| `acceptedSourceLanguages` | Can I upload `text/javascript` here? |
| `objectBinding` | Do I have to create the object first? |
| `consistency` | Which guarantees apply to writes? |
| `defaultCapabilities` | What operations and limits apply by default? |

Every server supports calling verbs, discovery, `OPTIONS`, permission checks,
limits and a common error format. Uploads and data storage are optional. The
pantry uses `data-plane` and `typed-values` to store the stock array. The list
needs `object-data-read` and the recount needs `object-data-access`. Check
[JavaScript upload support](interop/README.md#before-uploading-javascript)
before publishing either verb. The server checks your permissions separately.

The second request asks about the verb’s `code` property. Read the `Allow` header
to see which methods the server supports there. Ask separately about `policy`,
`meta` or another [verb property](registries/verb-property-names.md). A server
can offer some of these and return `404` for the rest. For a property that
supports `GET`, the [core draft](draft-byrd-restact-protocol-00.md) also
requires `HEAD`.

## How does a verb find its object?

Suppose the pantry opens a second branch. Each branch has its own stock.
You can give both branches the same rule by defining `needed` on `pantry`.

```http
GET /act/pantry/north:needed
GET /act/pantry/south:needed
```

For the first request, the server looks for `needed` on `pantry/north`, then
`pantry`, then the root. It runs the closest definition it finds. Even if the
code lives on `pantry`, `obj.get("stock")` reads the **north branch’s** stock.
The south branch can override the rule without changing the north branch.

A route pattern like `pantry/{id}:needed` matches any single branch name. At
the same depth a literal beats a wildcard at the first differing segment from
the left. Deployment order doesn’t matter. Reading `/code` follows the same
lookup. Writing `/code` targets the exact path or pattern in the request.

### Does the object have to exist?

With **strict binding**, create the object first. To define a verb there you
need to own the object and have write permission. For a route pattern, the
server checks the concrete path before the first wildcard. Deleting the object
also removes the verbs tied to it. A shared site can give each user an object
they own, such as their own collection, to customize.

With **implicit binding**, the verb can exist independently of stored data.
This is the mode when discovery omits `objectBinding`. On an authenticated
server, defining a site-wide verb such as `:ping` requires an operator in either
mode. See “Object Binding” in [Objects and Data](draft-byrd-restact-objects-00.md).

### Can a site change an existing page?

A page that already reads an object can use an **accessor**. On a server with
accessor dispatch enabled, a plain `GET /act/pantry` can run a reserved `:get`
function to compute a response. An `:update` action can validate a `PUT`.
Check the object’s policy separately to protect the stored values.

For a different layout, a [presentation verb](presentation-verbs.md) can return
a page, list or form that a compatible client knows how to draw. Someone who
wants a compact list on their phone can add a view alongside the original one.

## What runs on the server?

Uploaded code runs as a WebAssembly component. You can supply a component
directly (`application/wasm`) or use a [source language](registries/source-languages.md)
the server accepts. A server can compile source to a component or run an
interpreter inside one. A server that accepts JavaScript calls
`function invoke(input)` with text and provides methods such as `obj.get` and
`obj.set`. The [guest contract for JavaScript](registries/source-language-javascript.md)
gives the entry points, the return values and every method. [Python](registries/source-language-python.md)
has a contract too, for a subset of the language that each server defines. See also
the [Rust SDK](https://github.com/restact/restactd/tree/main/sdk/rust).

A component declares its host interfaces in WebAssembly Interface Types (WIT).
The server checks the imports and refuses a disallowed one. For scripts using a
shared interpreter, the host records and enforces the grants for each script.
The [capability registry](registries/capability-interfaces.md) lists the interfaces.

For a new verb, the draft grants the declared `object` and `compose` capabilities
unless the deployment denies them. That’s why the pantry can use `obj.get`
without an extra flag. Publishing events, calling a model or sending a webhook
requires an explicit grant such as `event=allow`. Replacing just the code keeps
the existing grants.

- **Object access** lets code read and, where allowed, write properties on the
  current object or another path. A single property can hold an array or nested
  JSON object. Access rules apply to the property as a whole.
- **Identity** lets code learn about the caller. By default a signed-in caller
  has an opaque identifier specific to the verb’s owner. Two owners see different
  identifiers for the same person. The operator controls disclosure of a real
  subject or additional claims.
- **Connectors** let a verb ask the host to perform a specific outside operation,
  such as calling a model. Uploaded code has no direct network or filesystem access.
  See [Connectors](draft-byrd-restact-connectors-00.md).

### When one verb calls another

With `composition`, a weekly report could call `pantry:needed`. The report has to
declare that call in advance. A function can call only functions. An action can
also call actions it declared. Each call has its own grants and normally can’t
gain permissions along the way.

Calls on one server share a deadline and, when the server advertises a compute
budget, draw from that budget. A server can instead bound sequential calls with
individual step limits under the shared deadline. It limits depth and the number
of calls each verb can make and detects cycles. A call to a different server
starts a fresh budget, so these checks can’t catch a loop across servers.

Hosts limit elapsed time and memory for uploaded code. Trusted verbs built into
the server also have a deadline but can run outside the sandbox. Isolation still
depends on the host and runtime. See the [reference server’s security model](https://github.com/restact/restactd/blob/main/docs/architecture/security-model.md)
before accepting uploads.

## When a request fails

Add `-i` to curl to see the status and headers. REST:ACT errors use HTTP Problem
Details (`application/problem+json`). Look for `restact_code` and `detail`.
For the pantry example, start here.

| What you see | What to check |
|---|---|
| Connection refused | Wait for the server to start and check `BASE` in the terminal running curl. |
| `401` or `403` | Check the credential, the verb’s policy and access to the object. A write from a function also gets `403`. |
| `404` | Check the path and whether this caller can read the object. Restarting an in-memory server clears it. |
| `405` | Use `GET` for `needed` and `POST` for `recount`. |
| `409 object-binding` | Create the pantry before adding the verb on a strict server. |
| `415` on upload | Check for `text/javascript` in discovery and send the right content type. |
| `422` on recount | Check the item name, capitalization and count. |
| `429`, `504` or `507` | Check for a quota or compute limit, an expired deadline or a memory limit, respectively. |
| `508` | Check for a call cycle, too many nested calls or too many calls from one verb. |

After an interrupted action, check what changed before retrying. Servers with
`idempotency-key` can recognize retries by the same authenticated caller with
the same key and route during their retention window. For a long-running
operation a server with `async-operations` can return `202 Accepted` and a
`Location` to poll.

## Further reading

The [core draft and extensions](README.md#specification-documents) define the
requirements. The [registries](registries/README.md) connect the names you see
on a server to those requirements. For design history, see the
[decision records](https://github.com/restact/restactd/tree/main/spec/decisions),
including [the LambdaMOO influence](https://github.com/restact/restactd/blob/main/spec/decisions/0005-objects-verbs-inheritance.md).
To see which requests work on both servers, read the [interoperability results](interop/results.md).
