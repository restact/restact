# How REST:ACT works

The [pantry’s shopping list](README.md#try-it) has one link,
`/act/pantry:needed`. Open it and the site runs `needed`, a **verb**,
on `pantry`, the **object** that holds the inventory.

## One inventory, two kinds of change

A delivery changes the count on the shelf. A request to show how many
cans are missing calls for a change to the rule. Each has its own address.

| What to change | Where to read and save it | What stays the same |
|---|---|---|
| The count | `/act/pantry` | The rule that makes the list. |
| [The rule](README.md#change-the-rule-keep-the-link) | `/act/pantry:needed/code` | The stock, the link and who can use it. |

With permission, read either one with `GET`, edit it and send it back with
`PUT`. Then open `/act/pantry:needed` again to see the result.

**Want someone else to use it?** [Edit the verb’s policy](#sharing-a-verb-and-sharing-authority).
You can leave the stock and the program alone.

**Want to add a new feature?** [Upload a verb](README.md#give-the-list-a-url)
and choose whether it runs on `GET` or `POST`. Giving [one branch its own
rule](#which-branches-will-see-my-edit) creates a new definition there.

If you’re running the local example, [record a delivery](#record-a-delivery).
On a shared site, check [permissions](#whose-permissions-count),
[server support](#what-does-this-server-support) and [concurrent edits](#what-if-two-volunteers-count-at-once).

## Record a delivery

Two cans of beans just came in. There are now ten on the shelf. To save
volunteers from editing the whole inventory each time, give the pantry
another verb. This one is an **action** called `recount`. It accepts the
item name and the new total, checks both and saves the revised stock.

After [adding quantities](README.md#change-the-rule-keep-the-link), continue in
the terminal where you set `BASE`. Keep this unauthenticated demo on your machine.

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

Open the original shopping list again.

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

## Whose permissions count?

The local demo treats everyone as the same anonymous visitor. On a shared site
with sign-in, the server knows who made each request. That identity is called a
**principal**. It can come from the site’s existing sign-in or a bearer token.

Suppose Luis owns the inventory and Priya helps count cans. Their neighbor
Bob wants to use the list. Here’s who can work with the inventory.

| Person | Read stock | Run `recount` and write stock | Change the code |
|---|---|---|---|
| Bob | Yes | No | No |
| Priya | Yes | Yes | No |
| Luis | Yes | Yes | Yes |

When Bob opens the link, the server checks [three permissions](draft-byrd-restact-protocol-00.md#authorization-and-identity-authz).

1. **Can Bob run the list?** The verb’s policy decides who can run `needed`.
2. **Can the program read data?** The server has to grant the verb that
   capability, even when Luis runs it.
3. **Can Bob read this inventory?** By default the program acts as Bob.
   If the pantry makes its stock private, the same link can still run
   without being able to show him the stock.

Protect donor addresses separately. Leaving them off the list still lets
anyone with access to the underlying inventory read them there.

For a live example, try [one verb, two callers in restactd](https://github.com/restact/restactd/blob/main/docs/guides/caller-walkthrough.md)
or [two callers in restact-js](https://github.com/restact/restact-js/tree/main/examples/two-principal-node).

### Sharing a verb and sharing authority

Luis checks `GET /act/pantry:needed/policy` and finds that only he can
run the list, read its code or edit it. Bob can already read the inventory.

To let Bob run the list too, Luis sends this [policy update](draft-byrd-restact-protocol-00.md#the-simple-moo-style-profile-simple-profile)
with his credential.

```http
PUT /act/pantry:needed/policy
Content-Type: application/json

{"execute":["owner","sub:bob"]}
```

This replaces the entire `execute` list. It leaves `read` and `write` alone.
Bob can open the link and see each improvement Luis makes. He still can’t
read or edit the code. To go back to owner-only use, Luis saves
`{"execute":"owner"}`.

[Check the audience before uploading](interop/README.md#before-uploading-javascript).
Some sites let everyone run a new verb and read its code from the start.
Policies can also name roles, groups, scopes or claims.

### Whose access does an action use?

Priya checks Luis’s `recount` code and capabilities because the action
normally uses **her** write access. If the host advertises
`invocation-write-scope`, she can [limit writes](interop/write-scope.md)
with `Restact-Write-Scope: "pantry"` or use `none` to block all writes on
her behalf. Reads stay unchanged.

Suppose Priya chooses `"pantry"`.

| What happens next? | Whose permissions apply? |
|---|---|
| The action calls another verb as the caller or starts asynchronous work. | Priya’s. The pantry limit follows the call. |
| A verb runs as its owner (`runsAs: "owner"` in the descriptor). | If Priya owns it, the limit still applies. If Luis owns it, the server refuses to run it, even for a write inside the pantry. |
| A stock change triggers a [low-stock hook](draft-byrd-restact-events-00.md#events-triggers-and-scheduling-events). | Like a scheduled job, the hook runs separately under its registrant’s limited authority. Priya’s scope ends at that boundary. |

If Priya sends no scope and Luis has opted into
[owner execution](draft-byrd-restact-protocol-00.md#execution-identity-exec-identity),
the verb uses Luis’s subject without his roles, groups, scopes or claims.
The server still checks Priya’s permission to run it and charges her by
default. Luis should check what callers can make his verb reveal or change.

### What an agent needs

An agent can help without signing in at all. Give it sample rows and ask it to
draft a function. You can inspect and upload the code yourself. If you want it
to work on the site directly, start by letting it look for an existing verb.
Give it permission to publish code only where you want it to make changes.

- A client using HTTP can read discovery, call a verb and, where supported,
  deploy one. The [interoperability guide](interop/README.md) shows the requests.
- The optional [MCP endpoint](draft-byrd-restact-mcp-00.md#model-context-protocol-facet-optional-feature-mcp-facet-mcp-facet)
  lets an agent list and call verbs and read objects. When write scope is
  supported, the client sets `Restact-Write-Scope` on the `POST` carrying
  `call_function` or `call_action`. The model can’t set it in tool arguments.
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

### What if two volunteers count at once?

Suppose you count beans while I count tomatoes. If we each save the whole
`stock` array, my save could undo your count. A busy pantry could give each
item its own object.

Before editing a shared resource, check [discovery](#what-does-this-server-support)
for the kind of edit you want to make.

- **Inventory.** Look for `conditional-requests` and check the server’s
  consistency level below.
- **Program.** Look for `verb-conditional-requests`. Use the tag from
  `/act/pantry:needed/code`. A tag on the shopping list describes the
  result, which can change even when the program stays the same.

When supported, keep the `ETag` from the `GET` and send it back in
`If-Match` on the `PUT`. A `412` means the version you edited is stale.
Read the latest version and reconcile the changes before saving again.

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

A route pattern like `pantry/{id}:needed` matches any single branch name. At
the same depth a literal beats a wildcard at the first differing segment from
the left. Deployment order doesn’t matter.

### Which branches will see my edit?

Reading `/code` finds the program the branch uses. Writing `/code` targets
the exact path or pattern you name. That distinction matters when the north
branch inherits its rule.

| What you want | Where to save |
|---|---|
| Change the rule for every branch that inherits it | Edit `/act/pantry:needed/code`. |
| Give the north branch its own rule | [Upload a function](README.md#give-the-list-a-url) with `verb=pantry/north:needed` and `kind=function`. |
| Revise that local rule later | Edit `/act/pantry/north:needed/code`. |

The first local save creates a definition. A bare `PUT` of inherited code
can create an action, breaking the branch’s `GET` link. Declare the
function explicitly. If someone else might have added a local rule, use
`If-None-Match: *` on the upload to avoid replacing it. Only rely on this
protection when the server advertises `verb-conditional-requests`.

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
| `405` | Check the verb’s current kind. `needed` is a function (`GET`) and `recount` an action (`POST`). |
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
on a server to those requirements. The [interoperability results](interop/results.md)
show which requests worked on both servers.

In early online worlds like LambdaMOO, you could give a door a `knock` verb
and change what happened when the next visitor knocked. Read [how that idea
shaped REST:ACT](https://github.com/restact/restactd/blob/main/spec/decisions/0005-objects-verbs-inheritance.md)
in the [decision records](https://github.com/restact/restactd/tree/main/spec/decisions).
