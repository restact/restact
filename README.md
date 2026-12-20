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

**REST:ACT is an open HTTP protocol for a mutable web.** It lets people
add and improve features on the sites they use, with the site’s permission.

[Try it](#try-it) · [How it works](concepts.md) · [Work with an agent](#work-with-an-agent) · [Read the specification](#specification-documents) · [Contribute](#contributing)

## A mutable web

In a spreadsheet, you can edit a number or the formula that uses it.
At the pantry, you can edit the inventory or the program that turns it
into a shopping list. REST:ACT calls that program a **verb**.

```http
GET /act/pantry               # read the inventory
GET /act/pantry:needed        # run the program to get today’s list
GET /act/pantry:needed/code   # read the program itself
```

To edit the inventory or the code, read it with `GET`, make your changes
and send it back to the same address with `PUT`. The site decides who can
edit the inventory, run the verb, read its code or change it.

Where did the list come from in the first place? A volunteer wrote a
small function and uploaded it to the pantry. You can do that yourself
or [ask an agent to help](#work-with-an-agent). Once you save it, anyone
with access can use the link.

This repository holds the **experimental specification**. There are two ways to
try it today.

- [**restactd**](https://github.com/restact/restactd#quick-start) is the standalone
  Rust reference server. We’ll use it for the pantry below.
- [**restact-js**](https://github.com/restact/restact-js#try-it) adds REST:ACT to an
  existing JavaScript or TypeScript app. Try the game club example with Node,
  [run the pantry on both servers](interop/README.md#try-the-pantry-on-both-servers)
  or [use Hono, Express or a Fetch handler](https://github.com/restact/restact-js/blob/main/docs/mounting.md).

## Try it

Use a fresh local server with the JavaScript runner and the `/act` API. If you’ve
[installed restactd](https://github.com/restact/restactd/blob/main/docs/start/install.md),
run `restactd`. If your build uses the older API, build from source with Git, Make and Docker.
The first build takes several minutes.

```sh
git clone https://github.com/restact/restactd
cd restactd
make docker-build
make docker-run DOCKER_SEED_DIRS= DATA_VOL=restact-pantry
```

**Keep this demo on your machine.** Authentication is off. Anyone who can reach
the server can change the inventory and the code. The Docker example saves both
in the `restact-pantry` volume. Use a new volume name if you’ve tried it before.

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

After `201 Created`, upload the program. On this first save, tell the site
that `pantry:needed` is a **function** so people can open it with `GET`
without changing anything. Each time they do, `obj.get("stock")` reads the
latest inventory.

```sh
curl -sS "$BASE/act/modules?verb=pantry:needed&kind=function&lang=text/javascript&produces=text/plain" \
  -H 'Content-Type: text/javascript' \
  --data 'function invoke() {
    const low = obj.get("stock").filter(item => item.have < item.target)
    return low.map(item => item.name).join(", ") || "All stocked up"
  }'
```

The server describes the new verb. [Open the list locally](http://127.0.0.1:8080/act/pantry:needed)
or call it with curl.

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

Change the `return` statement to show how many more cans we need. Save
the whole program back to the address you read it from, then open the
original link again.

```sh
curl -sS -i -X PUT "$BASE/act/pantry:needed/code" -H 'Content-Type: text/javascript' \
  --data 'function invoke() {
    const low = obj.get("stock").filter(item => item.have < item.target)
    return low.map(item => item.name + " (" + (item.target - item.have) + ")")
      .join(", ") || "All stocked up"
  }'
curl -sS "$BASE/act/pantry:needed"
```

```text
Tomatoes (4), Beans (2)
```

Refresh the original link after `204 No Content`. The same people can
open it with `GET` and see the quantities. To change who can open it,
[edit the policy](concepts.md#sharing-a-verb-and-sharing-authority).

Keep the server running to [record the delivery of beans](concepts.md#record-a-delivery)
or [make a view for the pantry page](presentation-verbs.md). Ctrl-C stops the server.
If a request failed, [check the response code](concepts.md#when-a-request-fails).

## Work with an agent

You can start with a request like this one.

> Check whether the pantry already has a donation list. If it doesn’t, draft a
> read-only function that lists items below target. Show me how it handles a
> full pantry before you save anything.

An agent can [discover the site’s verbs](interop/README.md#calling-a-function-someone-else-deployed)
and try an existing function. If it writes a new one, review the code and try it
on sample data. You can publish it yourself or give the agent permission to
upload it over HTTP. The next volunteer can use the same function from a web
page, a script or a different assistant.

If your agent uses the Model Context Protocol (MCP), the optional server endpoint
lets it find and call verbs and read objects. To let it **install** a verb, use
the HTTP API or the [`restact mcp` bridge](https://github.com/restact/restactd/blob/main/docs/guides/agent-walkthrough.md#5-let-the-agent-deploy-a-verb).
See [how to limit an agent’s access](https://github.com/restact/restactd/blob/main/docs/guides/ai-agents.md#limit-what-an-agent-can-change)
and [how to call a verb from restact-js over MCP](https://github.com/restact/restact-js/blob/main/docs/agents.md).

## Who can change what?

A **function** runs on `GET`. The server blocks writes, so opening the list can’t
change the stock. An **action** runs on `POST` and can make changes, like recording
a delivery. The site checks permission to run a verb separately from permission
to edit its code or access the data.

By default, a verb runs with **the caller’s permissions**. Sharing a link doesn’t
give a neighbor your staff access. Uploaded programs run in a WebAssembly sandbox
with limits on time, memory and which operations they can use.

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
| MCP | An agent can help create a tool that people can also use through an ordinary web link or button. |

## Specification documents

These are individual Internet-Drafts intended for the Independent Submission
stream in the Experimental category. They haven’t been submitted to the IETF or
adopted as standards. The drafts and registry entries define the protocol.
[Concepts](concepts.md) explains the design with examples.

Start with the [**core protocol**](draft-byrd-restact-protocol-00.md) for URLs,
invocation, discovery, permissions, execution limits and errors. A server lists
its optional features at `/.well-known/restact`, relative to its base URL.
Support for uploading code is one of those options.

| Optional extension | What it covers |
|---|---|
| [Objects and Data](draft-byrd-restact-objects-00.md) | Store data, control access, attach verbs and keep deployment history. |
| [Presentation Verbs](draft-byrd-restact-presentation-00.md) | Describe a view that a compatible client can render. |
| [Events](draft-byrd-restact-events-00.md) | React to changes, subscribe to events and schedule work. |
| [Identity and Delegation](draft-byrd-restact-delegation-00.md) | Give an agent limited access and revoke it. |
| [Model Context Protocol Facet](draft-byrd-restact-mcp-00.md) | Expose verbs and objects to MCP clients. |
| [HTTP Verbs](draft-byrd-restact-http-verbs-00.md) | Handle HTTP requests, set response headers and verify webhooks. |
| [Connectors](draft-byrd-restact-connectors-00.md) | Use external services and secrets through the host. |

## Implementations and tools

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
