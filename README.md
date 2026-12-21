# REST:ACT

**What if you could edit what a website does as naturally as you edit what it says?**

You volunteer at a food pantry. At the grocery store, you open the pantry’s
**“What should I bring?”** link. It says “Tomatoes, Beans”.

*How many cans?* Everyone who opens that link has the same question.

The pantry lets volunteers edit the rule behind the list. You change it
to show how many cans are missing and save it on the site. The next person
opens **the same link** and sees “Tomatoes (4), Beans (2)”.

When the beans arrive, another volunteer updates the inventory. Now the
link shows “Tomatoes (4)”.

**REST:ACT is an open, experimental HTTP protocol for a mutable web.** It lets people
add and improve features on the sites they use, with the site’s permission.

[Try it](#try-it) · [How it works](concepts.md) · [Work with an agent](#work-with-an-agent) · [Read the specification](#specification-documents) · [Contribute](#contributing)

## A mutable web

In a spreadsheet, you can edit a number or the formula that uses it.
At the pantry, the inventory and the rule that turns it into a list
each have a web address.

Start with the link you opened at the store, `/act/pantry:needed`.
Add `/code` to read the program behind it. To show quantities,
change one line.

```diff
- const label = item => item.name
+ const label = item => `${item.name} (${item.target - item.have})`
```

The pantry wants ten cans of tomatoes and has six. That’s where the
**4** in “Tomatoes (4)” comes from.

| What do you want to change? | Read with `GET` and save with `PUT` |
|---|---|
| How the list works | `/act/pantry:needed/code` |
| How many cans are on the shelf | `/act/pantry` |
| [Who can open the list](concepts.md#sharing-a-verb-and-sharing-authority) | `/act/pantry:needed/policy` |

The site decides who can open the list, read or edit the program,
and update the stock.

**What if the pantry only has an inventory?** You can write the first
version of the list yourself or [ask an agent to help](#work-with-an-agent).
Upload the program to the pantry and it gets its own link. REST:ACT calls
a program like this a **verb**.

## Try it

Start with an empty pantry. You’ll upload the first version of the
list, edit its rule and record a delivery.

Use a fresh local [**restactd**](https://github.com/restact/restactd#quick-start)
server with the JavaScript runner and the `/act` API. If you prefer Node,
[try the same example with **restact-js**](interop/README.md#try-the-pantry-on-both-servers).

**Keep the demo on your machine.** With authentication off, anyone
who can reach the server can change the inventory and the code.

If you’ve [installed restactd](https://github.com/restact/restactd/blob/main/docs/start/install.md),
run `restactd` and [stock the pantry](#stock-the-pantry).

<details>
<summary>Build and run restactd with Git, Make and Docker</summary>

The first build takes several minutes. Docker saves the inventory and
code in the `restact-pantry` volume. Choose a new volume name if you’ve
tried this before.

```sh
git clone https://github.com/restact/restactd
cd restactd
make docker-build
make docker-run DOCKER_SEED_DIRS= DATA_VOL=restact-pantry
```

</details>

### Stock the pantry

In a second terminal, use curl to create an **object** called `pantry`. Each row
records how many cans we have and how many we’d like to keep on hand.

```sh
BASE=http://127.0.0.1:8080
curl -sS -i -X PUT "$BASE/act/pantry" -H 'Content-Type: application/json' \
  --data '{
    "stock": [
      {"name":"Tomatoes", "have":6,  "target":10},
      {"name":"Corn",     "have":12, "target":8},
      {"name":"Beans",    "have":8,  "target":10}
    ]
  }'
```

### Give the list a URL

After `201 Created`, add a **function** called `needed` to `pantry`.
Choosing `kind=function` gives people a link they can open with `GET`
without changing anything. Each time they do, `obj.get("stock")` reads
the latest inventory.

This example assumes a fresh local pantry. On a shared site, first check
[who can see your code](concepts.md#who-can-see-my-first-version) and
[whether saving could replace someone else’s work](interop/README.md#before-uploading-javascript).

```sh
curl -sS "$BASE/act/modules?verb=pantry:needed&kind=function&lang=text/javascript&produces=text/plain" \
  -H 'Content-Type: text/javascript' \
  --data 'function invoke() {
    const low = obj.get("stock").filter(item => item.have < item.target)
    const label = item => item.name
    return low.map(label).join(", ") || "All stocked up"
  }'
```

[Open the list in your browser](http://127.0.0.1:8080/act/pantry:needed)
and leave the tab open, or use curl.

```sh
curl -sS "$BASE/act/pantry:needed"
```

```text
Tomatoes, Beans
```

### Change the rule, keep the link

A neighbor asks, “How many cans?” Start with the link they opened. Add
`/code` to read the JavaScript behind the list.

```sh
curl -sS "$BASE/act/pantry:needed/code" -H 'Accept: text/javascript'
```

Change just the `label` line. Save the whole program back to the address
you read it from, then open the original link again.

```sh
curl -sS -i -X PUT "$BASE/act/pantry:needed/code" -H 'Content-Type: text/javascript' \
  --data 'function invoke() {
    const low = obj.get("stock").filter(item => item.have < item.target)
    const label = item => `${item.name} (${item.target - item.have})`
    return low.map(label).join(", ") || "All stocked up"
  }'
curl -sS "$BASE/act/pantry:needed"
```

```text
Tomatoes (4), Beans (2)
```

After the save returns `204 No Content`, refresh the browser tab. The same people
can use the same link. Now they know how many cans to bring.

### Change the count, keep the rule

Two cans of beans just arrived. Check the inventory before recording
them. It still says eight. Editing the program left the counts alone.

```sh
curl -sS "$BASE/act/pantry"
```

Change the beans’ `have` from `8` to `10`. Save the updated `stock`
array and open the same link once more.

```sh
curl -sS -i -X PUT "$BASE/act/pantry" -H 'Content-Type: application/json' \
  --data '{
    "stock": [
      {"name":"Tomatoes", "have":6,  "target":10},
      {"name":"Corn",     "have":12, "target":8},
      {"name":"Beans",    "have":10, "target":10}
    ]
  }'
curl -sS "$BASE/act/pantry:needed"
```

```text
Tomatoes (4)
```

The beans disappeared. The rule still shows quantities. Would the beans
come back if you [restored the original rule](concepts.md#can-i-put-the-old-rule-back)?

**Could the next volunteer just enter one number?** Keep the server
running to [add a way to record a count](concepts.md#record-a-delivery).
Or give the neighboring pantry its own link to answer
[“What can we spare?”](concepts.md#what-can-we-spare).

Ctrl-C stops the server.
If a request failed, [check the response code](concepts.md#when-a-request-fails).

## Work with an agent

Once a volunteer adds quantities, the next person can ask an agent
the same question they’d ask at the store.

> What should I bring to the pantry today? Use the pantry’s donation
> list and give me the link so I can check again before I leave.

The agent can [find and call](interop/README.md#calling-a-function-someone-else-deployed)
`pantry:needed`. The link and the agent use the same program. When a
volunteer changes the rule, both pick up the change on their next call.

**What if the site has no list yet?** Give the agent a few sample rows
and ask it to draft the function. You can try the draft locally without
giving the agent access to the site. A private list might be missing
from the agent’s results, so [protect existing definitions](interop/README.md#before-uploading-javascript)
when you upload.

The optional Model Context Protocol (MCP) endpoint lets an agent find
and call verbs and read objects. [Choose what access to give it](concepts.md#what-an-agent-needs)
before connecting. See [how to call a verb from restact-js](https://github.com/restact/restact-js/blob/main/docs/agents.md).
Uploading a new verb uses the HTTP API or a separate
tool such as the [`restact mcp` bridge](https://github.com/restact/restactd/blob/main/docs/guides/agent-walkthrough.md#5-let-the-agent-deploy-a-verb).

## Who can change what?

A **function** runs on `GET`. The server blocks writes, so opening the list can’t
change the stock. An **action** runs on `POST` and can make changes, like recording
a delivery. The site checks permission to run a verb separately from permission
to edit its code or access the data.

By default, a verb runs with **the caller’s permissions**. If you
[share the surplus list with Bob](concepts.md#sharing-a-verb-and-sharing-authority),
it can read only the stock Bob can read. If he forwards the link, the
site checks whoever opens it next.

Before editing a shared rule, [check which branches will see your change](concepts.md#which-branches-will-see-my-edit).
Uploaded programs run in a WebAssembly sandbox with limits on time,
memory and which operations they can use.

See [one verb, two callers](https://github.com/restact/restactd/blob/main/docs/guides/caller-walkthrough.md)
for a working example. Before accepting other people’s code, review the
[permission model and its limits](concepts.md#whose-permissions-count) and the
[isolation options in restactd](https://github.com/restact/restactd/blob/main/docs/architecture/security-model.md)
or [runtime support in restact-js](https://github.com/restact/restact-js#runtimes).

## Compared with other approaches

| If you already use… | Where REST:ACT fits |
|---|---|
| REST and OpenAPI | Keep HTTP methods, status codes and caching. A client can add a new operation to a resource and other clients can discover it. |
| GraphQL or RPC | A client that needs a new calculation can save it on the server as a verb. Anyone with permission can then call it by URL. |
| Serverless functions | The site can let a volunteer publish code on one object without giving them a cloud account or deployment access to the application. |
| WebAssembly runtimes | The runtime isolates the code. REST:ACT defines how clients address, share and run it under the site’s access rules. |
| MCP | An agent can discover and call the same program people use through a web link or button. |

## Specification documents

Start with the [**core protocol**](draft-byrd-restact-protocol-00.md#introduction).
It follows the pantry link from opening the list to editing the code behind it.
The same draft defines [how to add a verb](draft-byrd-restact-protocol-00.md#creating-a-verb-verb-create)
and [whose permissions it uses](draft-byrd-restact-protocol-00.md#execution-identity-exec-identity).

Every server supports calling verbs. To see whether a site also supports
uploads or a feature below, check its [discovery document](concepts.md#what-does-this-server-support)
at `/.well-known/restact`, relative to its base URL.

| Optional extension | What you can build |
|---|---|
| [Objects and Data](draft-byrd-restact-objects-00.md#introduction-objects-introduction) | Let a program read and update stock. Keep a history of the program so you can restore an earlier version. |
| [Presentation Verbs](draft-byrd-restact-presentation-00.md#introduction-introduction) | Give volunteers a [form for counting cans on a phone](presentation-verbs.md). |
| [Events](draft-byrd-restact-events-00.md#introduction-events-introduction) | Refresh the pantry page when stock changes or run a report every Friday. |
| [Identity and Delegation](draft-byrd-restact-delegation-00.md#introduction-delegation-introduction) | Give an agent limited access and revoke it later. |
| [Model Context Protocol Facet](draft-byrd-restact-mcp-00.md#introduction-mcp-introduction) | Let an MCP client find and call the donation list. |
| [HTTP Verbs](draft-byrd-restact-http-verbs-00.md#introduction-http-introduction) | Receive a delivery notice. The server checks the supplier’s signature before your program runs. |
| [Connectors](draft-byrd-restact-connectors-00.md#introduction-connectors-introduction) | Tell a neighboring pantry what you can spare. The server signs the webhook without giving your program the key. |

The drafts and [registries](registries/README.md) define the protocol.
[Concepts](concepts.md) explains how it works. The [design principles](PRINCIPLES.md)
explain what we want editing a site to feel like.

These are individual Internet-Drafts intended for the Independent Submission
stream in the Experimental category. They haven’t been submitted to the IETF or
adopted as standards.

## Implementations and tools

- **Add REST:ACT to a JavaScript or TypeScript app.** Try the
  [restact-js game club example](https://github.com/restact/restact-js#try-it)
  or [use Hono, Express or a Fetch handler](https://github.com/restact/restact-js/blob/main/docs/mounting.md).
- **Write a client.** [Follow the HTTP requests](interop/README.md) and look up
  [feature tokens and other registered names](registries/README.md).
- **Test a server.** Run the [conformance suite](https://github.com/restact/restactd/blob/main/conformance/README.md)
  and see the [interoperability results for restactd and restact-js](interop/results.md).
- **Write a verb.** Try the [browser playground](https://github.com/restact/restactd/tree/main/examples/playground),
  [JavaScript guide](https://github.com/restact/restact-js/blob/main/docs/authoring-verbs.md),
  [Rust SDK](https://github.com/restact/restactd/tree/main/sdk/rust) or
  [agent plugins](https://github.com/restact/restactd/blob/main/plugins/README.md).
- **Implement the protocol.** See the [WIT package](https://github.com/restact/restactd/tree/main/wit)
  for the component interfaces, the [OpenAPI extension schema](https://github.com/restact/restactd/blob/main/openapi/x-restact-extension.schema.json)
  and the [design decisions](https://github.com/restact/restactd/tree/main/spec/decisions).

## Contributing

What would you change on a site you use? [Open an issue](https://github.com/restact/restact/issues)
with an example, a question about the drafts or two implementations that disagree.
The [contribution guide](CONTRIBUTING.md) covers proposals, review, rendering and
the required `Signed-off-by:` line on every commit. See the [roadmap](ROADMAP.md)
for work across the projects.

Report vulnerabilities privately through [GitHub Security](https://github.com/restact/restact/security/advisories/new)
or email <security@restact.org>.

## License

The text in this repository is licensed under
[Creative Commons Attribution 4.0 International](LICENSE) (CC BY 4.0).
Internet-Draft contributions also carry [IETF submission terms](CONTRIBUTING.md#license-and-sign-off).
