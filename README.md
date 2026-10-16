# REST:ACT

REST:ACT is an HTTP protocol for adding code to a server at runtime. A client uploads a program,
called a verb, to a path in the server's object tree, and clients call it with an ordinary
request: `GET` for a verb without side effects, `POST` for one with them. The server runs each verb
as a WebAssembly component that can reach only the host interfaces it imports. It runs with the
caller's own permissions, under per-call limits on wall-clock time, compute and memory.

```http
PUT  /v1/notes/42                 the object's data
GET  /v1/notes/42:wordCount       a function: safe and cacheable
POST /v1/notes/42:archive         an action: may change state
GET  /v1/notes/42:archive/meta    the verb's own metadata: kind, capabilities, limits
```

This repository is the specification. [`stackumi/restactd`](https://github.com/stackumi/restactd)
is the reference server. The normative text is the Internet-Draft
[`draft-byrd-restact-protocol-00.md`](draft-byrd-restact-protocol-00.md), and
[`concepts.md`](concepts.md) explains the model in prose.

## The problem

Most HTTP APIs let clients change data and nothing else. The behavior is fixed by the server's
developers, so a client that needs something the API does not offer waits for a release or works
around it.

Four cases keep running into that limit. A function that transforms rows in a database needs to
live next to the data. A bot wants to contribute a tool to a service it does not run. The owner of
a profile page wants code of their own to run when other people visit it. A world whose users write
both content and code needs a place to run the code. Code-writing AI assistants increase the
demand for uploaded code and also the chance that it is wrong or hostile, so the draft assumes every
upload is hostile.

REST:ACT answers with a small set of rules. Code is uploaded as a WebAssembly component, can reach
only what it imports, runs as the caller, and is metered. Everything beyond that core is optional
and advertised by the server.

## How it works

### Objects, data and verbs

A server holds a tree of objects addressed by path, each with JSON data that plain `GET` and `PUT`
read and write. A verb is attached to a path with a `:name` suffix, the custom-method form from
Google's AIP-136, so any AIP-136 custom method is a valid REST:ACT invocation. Resolution walks up
the path and the most specific verb wins. A function is called with `GET` and an action with
`POST`. A verb is itself an object with `code`, `policy` and `meta` properties.

### What a verb can reach

The imports of the verb's WIT component are its capability manifest, and there is no ambient
authority beyond them. A server answers `403` at upload if a component imports an interface it
does not grant. The package `rest-act:plugin` defines `host` (logging), `identity`, `object` (read
and write the data of the object the verb is bound to, and others subject to access rules),
`compose` (call other verbs) and `event`. The draft's appendix lists the full world.

### Whose authority a verb uses

The effective authority of a call is the caller's permissions, intersected with the capabilities
the verb declared and the policy of the target. Compute cost is attributed to the caller. Triggers
and schedules run as the principal that registered them. An owner can opt a verb into running with
the owner's authority at deploy time; the server then advertises `runsAs: "owner"` for it.
See the draft's section on execution identity.

### Limits and the shared budget

A server enforces wall-clock, compute and memory limits on every call and reports a breach as
`408`, `429` or `507`. When verbs call other verbs, the declared call graph is checked, each callee
gets at most the authority of its caller, and the whole call tree draws on one budget. Depth,
fan-out and cycles are bounded (`508` on breach), and a function may not call an action
(`403 forbidden-side-effect`), so a `GET` stays free of side effects. See the draft's sections on
resource limits and composition.

### Optional features and discovery

The mandatory core is small. Everything else, including events, schedules, object queries and
outbound calls, is a feature token in the `service.features` list of `/.well-known/restact`.
Clients do not assume a feature the server does not advertise, and a server answers `501` for a
verb that requires one it lacks. The tokens are listed in
[`registries/feature-tokens.md`](registries/feature-tokens.md).

### Source languages

The `Content-Type` of an upload names the language. `application/wasm` runs as it is.
`text/javascript` and `text/x-python` are interpreted by a runner component inside the same sandbox,
so there is no per-upload compilation. The accepted languages are listed in
[`registries/source-languages.md`](registries/source-languages.md) and described in
[`concepts.md`](concepts.md).

### Presentation verbs

A function can return `application/vnd.restact.ui+json`, a document built from a closed catalog of
node types with no raw-HTML node. A generic client builds its navigation from the discovery
document, which marks such verbs with `role: "view"`. [`presentation-verbs.md`](presentation-verbs.md)
defines the media type and the contract.

## Try it

You need Docker and curl, and optionally jq. The first build compiles the host and both runners, so
it takes a while.

```sh
git clone https://github.com/stackumi/restactd
cd restactd
make docker-build                     # host, example verbs, JavaScript and Python runners
make docker-run PORT=127.0.0.1:8080   # serves http://localhost:8080 until Ctrl-C
```

This mode has no access control, which is why the command binds the published port to loopback;
plain `make docker-run` publishes it on all interfaces. The restactd
[quick start](https://github.com/stackumi/restactd#quick-start) covers building from source and
turning on authentication.

The tour below runs against that server.

```sh
curl -s localhost:8080/.well-known/restact | jq .service   # features, languages, default limits

curl -X POST -H 'Content-Type: text/javascript' \
  --data-binary 'function invoke(input) { return input.toUpperCase(); }' \
  'localhost:8080/v1/modules?verb=text:shout&kind=function&lang=text/javascript'
curl 'localhost:8080/v1/text:shout?input=hello'           # HELLO
curl -X POST 'localhost:8080/v1/text:shout?input=hello'   # 405: a function is called with GET
curl -s localhost:8080/v1/text:shout/meta | jq            # kind, capabilities, networkAccess

curl -X POST localhost:8080/v1/counters/7:increment       # {"count":1} on a fresh host
curl localhost:8080/v1/counters/7                         # {"count":"1"}, written by the verb

curl -X POST -H 'Content-Type: text/javascript' \
  --data-binary 'function invoke(input) { for (;;) {} }' \
  'localhost:8080/v1/modules?verb=text:spin&kind=function&lang=text/javascript'
curl -i localhost:8080/v1/text:spin                       # 429, "restact_code":"cpu-budget"
```

The first call reads the discovery document (draft section Discovery). The upload follows the
reference deployment profile (section Verb declaration), and the `405` and the `/meta` response
come from the method taxonomy (section HTTP Method Semantics). The `counters/{id}` verb is
deployed once and acts on the data of each counter it is called on (sections Verb Resolution and
Object Data Access). The last call is stopped by the compute limit (section Resource Limits).
To write your own verbs, continue with restactd's
[authoring guide](https://github.com/stackumi/restactd/blob/main/docs/authoring-verbs.md).

## Compared with other approaches

Plain REST and OpenAPI-described APIs. REST:ACT keeps methods, status codes, conditional requests
and caching, and adds the `:verb` suffix from AIP-136. It sits at Richardson Level 2 and extends
the uniform interface on purpose, as OData does with its actions and functions. A client that only
does CRUD sees an ordinary REST API, and discovery can point to a generated OpenAPI 3.1 document.
OpenAPI describes an API whose behavior its developers fixed; REST:ACT adds a way to change that
behavior at runtime.

RPC and gRPC. Procedures there are defined in an IDL and compiled into the server. A verb is
addressed off a resource, uses the HTTP method that matches its side effects, reports errors as
RFC 9457 problem details, and may carry a `restact_grpc_code` for clients that expect one. gRPC
has code generation, streaming and a binary wire format, none of which REST:ACT defines.

GraphQL. The client picks the shape of a read at request time, over resolvers the server's
developers wrote. REST:ACT accessor verbs (`:get`, `:list`) play the role of resolvers and can
compose child accessors, but a new shape means deploying a verb. GraphQL needs no deployment for
an ad hoc read, while a REST:ACT function is a cacheable `GET`.

Serverless platforms such as AWS Lambda and Cloudflare Workers for Platforms. On a typical
platform the deploying account owns the function's credentials and bill. A verb is deployed by an
API client, runs as each caller, is charged to that caller, and is addressed by the resource it
works on. Workers for Platforms runs customers' code in a multi-tenant setting; REST:ACT specifies
an open HTTP surface and authority rules for that job, and names such sandboxes as possible
executors. That is a design intent: restactd ships in-process and process isolation only. Function
platforms give outbound network access and any library. A verb has `networkAccess: "none"` unless
the server offers the optional `mediated-egress` call, which goes through an operator allowlist.

Wasm platforms such as Spin and wasmCloud. These also run components with only the interfaces
they are granted. There, the application's developers or platform team build and deploy components
with tools like `spin` and `wash`. REST:ACT is a wire protocol for the clients of an API to
upload components at runtime, bound to objects and run under per-caller authority. It does not
cover packaging, scheduling or multi-host distribution, and its standard interface set is smaller.

MCP. The Model Context Protocol standardizes how an AI application discovers and calls the tools
a server's author exposes. REST:ACT standardizes how a caller installs a new verb. The two
compose: verbsmith serves a host's verbs as MCP tools and its objects as MCP resources, so an
agent can deploy a verb and call it in one session. MCP also covers prompts and a session model
that REST:ACT does not.

The draft draws on OData, AIP-136, JSON:API and the Component Model. The object model follows
LambdaMOO.

## What REST:ACT does not solve

A bug in the WebAssembly runtime can expose host memory, and in-process isolation does not stop
speculative-execution side channels. The draft asks servers to patch runtimes quickly and to use
process or VM isolation for sensitive deployments; restactd offers the former with
`RESTACT_ISOLATION=process`.

The shared budget stops at a server boundary. Preventing call loops across servers is future work.

Consistency is advertised per server rather than mandated. The specification is a `-00` draft with
one implementation.

## Demos and projects

Demos in the restactd repository:

- [`DEMO.md`](https://github.com/stackumi/restactd/blob/main/DEMO.md): an agent writes and deploys a
  verb over MCP against a book library.
- [`demo/tabularasa`](https://github.com/stackumi/restactd/tree/main/demo/tabularasa): a
  presentation-verb application.
- The built-in site's demo page, at `/demos.html` when the server runs with `RESTACT_BUILTIN_SITE=1`
  (`make docker-run` sets it).

<!-- TODO(stackumi/restact-specs#2): hosted demos and recordings -->
*Hosted demos will be listed here.*

Projects built with REST:ACT:

<!-- TODO(stackumi/restact-specs#2): public projects built on REST:ACT -->
*No public projects are listed yet.*

## Specification documents

| Document | Status | Where |
|---|---|---|
| [`draft-byrd-restact-protocol-00.md`](draft-byrd-restact-protocol-00.md) | Normative | This repository |
| [`presentation-verbs.md`](presentation-verbs.md) | Normative | This repository |
| [`registries/`](registries/) | Normative initial contents | This repository |
| [`concepts.md`](concepts.md) | Explanatory | This repository |
| WIT package `rest-act:plugin@0.1.0` | Normative (draft appendix) | [`wit/`](https://github.com/stackumi/restactd/tree/main/wit) in restactd |
| `x-restact` OpenAPI extension schema | Companion schema | [`openapi/`](https://github.com/stackumi/restactd/tree/main/openapi) in restactd |
| Architecture decision records | Explanatory | [`spec/decisions/`](https://github.com/stackumi/restactd/tree/main/spec/decisions) in restactd |

The draft is an individual Internet-Draft with intended category Experimental, on the independent
stream. It is not a standard. The registries' registration policy is in
[`registries/README.md`](registries/README.md).

<!-- TODO(stackumi/restactd#357): link the rendered draft -->

## Implementations and tools

- [`restactd`](https://github.com/stackumi/restactd): the reference server, in Rust on Wasmtime.
- [`restact-conformance`](https://github.com/stackumi/restactd/blob/main/conformance/README.md): a
  black-box test runner for any server, pointed at it with `RESTACT_BASE_URL`. It skips the checks
  for features the server does not advertise.
- [verbsmith](https://github.com/stackumi/restactd/blob/main/mcp/README.md): the MCP bridge that
  serves a host's verbs as tools.
- [`restact-sdk`](https://github.com/stackumi/restactd/tree/main/sdk/rust): a Rust crate for writing
  verbs.
- [Agent plugins](https://github.com/stackumi/restactd/blob/main/plugins/README.md): skills that
  teach coding agents to author and call verbs.

## Contributing

Open an issue or pull request here. Every change to normative text or to a registry needs the
maintainer's approval. A new capability should be optional and advertised through a feature token
rather than added to the mandatory core, with an ADR in `stackumi/restactd` and a registry entry
where it applies.

<!-- TODO(stackumi/restactd#357): BCP 78/79 contribution terms -->

## Rendering the draft

```sh
./render-draft.sh
```

This needs `kramdown-rfc` (a Ruby gem) on `PATH` and `xml2rfc` on `PATH` or in the venv named by
`RESTACT_RFC_VENV`. It writes `draft-byrd-restact-protocol-00.{xml,txt,html}`, which are
gitignored. kramdown-rfc fetches cited references from bib.ietf.org into a gitignored `.refcache/`,
so the first render needs network access. CI pins the tool versions in
[`.github/workflows/render.yml`](.github/workflows/render.yml) and checks relative links with
[`.github/scripts/check-links.py`](.github/scripts/check-links.py).

## License

<!-- TODO(stackumi/restactd#357): add LICENSE -->
This repository has no license file yet.
