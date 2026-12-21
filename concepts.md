# How REST:ACT works

The [donation list](README.md#try-it) says “Tomatoes (4), Beans (2)”.
Two cans of beans arrive. A volunteer [updates the inventory](README.md#change-the-count-keep-the-rule).
The next shopper opens the same link and sees just “Tomatoes (4)”.

Each time a shopper opens `/act/pantry:needed`, the site runs a small
program called `needed` against the latest inventory. The beans have
reached their target of ten, so the program leaves them off the list.

## One inventory, two kinds of change

REST:ACT calls the pantry that holds the inventory an **object**
and the program that makes the list a **verb**. With permission,
you can read either with `GET` and save your changes with `PUT`.

| What to change | Where to read and save it | What stays the same |
|---|---|---|
| The count | `/act/pantry` | The rule that makes the list. |
| [The rule](README.md#change-the-rule-keep-the-link) | `/act/pantry:needed/code` | The stock, the link and who can use it. |

### Can I put the old rule back?

Yes. After the [bean delivery](README.md#change-the-count-keep-the-rule),
the original rule returns **Tomatoes**. It still reads today’s stock.
The quantities disappear and the beans stay off the list.

<details>
<summary>Try it on your local pantry</summary>

Copy the [command that saved the program](README.md#change-the-rule-keep-the-link)
into a text editor. In the `PUT` to `/act/pantry:needed/code`, change
just the `label` line back to its original form.

```js
const label = item => item.name
```

Run the edited command and refresh the list. You should see `Tomatoes`.
Run the same example from the README unchanged to continue with
`Tomatoes (4)`. Both versions use the same link.

</details>

On a shared site, [find the rule behind the link](#which-branches-will-see-my-edit)
and [check for other people’s edits](#what-if-two-volunteers-count-at-once)
before saving. You can use a copy you kept or [restore a version from
history](interop/README.md#restoring-an-earlier-program) if the site offers
it. Either way, the list keeps its current permissions.

## Record a delivery

For the beans, you changed one number but sent the whole `stock` array.
Could a volunteer just enter one count?

Add an **action** called `recount` to the pantry. The volunteer sends
the item name and the new total. The action checks both and updates
the stock on the server. On a shared site, check [permissions](#whose-permissions-count)
and [what happens if two volunteers count at once](#what-if-two-volunteers-count-at-once).

After [adding quantities](README.md#change-the-rule-keep-the-link), continue in
the terminal where you set `BASE`. Keep this unauthenticated demo on your machine.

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

Send the **total on the shelf** in the body of a `POST`. If you already
recorded the beans in the walkthrough, this confirms the count of ten.
It won’t add another ten cans.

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

Try a count of `9`. The list should say `Tomatoes (4), Beans (1)`.
A count of `-1` fails and the list stays the same. Send `10` again
and the beans disappear.

The action also accepts digits sent as text. Now a volunteer can
[add a form for counting cans on a phone](presentation-verbs.md)
that calls this same action.

### Why use two verbs?

People open links by accident. Browsers and preview tools can fetch them before
anyone clicks. That’s why **functions** use `GET` and the server blocks observable
changes all the way through the call. A function can’t save a count, publish an
event or call an action. It can take input in the URL, as in
`GET /act/shelf:fits?input=5` in the [game club example](https://github.com/restact/restact-js#try-it).

**Actions** use `POST` and take input in the request body. Calling one can change
things. Check what an action does before running it, especially when an agent
found it through a description written by someone else.

## What can we spare?

Bob from a nearby pantry calls. They’re out of corn. You have twelve
cans and want to keep eight. Could Bob check what you can spare before
he drives over?

You already have almost the right program. The [donation list](README.md#change-the-rule-keep-the-link)
shows how far **below** target you are. Turn the calculation around
to show how far **above** target you are. Upload that version as
`spare` so donors can keep using `needed`.

| Open this link after the delivery | What it shows | How it counts |
|---|---|---|
| `/act/pantry:needed` | Tomatoes (4) | Target minus stock |
| `/act/pantry:spare` | Corn (4) | Stock minus target |

<details>
<summary>Add the second link to your local pantry</summary>

Use the [local pantry](README.md#try-it). In the program below, `<`
becomes `>` and the subtraction runs the other way. On a shared site, first check
[who can see the new program](#who-can-see-my-first-version) and
[how to avoid replacing an existing one](interop/README.md#before-uploading-javascript).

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

If you’ve added [`recount`](#record-a-delivery), try recording the
pickup with `{"name":"Corn","count":8}`. The new link says `Nothing to spare`.
The donation list stays the same.

</details>

If you can edit the pantry page, you can put both links on it. This
example assumes REST:ACT runs at the root of the same site.

```html
<a href="/act/pantry:needed">What should I bring?</a>
<a href="/act/pantry:spare">What can we spare?</a>
```

## Whose permissions count?

Bob opens the surplus list and sees **Corn (4)**. If he forwards the
link to a friend, can she see it too?

Only if she has access too. The pantry checks each person who opens
the link. Bob can still copy the answer into a message.

In this example people sign in. Luis owns the inventory and programs.
Priya can update stock with `recount`. Bob can read the stock but can’t
change it. The local restactd demo treats everyone as one anonymous visitor.

### Sharing a verb and sharing authority

To change the list, Luis adds `/code` to its link. To change who can
open it, he adds `/policy`.

`GET /act/pantry:spare/policy` shows that Luis and Priya can run
the program. Only Luis can read or edit its code. To add Bob, Luis
changes just `execute`, the list of people who can run it.

```http
PUT /act/pantry:spare/policy
Content-Type: application/json

{"execute":["owner","sub:priya","sub:bob"]}
```

**Keep Priya in the list.** Each field replaces its [entire list](draft-byrd-restact-protocol-00.md#the-simple-moo-style-profile-simple-profile),
including any roles, groups, scopes or claims. Leaving out `sub:priya`
would remove Priya. Omitted fields stay as they were, so only Luis
can still read or edit the code.

After the pickup, Luis checks the current policy again. If the audience
is unchanged, he can remove Bob by saving
`{"execute":["owner","sub:priya"]}`. Bob’s bookmark stops working.
Priya’s still works. Access to the donation list and the inventory
stays the same.

On sites with [conditional requests for verbs](#what-if-two-volunteers-count-at-once),
use the tag from `/policy` to catch a change while editing.

### Can Bob see the stock?

Yes. Bob could already open `/act/pantry` directly. Keep private
information such as donor addresses separate from data he can read.

To see why the list works, follow [the server’s checks](draft-byrd-restact-protocol-00.md#authorization-and-identity-authz)
while Bob has access.

1. **Can Bob run `spare`?** Luis included him in `execute`.
2. **Can the program read data?** The server has to grant the program
   that capability, even when Luis runs it.
3. **Can Bob read this inventory?** By default the program acts as Bob.
   If the pantry makes its stock private, the program can still run
   but can no longer show him the stock.

<details>
<summary>Could Bob check whether there’s corn to spare while the inventory stays private?</summary>

Suppose the pantry now keeps its stock private. For one pickup Luis
can send Bob the answer. For a live link, Luis can write a separate
function called `cornOffer`.

```js
function invoke() {
  const corn = obj.getAt("pantry", "stock").find(item => item.name === "Corn")
  return corn && corn.have > corn.target ? "Yes" : "No"
}
```

The code fixes both the item and the pantry. Even a call through a
[branch’s link](#how-does-a-verb-find-its-object) checks the same stock.

On a site advertising [`runs-as-owner`](draft-byrd-restact-protocol-00.md#execution-identity-exec-identity),
Luis can choose `runs_as=owner` at deployment. He starts with
[a private upload](#who-can-see-my-first-version), then lets Bob run it.
The server checks whether Bob may call the function and whether Luis
may read the stock. For that read it uses Luis’s user ID without his
roles, groups, scopes or claims.

Bob opens `/act/pantry:cornOffer` and sees `Yes`. After the pickup he
sees `No`. He still can’t open the inventory. Only Luis can replace
this code. Before saving an edit, he checks what the new answer would
reveal to everyone who can open the link.

</details>

The identity the server checks is called a **principal**. It can come
from the site’s existing sign-in or a bearer token. Try
[one verb, two callers in restactd](https://github.com/restact/restactd/blob/main/docs/guides/caller-walkthrough.md)
or [two callers in restact-js](https://github.com/restact/restact-js/tree/main/examples/two-principal-node).

### Who can see my first version?

Luis wants to try a new function privately. Copying another program’s
code doesn’t copy its permissions. Before uploading, he [checks for
`verb-private-default`](interop/README.md#before-uploading-javascript)
on the signed-in site. If it’s missing, he keeps the draft on his machine.

| Site defaults | Luis’s first upload | Can Bob run it? | Can Bob read the code? |
|---|---|---|---|
| Private | Use defaults | No | No |
| Private | Let everyone run it (`exec=public`) | Yes | No |
| Public | Use defaults | Yes | Yes |
| Public | Restrict use to Luis (`exec=owner`, where supported) | No | Yes |

Only Luis can edit the code in all four cases. `exec=owner` limits
**who can run it**. The source can still be public. The separate
`runs_as=owner` option changes **whose permissions it uses**.

### Whose access does an action use?

Luis wrote `recount`. Priya runs it. By default the action uses
**Priya’s permissions**. She can update two branches, but today she’s
counting beans at north. Could the action also change south’s stock?

It could if its code wrote there. The address `/act/pantry/north:recount`
tells the action where to start. To [limit writes on this call](interop/write-scope.md),
Priya’s client first checks for `invocation-write-scope` in discovery.
If it’s missing, the server ignores the limit.

| What Priya sends with the count | Where the action can write as Priya |
|---|---|
| No extra header | Anywhere her permissions and the action’s capabilities allow |
| `Restact-Write-Scope: "pantry"` | The pantry and all its branches, including south |
| `Restact-Write-Scope: "pantry/north"` | North and its descendants |
| `Restact-Write-Scope: none` | Nowhere |

Priya chooses `"pantry/north"`. She can still count at south in a
separate request. The limit grants no new permissions and leaves reads
alone, so she still checks what the code might copy into north.

The limit [follows calls the action makes](interop/write-scope.md#what-if-the-action-calls-something-else).
If Luis sets the action to [run as its owner](draft-byrd-restact-protocol-00.md#execution-identity-exec-identity),
the server refuses Priya’s scoped call. Without a scope, it checks
Priya’s permission to run the action and charges her by default, but
the action uses Luis’s identity without his roles, groups, scopes or claims.

### What an agent needs

Priya wants her assistant to check what to bring on her way to the
pantry. She can usually record deliveries, but she wants to keep that
job for herself.

With a [read-only grant](draft-byrd-restact-delegation-00.md#introduction-delegation-introduction),
the assistant can call `pantry:needed`. The server will refuse a call
to `pantry:recount` even if Priya herself could make it.

**Read-only can still reveal more than the list.** Priya can read
the inventory, so her assistant may be able to read it too. If she
only wants help planning one shopping trip, she can paste the list
into the conversation and give the assistant no site access.

For ongoing access through the [Model Context Protocol (MCP)](draft-byrd-restact-mcp-00.md#introduction-mcp-introduction),
check for `mcp-delegated-tokens` in discovery. The client uses
`list_verbs` to find the list and `call_function` to open it. Recording
a delivery would require `call_action` and permission to make changes.
Where supported, the client can [limit writes on a single call](interop/write-scope.md#what-if-the-action-calls-something-else)
by setting `Restact-Write-Scope` on the `POST` to `/mcp`. The model
can’t set that header through tool arguments.

Priya can [revoke the grant](https://github.com/restact/restactd/blob/main/docs/guides/ai-agents.md#limit-what-an-agent-can-change)
with `DELETE /act/tokens/grants/{id}` without changing anyone else’s
access to the list. Check `service.delegation.revocationLatencySeconds`
in discovery. At zero, revocation applies to the next request the
server authenticates. Otherwise the server may honor the old grant
for up to that many seconds. Work already in flight can finish.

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
- **Program or policy.** Look for `verb-conditional-requests`. Use the tag
  from the property you’re editing, `/act/pantry:needed/code` or
  `/act/pantry:needed/policy`. A tag on the shopping list describes the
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

The pantry opens two branches. Each wants ten cans of tomatoes.
North has three and south has six. One program can make both lists.

| Open this link | What you see |
|---|---|
| `GET /act/pantry/north:needed` | Tomatoes (7) |
| `GET /act/pantry/south:needed` | Tomatoes (4) |

The path before the colon tells the program **whose stock to read**.
For the first request, the server looks for `needed` on `pantry/north`,
then `pantry`, then the root. It runs the closest definition it finds.
Even if the code lives on `pantry`, `obj.get("stock")` reads north’s stock.
This is **inheritance**. Changing the shared rule changes both lists.

### Which branches will see my edit?

North wants a shorter list for a sign. South still wants quantities.
To see whether they share a rule, add `/meta` to each link and compare
`route` if you have access to the metadata.

```http
GET /act/pantry/north:needed/meta
GET /act/pantry/south:needed/meta
```

If both say `"route": "pantry:needed"`, a [code edit](README.md#change-the-rule-keep-the-link)
at `/act/pantry:needed/code` would change **both** lists.

For north alone, check [who can use a new upload](interop/README.md#before-uploading-javascript).
Then [upload the original function](README.md#give-the-list-a-url)
with `verb=pantry/north:needed` and `kind=function`. North keeps its
link. Its `route` now reads `pantry/north:needed`. Further edits go to
`/act/pantry/north:needed/code`.

Later a volunteer adds the word “cans” to the shared rule. North
wants that change too.

| What changes | North’s link | South’s link |
|---|---|---|
| North gets its own rule | Tomatoes | Tomatoes (4) |
| The shared rule adds units | Tomatoes | Tomatoes (4 cans) |
| North goes back to sharing | Tomatoes (7 cans) | Tomatoes (4 cans) |

To **use the shared rule again**, check which program and permissions
would take over. The owner can then remove north’s definition with
`DELETE /act/pantry/north:needed/code`. North picks up the latest
shared rule and future edits to it. [Restoring earlier code](#can-i-put-the-old-rule-back)
on north would leave it with its own separate rule.

A site can also share a rule through a pattern like `pantry/{id}:needed`.
It matches any single branch name. A definition for `pantry/north:needed`
takes precedence there. See [how an editor identifies the right address](interop/README.md#finding-the-rule-behind-a-link)
and [how the server chooses among matches](draft-byrd-restact-protocol-00.md#verb-resolution-and-inheritance-resolution).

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
a page, list or form that a compatible client knows how to draw. A volunteer
can [change how the form asks for a count](presentation-verbs.md#which-program-would-you-edit)
while keeping the same action behind the button.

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
| `422` on a shared list | Check whether [the person opening the link can read the stock](#can-bob-see-the-stock). The example calls `filter` on the stock array and fails if it can’t read it. |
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
