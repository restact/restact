# REST:ACT

**REST:ACT is an open, experimental HTTP protocol that lets people add
features to web apps while they’re running.** The site decides who can
change a feature and who can use it. This repository contains the
protocol drafts and examples for people building clients and servers.

Imagine you’re at the grocery store. You open the food pantry’s
**“What should I bring?”** link and see “Tomatoes, Beans”. How many cans?

The pantry lets volunteers edit the rule behind the list. You change
one line on the server to show how many cans are missing. The next
person opens **the same link** and sees “Tomatoes (4), Beans (2)”.

You can also add a feature from scratch. A calendar could gain a
“Free this weekend” link or an event page an RSVP button.

[Try it](#try-it) · [Predict the triage bot’s next post](#an-issue-tracker-and-a-bot) · [How it works](concepts.md) · [Work with an agent](#work-with-an-agent) · [Read the specification](#specification-documents) · [Contribute](#contributing)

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

The site decides who can do each of these things.

REST:ACT calls a program like the one behind the list a **verb**.
If the pantry has no list yet, you can upload the program and give
volunteers a link to it.

## Try it

You’ll build the list on your machine. First you’ll add the inventory
and upload the program. Then you’ll see how the same link responds to
two different changes, a new rule and a delivery of beans.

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

The program still shows quantities. The beans disappeared because
you changed the inventory. [What if you restore the old rule now?](concepts.md#can-i-put-the-old-rule-back)

To keep experimenting, [let someone enter a single count](concepts.md#record-a-delivery)
or [adapt the program to make a second list](concepts.md#what-can-we-spare).

Ctrl-C stops the server.
If a request failed, [check the response code](concepts.md#when-a-request-fails).

## An issue tracker and a bot

Every morning a bot posts the top issue in your team’s chat. It asks
the server for the same list as the issue tracker, `GET /act/issues:priority`.
The tracker shows every issue. The bot takes the first ID and looks up
its title.

Today the server ranks issues by votes, so the bot posts **#124 · Add a dark theme**.

| Issue | Votes | Days open |
|---|---:|---:|
| #124 · Add a dark theme | 84 | 6 |
| #123 · Export fails on large projects | 42 | 90 |

A contributor asks for one extra point per day. The project lets them
edit the server function, so they change one line.

```diff
- return issue.votes;
+ return issue.votes + issue.daysOpen;
```

<details>
<summary>Which issue will the bot post first on its next run?</summary>

**#123 · Export fails on large projects** moves ahead with 132 points.
The dark theme has 90.
The contributor saved the function with `PUT /act/issues:priority/code`.
Both clients still make the same request.

| Request | Before | After |
|---|---|---|
| `GET /act/issues:priority` | `[124, 123, 122, …]` | `[123, 124, 114, …]` |

The bot never needed the vote counts, the dates or the scoring formula.
It gets the new ranking even if nobody opens the tracker.
To keep the original ranking too, the contributor can publish a second
function under a new name.

</details>

[Try the live issue tracker](https://restact.org/issues/?implement=122).
Choose **Save change to server**, then **Run the triage bot**. Does it
pick the same issue as the tracker? Your change belongs to a temporary
project. You can share its results with a read-only link.

If the live server is busy, [try the guided version](https://restact.org/issues/?implement=122&guided=1)
to see the preset result in your tab. To check the server’s answer with
curl, [run it locally](https://restact.org/issues/build/#run-it-locally).

## Work with an agent

An assistant can use the same feature you use in a browser.

> Which events are free this weekend? Give me the link so I can check again on Friday.

An agent can [find and call](interop/README.md#calling-a-function-someone-else-deployed)
a site’s `calendar:freeWeekend` function. When someone improves the
function, both the agent and the link get the new results.

If the feature is missing, ask the agent to draft a function using sample
data. You can try it locally without giving the agent site access.
[Check before uploading](interop/README.md#before-uploading-javascript).
A search can miss a private program that already uses the name you picked.

The optional [Model Context Protocol (MCP) endpoint](draft-byrd-restact-mcp-00.md#introduction-mcp-introduction)
lets an agent discover and call verbs and read objects. [Choose its access](concepts.md#what-an-agent-needs)
before connecting. See [how to call verbs from restact-js](https://github.com/restact/restact-js/blob/main/docs/agents.md).
Uploads use the HTTP API or a separate tool such as
the [`restact mcp` bridge](https://github.com/restact/restactd/blob/main/docs/guides/agent-walkthrough.md#5-let-the-agent-deploy-a-verb).

## Who can change what?

A **function** runs on `GET`. The server blocks writes, so a browser
can preview the link without booking a seat. An **action**
runs on `POST` and can make changes, like reserving a seat.

By default a verb runs with **the caller’s permissions**. Forwarding a
link doesn’t give someone your access. The site checks who can run
a program, who can edit it and what data it can use.
[See one verb with two callers](https://github.com/restact/restactd/blob/main/docs/guides/caller-walkthrough.md).

Can club members change how a game night is planned while the club
decides which games can appear? See how to [check the result of an
editable function](USAGE-CONSTRAINTS.md#a-working-recipe-with-existing-verbs).

Before saving a change, [check who will see it](concepts.md#which-branches-will-see-my-edit).
Before accepting uploads, review the [permission model](concepts.md#whose-permissions-count)
and the sandbox and resource limits in [restactd](https://github.com/restact/restactd/blob/main/docs/architecture/security-model.md)
or [restact-js](https://github.com/restact/restact-js#runtimes).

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
| [Objects and Data](draft-byrd-restact-objects-00.md#introduction-objects-introduction) | Let library members renew a loan and check the new due date. |
| [Presentation Verbs](draft-byrd-restact-presentation-00.md#introduction-introduction) | Add an RSVP button to an event page. |
| [Events](draft-byrd-restact-events-00.md#introduction-events-introduction) | Refresh a discussion when someone replies. |
| [Identity and Delegation](draft-byrd-restact-delegation-00.md#introduction-delegation-introduction) | Let an assistant check a blog for broken links without letting it publish. |
| [Model Context Protocol Facet](draft-byrd-restact-mcp-00.md#introduction-mcp-introduction) | Let an assistant use the same weekend calendar as the website. |
| [HTTP Verbs](draft-byrd-restact-http-verbs-00.md#introduction-http-introduction) | Verify a build notification before updating a dashboard. |
| [Connectors](draft-byrd-restact-connectors-00.md#introduction-connectors-introduction) | Draft a wiki translation without exposing the model provider’s API key. |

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
