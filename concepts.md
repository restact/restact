# How REST:ACT works

A food pantry needs to update two things on its website. Volunteers
count the cans on the shelf. They also decide what the donation list
should show. REST:ACT gives them a way to change either one, with
the site’s permission, while donors keep using the same link.

[Try the examples](#try-it-on-the-local-pantry) ·
[Check permissions](#whose-permissions-count) ·
[Find the right program](#how-does-a-verb-find-its-object) ·
[Check server support](#what-does-this-server-support) ·
[Troubleshoot](#when-a-request-fails)

## One inventory, two kinds of change

The [donation list](README.md#try-it) is a small program called a
**verb**. The inventory it reads is an **object**. Both have addresses.

| What you want to do | Request |
|---|---|
| See what’s needed now | `GET /act/pantry:needed` |
| Change the count | Read `/act/pantry` with `GET` and save with `PUT` |
| Change how the list works | Read `/act/pantry:needed/code` with `GET` and save with `PUT` |

A colon selects a verb. A slash after its name selects a property of
that verb. Editing `/code` leaves the link, the stock and the audience
in place. To add another feature, [upload a new verb](README.md#give-the-list-a-url)
under a different name.

### Should this be a function or an action?

A browser may preview a link before anyone clicks. On an event site,
a preview can check for available seats. It shouldn’t book one.

A **function** runs
on `GET` and the server blocks writes throughout the call. An **action**
runs on `POST` and can make changes.

| At an event site | Request |
|---|---|
| Are there three seats left? | `GET /act/events/42:available?input=3` |
| Book a seat | `POST /act/events/42:join` |

A function takes input in the URL. An action takes input in the
request body. Check what an action does before calling it, especially
if you found it through someone else’s description.

## Whose permissions count?

If you forward a link, the site checks the person opening it.
By default, the program runs with **that person’s permissions**.
The server checks three things.

1. May the caller run the verb?
2. Has the server granted the verb the capability it needs?
3. May the caller read or change the data the verb touches?

The identity the server checks is the **principal**. It can come from
a site’s sign-in or a bearer token. Without authentication everyone
shares one anonymous identity. See the same verb called by two people
in [restactd](https://github.com/restact/restactd/blob/main/docs/guides/caller-walkthrough.md)
or [restact-js](https://github.com/restact/restact-js/tree/main/examples/two-principal-node).

### Sharing a verb and sharing authority

To change who can use a feature, edit its `/policy`. Suppose you own
a team report and already share it with Priya. You want to add Bob while
keeping the source private. Read `GET /act/team:report/policy` first.

```http
PUT /act/team:report/policy
Content-Type: application/json

{"execute":["owner","sub:priya","sub:bob"]}
```

**Keep Priya in the list.** In the [simple policy profile](draft-byrd-restact-protocol-00.md#the-simple-moo-style-profile-simple-profile),
each field you send replaces its whole list, including any roles,
groups, scopes or claims. Omitting `read` and `write` preserves who
can read and edit the code.

To remove Bob later, check the current policy again. If nothing else
changed, save `{"execute":["owner","sub:priya"]}`. Use the [version tag
from the policy](#what-if-two-volunteers-count-at-once) where supported.
Neither edit changes access to the underlying data.

### Who can see my first version?

Copying a program doesn’t copy its policy. On a site with sign-in,
[check the upload defaults](interop/README.md#before-uploading-javascript)
**before** sending private code.

| New verb | Who can run it? | Who can read its code? |
|---|---|---|
| With no `exec`, or `exec=owner` | Owner | Owner |
| With `exec=public` | Everyone | Owner |

Only the owner starts with permission to edit the code. `exec=owner`
restricts who can call the verb. The separate `runs_as=owner` option changes
[whose access it uses](draft-byrd-restact-protocol-00.md#execution-identity-exec-identity).

### Whose access does an action use?

If you can edit two projects, an action you run on one might write
to both. The URL chooses the starting object. On servers advertising
`invocation-write-scope`, your client can [limit writes for that call](interop/write-scope.md).

| Request header | Where the action may write as you |
|---|---|
| No extra header | Wherever your permissions and the verb’s capabilities allow |
| `Restact-Write-Scope: "projects/site"` | That project and its descendants |
| `Restact-Write-Scope: none` | Nowhere |

Check support first. A server without the feature ignores the header.
The limit leaves reads unchanged and [follows nested calls and
asynchronous work](interop/write-scope.md#what-if-the-action-calls-something-else).
A scoped call cannot enter a verb that runs as someone else, even
a function.

### What an agent needs

To check a blog for broken links once, give the assistant a copy of
the page. For ongoing checks, a [read-only grant](draft-byrd-restact-delegation-00.md#introduction-delegation-introduction)
can let it call `blog:links` while blocking `blog:publish`.
Read-only access can still expose private drafts you can read.

For the [Model Context Protocol (MCP)](draft-byrd-restact-mcp-00.md#introduction-mcp-introduction),
look for `mcp-delegated-tokens` in discovery. Clients find routes with
`list_verbs` and use `call_function` for reads or `call_action` for
actions. Where supported, the client [sets a write scope](interop/write-scope.md#what-if-the-action-calls-something-else)
on `POST /mcp`. The model can’t set it through tool arguments.

[Revoke a grant](https://github.com/restact/restactd/blob/main/docs/guides/ai-agents.md#limit-what-an-agent-can-change)
with `DELETE /act/tokens/grants/{id}`. Discovery’s
`service.delegation.revocationLatencySeconds` gives the maximum delay.
Zero means the next request the server authenticates. Work already
in flight can finish.

## How does a verb find its object?

Two offices share a holiday calendar program. Each keeps its own
dates. What happens when someone opens `/act/offices/paris:holidays`?

The path before the colon selects **the data**. To find **the program**,
the server looks for `holidays` on `offices/paris`, then `offices`,
then the root. The closest definition wins. This is **inheritance**.
Even if the program lives on `offices`, `obj.get("dates")` reads Paris’s dates.

### Which branches will see my edit?

Add `/meta` to each link and compare `route` where available.
If Paris and London both report `offices:holidays`, they share the rule.

| Goal | Where to save |
|---|---|
| Change the date format for both offices | `PUT /act/offices:holidays/code` |
| Give Paris its own format | `PUT /act/offices/paris:holidays/code` |
| Edit that local version later | `PUT /act/offices/paris:holidays/code` |

Paris keeps its link, and the same people can use it. The new function
belongs to whoever saved it. Reading code can find an inherited program.
Writing code always targets the exact path you name.

**To resume sharing**, check which rule and permissions would take
over. The owner can remove the local definition with
`DELETE /act/offices/paris:holidays/code`. Paris then picks up the
latest shared format and future edits. [Restoring an earlier copy](#can-i-put-the-old-rule-back)
keeps Paris independent.

A matching pattern like `offices/{id}:holidays` can take precedence
over `offices:holidays`. See [how an editor finds the definition](interop/README.md#finding-the-rule-behind-a-link)
and the [resolution rules](draft-byrd-restact-protocol-00.md#verb-resolution-and-inheritance-resolution).

### Can a site change an existing page?

On a server with accessor dispatch, an ordinary `GET` on an object
can run a reserved `:get` function to compute the response. An
`:update` action can validate a `PUT`. The stored data still needs
its own access policy.

For a different layout, a [presentation verb](draft-byrd-restact-presentation-00.md#introduction-introduction)
can describe a screen to a compatible client. You can change the
label on a button and keep the action behind it.

## What does this server support?

Keep the site’s **base URL**, including any path prefix. For a service
at `https://shop.example/restact` the following requests use the same
prefix. Only the second includes the API root `/act`.

```http
GET /restact/.well-known/restact
OPTIONS /restact/act/team:report/code
```

Object paths, verb routes and verb properties go under `/act`.
Discovery, `/mcp`, `/operations` and `/secrets` sit directly under the base URL.

Discovery’s `verbs` array lists routes visible to the caller. Look at
`route` and `verb.kind`. With `verb-schemas` you may also find a
description and input and output schemas. Code still has to validate
its input. Under `service`, check these fields.

| Field | What to check |
|---|---|
| `features` | Which [feature tokens](registries/feature-tokens.md) does the server advertise? |
| `acceptedSourceLanguages` | Can I upload `text/javascript` here? |
| `objectBinding` | Do I have to create the object first? |
| `consistency` | Which guarantees apply to writes? |
| `defaultCapabilities` | What operations and limits apply by default? |

Every server supports invocation, discovery, `OPTIONS`, permission
checks, limits and a common error format. Uploads and storage are
optional. Use `OPTIONS` on each [verb property](registries/verb-property-names.md)
you need. `Allow` reports supported methods. The server checks your
permissions separately. A property supporting `GET` also supports `HEAD`.

### Does the object have to exist?

With **strict binding**, create the object first. To define a verb there you
need to own the object and have write permission. For a route pattern, the
server checks the concrete path before the first wildcard. Deleting the object can also remove the verbs tied
to it. If a bound verb blocks deletion, the server refuses the request. A shared site can give each user an object
they own, such as their own collection, to customize.

With **implicit binding**, the verb can exist independently of stored data.
This is the mode when discovery omits `objectBinding`. On an authenticated
server, defining a site-wide verb such as `:ping` requires an operator in either
mode. See “Object Binding” in [Objects and Data](draft-byrd-restact-objects-00.md).

### What if two volunteers count at once?

Two people edit different entries in the same array. Saving the
whole array can undo the other person’s work. For independent updates,
consider one object per entry.

When supported, keep the `ETag` from a `GET` and send it in `If-Match`
on the `PUT`. On `412`, read the latest version and reconcile the edits.

| What you’re editing | Feature to check | Where to get the tag |
|---|---|---|
| Data | `conditional-requests` | The object |
| A program | `verb-conditional-requests` | Its `/code` |
| Its audience | `verb-conditional-requests` | Its `/policy` |

Use the tag from the resource you’re editing. The shopping list gets
a different answer after a delivery even when its program hasn’t changed.
The tag on that answer can’t tell you whether someone edited the code.

Check the server’s consistency level to see when other readers will see your
change and what happens if one write in a series fails.

| `service.consistency` | What a client can count on |
|---|---|
| `eventual` | A read may still see an older value after a write. |
| `conditional` | Single-object writes are visible immediately. Clients can send an `ETag` back in `If-Match` to detect stale edits. |
| `atomic-invocation` | A single invocation’s changes commit together or all roll back. |
| `transactional` | A call and the verbs it calls on the same server form one serializable transaction. |

For a direct write, look for `atomic-conditional` or `transactional`
to make the check and write a single atomic step. All-or-nothing
writes alone don’t prevent stale edits. An action can’t take
`If-Match`. Its code can use compare-and-swap with `object-cas`.
See [Consistency](draft-byrd-restact-protocol-00.md#consistency-consistency-txn).

## What runs on the server?

A server runs uploaded code as a **WebAssembly component** under
time and memory limits. Upload a component (`application/wasm`) or
source in a language the site accepts. The server can compile it
or run an interpreter inside a component. Trusted built-in verbs
also have a deadline but can run outside the sandbox.

For [JavaScript](registries/source-language-javascript.md), the server
calls `invoke(input)` with text. Each server chooses which subset of
[Python](registries/source-language-python.md) it supports. See also the
[Rust SDK](https://github.com/restact/restactd/tree/main/sdk/rust).

A **capability** lets code ask the host to perform an operation.
Components declare interfaces in WebAssembly Interface Types (WIT).
The server checks imports and enforces grants per script even in a
shared interpreter. By default a new verb gets the `object` and
`compose` capabilities it declares unless denied. Events, models and
webhooks need explicit grants such as `event=allow`. A source edit
keeps existing grants. See the [capability registry](registries/capability-interfaces.md).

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

With `composition`, a weekly digest can call a calendar function.
Declare calls in advance. Functions can only call functions.
Actions can also call actions. Each call has its own grants and
normally can’t gain permissions along the way.

Calls on one server share a deadline and any advertised compute
budget. Servers can bound sequential steps individually under that
deadline. They limit depth and call counts and detect cycles. A
different server starts a fresh budget, so these checks can miss
loops across servers. Review the [host’s isolation guarantees](https://github.com/restact/restactd/blob/main/docs/architecture/security-model.md)
before accepting uploads.

## When a request fails

Add `-i` to curl to see the status and headers. REST:ACT errors use HTTP Problem
Details (`application/problem+json`). Look for `restact_code` and `detail`.

| What you see | What to check |
|---|---|
| Connection refused | Wait for the server to start and check `BASE` in the terminal running curl. |
| `401` or `403` | Check the credential, the verb’s policy and access to the object. A write from a function also gets `403`. |
| `404` | Check the path and whether this caller can read the object. Restarting an in-memory server clears it. |
| `405` | Use `GET` for a function and `POST` for an action. |
| `409 object-binding` | Create the object before adding the verb on a strict server. |
| `415` on upload | Check for `text/javascript` in discovery and send the right content type. |
| `422` | Check inputs and data access. A list might fail if [the caller can’t read the data](#can-bob-see-the-stock). For `recount`, check the item name, capitalization and count. |
| `429`, `504` or `507` | Check for a quota or compute limit, an expired deadline or a memory limit, respectively. |
| `508` | Check for a call cycle, too many nested calls or too many calls from one verb. |

After an interrupted action, check what changed before retrying. Servers with
`idempotency-key` can recognize retries by the same authenticated caller with
the same key and route during their retention window. For a long-running
operation a server with `async-operations` can return `202 Accepted` and a
`Location` to poll.

## Try it on the local pantry

[Restore a rule](#can-i-put-the-old-rule-back) · [Record a delivery](#record-a-delivery) · [Add a second list](#what-can-we-spare) · [Share an answer](#can-bob-see-the-stock)

These examples continue the [README walkthrough](README.md#try-it).
Keep the server local and use the terminal where you set `BASE`.
If you’re using a different server, check its feature list first.
The stock array uses `data-plane` and `typed-values`. Reading it needs
`object-data-read` and updating it from a verb needs `object-data-access`.
[Check upload support](interop/README.md#before-uploading-javascript) on other sites.

<details>
<summary>Check which features and edits the server supports</summary>

Look for [`service.features`](#what-does-this-server-support) in the first
response and `PUT` in the second response’s `Allow` header.

```sh
curl -sS "$BASE/.well-known/restact"
curl -sS -i -X OPTIONS "$BASE/act/pantry:needed/code"
```

</details>

### Can I put the old rule back?

After [the delivery](README.md#change-the-count-keep-the-rule), repeat
the [code edit](README.md#change-the-rule-keep-the-link) with the
original label.

```js
const label = item => item.name
```

The list says `Tomatoes`. The old rule reads today’s stock, so the
beans stay off the list. To show quantities again, repeat the
[`PUT` from the README](README.md#change-the-rule-keep-the-link) as written.

On a shared site, [identify the definition](#which-branches-will-see-my-edit)
and [check for concurrent edits](#what-if-two-volunteers-count-at-once)
before restoring saved code or [using server history](interop/README.md#restoring-an-earlier-program).
The current access policy stays in place.

### Record a delivery

In the [local pantry](README.md#try-it) you replaced the whole inventory
to record two cans of beans. Give volunteers a simpler way to update it.
This action takes an item name and the new total, checks both and saves the array.
On a busy site, consider [concurrent edits](#what-if-two-volunteers-count-at-once).

```sh
curl -sS "$BASE/act/modules?verb=pantry:recount&kind=action&lang=text/javascript&produces=application/json" \
  -H 'Content-Type: text/javascript' \
  --data 'function invoke(input) {
    let { name, count } = JSON.parse(input)
    if (typeof count === "string" && /^[0-9]+$/.test(count)) {
      count = Number(count)
    }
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

Send the **total on the shelf**. If you already recorded ten, this
confirms the count.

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

Try `9` and the list adds `Beans (1)`. A count of `-1` fails without
changing anything. Set it back to `10`. The action also accepts digits
as text, so you can [add a form](presentation-verbs.md).

### What can we spare?

The [donation list](README.md#change-the-rule-keep-the-link) shows how far
stock falls below target. Reverse the comparison
and subtraction to see the surplus. Upload the result as `spare` to
give it a new link while keeping `needed` for donors.

| Open this link after the delivery | What it shows | How it counts |
|---|---|---|
| `/act/pantry:needed` | Tomatoes (4) | Target minus stock |
| `/act/pantry:spare` | Corn (4) | Stock minus target |

<details>
<summary>Add the second link</summary>

```sh
curl -sS "$BASE/act/modules?verb=pantry:spare&kind=function&lang=text/javascript&produces=text/plain" \
  -H 'Content-Type: text/javascript' \
  --data 'function invoke() {
    const extra = obj.get("stock").filter(item => item.have > item.target)
    const label = item => `${item.name} (${item.have - item.target})`
    return extra.map(label).join(", ") || "Nothing to spare"
  }'
curl -sS "$BASE/act/pantry:spare"
```

If you’ve added [`recount`](#record-a-delivery), send it `{"name":"Corn","count":8}`.
The surplus link says `Nothing to spare`. The donation list stays the same.

If you can edit a page on the same site, put both links on it.
These paths assume the service runs at the site root.

```html
<a href="/act/pantry:needed">What should I bring?</a>
<a href="/act/pantry:spare">What can we spare?</a>
```

</details>

### Can Bob see the stock?

On a site with sign-in, sharing `spare` lets Bob run the program.
By default it can read only stock Bob can read directly. If the
inventory is private, giving Bob the link alone won’t work.

<details>
<summary>Share a yes-or-no answer while keeping the inventory private</summary>

An owner can publish a separate `cornOffer` function. It fixes
both the object and the item, even when another object inherits it.

```js
function invoke() {
  const corn = obj.getAt("pantry", "stock").find(item => item.name === "Corn")
  return corn && corn.have > corn.target ? "Yes" : "No"
}
```

On a server offering [`runs-as-owner`](draft-byrd-restact-protocol-00.md#execution-identity-exec-identity),
the owner can choose `runs_as=owner` at deployment and
[share the function](#sharing-a-verb-and-sharing-authority) with Bob.
The server checks Bob’s permission to call it and charges him by
default. It reads stock using the owner’s subject without roles,
groups, scopes or claims.

Bob gets `Yes` or `No`. He still can’t open the private inventory.
Only the owner can replace this code. Review each edit for what it could reveal to
everyone who can open the link.

</details>

## Further reading

The [core draft and extensions](README.md#specification-documents) define the
requirements. The [registries](registries/README.md) connect the names you see
on a server to those requirements. The [interoperability results](interop/results.md)
show which requests worked on both servers.

In early online worlds like LambdaMOO, you could give a door a `knock` verb
and change what happened when the next visitor knocked. Read [how that idea
shaped REST:ACT](https://github.com/restact/restactd/blob/main/spec/decisions/0005-objects-verbs-inheritance.md)
in the [decision records](https://github.com/restact/restactd/tree/main/spec/decisions).
