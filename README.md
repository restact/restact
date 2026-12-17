# REST:ACT

REST:ACT is an HTTP protocol for adding code to a server at runtime. A client uploads a program,
called a verb, to a path in the server's object tree, and clients call it with an ordinary
request: `GET` for a verb without side effects, `POST` for one with them. The server runs each verb
as a WebAssembly component that can reach only the host interfaces it imports. It runs with the
caller's own permissions, under per-call limits on wall-clock time and memory, and usually on
compute too.

```http
PUT  /act/notes/42                 the object's data
GET  /act/notes/42:wordCount       a function: safe and cacheable
POST /act/notes/42:archive         an action: may change state
GET  /act/notes/42:archive/meta    the verb's own metadata: kind, capabilities, limits
```

This repository is the specification. [`restact/restactd`](https://github.com/restact/restactd)
is the reference server. The normative text is the core Internet-Draft
[`draft-byrd-restact-protocol-00.md`](draft-byrd-restact-protocol-00.md) and the drafts that extend
it ([Specification documents](#specification-documents)), and [`concepts.md`](concepts.md) explains
the model in prose.

Each draft is written as an individual Internet-Draft, intended category Experimental, for the
independent stream. None has been submitted to the IETF yet, and none is a standard.

## The problem

Most HTTP APIs let clients change data and nothing else. The behavior is fixed by the server's
developers, so a client that needs something the API does not offer waits for a release or works
around it.

For example:

- A function that transforms rows in a database needs to live next to the data.
- A bot wants to contribute a tool to a service it does not run.
- The owner of a profile page wants code of their own to run when other people visit it.
- A multiplayer world needs to run the code its users write alongside their content.

Code-writing AI assistants increase the demand for uploaded code and also the chance that it is
wrong or hostile, so the draft assumes every upload is hostile.

The draft makes four rules. A verb is a WebAssembly component, can reach only what it imports,
runs as the caller, and is metered. Most of the rest is optional, and each server advertises which
parts it implements.

## How it works

### Objects, data and verbs

A server holds a tree of objects addressed by path, each with JSON data that plain `GET` and `PUT`
read and write. A verb is attached to a path with a `:name` suffix, and the URL form follows
Google's AIP-136 custom methods. Resolution walks up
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
restactd's [two-caller walkthrough](https://github.com/restact/restactd/blob/main/docs/guides/caller-walkthrough.md)
shows this on a running server: one function, deployed once, returns different records to two users,
because each call runs with the caller's own read permissions.

### Limits and the shared budget

A server enforces wall-clock and memory limits on every call, should also meter compute in a
deterministic unit, and reports a breach of the wall-clock, compute or memory limit as `504`, `429`
or `507`. When verbs call other verbs, the declared call graph is checked, each callee gets at most
the authority of its caller, and the whole call tree draws on one deadline and, where compute is
metered, one budget. Depth,
fan-out and cycles are bounded (`508` for any of the three), and a function may not call an action
(`403 forbidden-side-effect`), so a `GET` stays free of side effects. See the draft's sections on
resource limits and composition.

### Optional features and discovery

The mandatory core is the addressing grammar and verb invocation, capability confinement with
per-invocation limits, the runs-as-caller rule, Problem Details errors, and the discovery
document. Every path is relative to the server's base URL, so a server can own its origin or be
mounted under a prefix inside another application. Everything else, including the object data plane, events, schedules and object queries,
is a feature token in the `service.features` list of `/.well-known/restact`.
Clients do not assume a feature the server does not advertise, and a server answers `501` for a
verb that requires one it lacks. The tokens are listed in
[`registries/feature-tokens.md`](registries/feature-tokens.md).

### Source languages

The language is a media type. On `PUT …:verb/code` the `Content-Type` names it; the reference
deployment profile, `POST /act/modules`, takes it as the `lang` parameter. `application/wasm` runs as it is.
`text/javascript` and `text/x-python` are interpreted by a runner component inside the same sandbox,
so there is no per-upload compilation. The accepted languages are listed in
[`registries/source-languages.md`](registries/source-languages.md) and described in
[`concepts.md`](concepts.md). [`interop/README.md`](interop/README.md) lists what a client needs to
deploy and call a JavaScript function.

### Presentation verbs

A function can return `application/vnd.restact.ui+json`, a document built from a closed catalog of
node types with no raw-HTML node. A generic client builds its navigation from the discovery
document, which marks such verbs with `role: "view"`. Presentation verbs are an optional
extension, specified in REST:ACT Presentation Verbs
([`draft-byrd-restact-presentation-00.md`](draft-byrd-restact-presentation-00.md)), which defines
the media type and the contract. A server that implements it advertises the `presentation-verbs`
feature token.

## Try it

You need git, make, Docker and curl, and optionally jq. The first build compiles the host and both runners, so
it takes a while.

```sh
git clone https://github.com/restact/restactd
cd restactd
make docker-build                     # host, example verbs, JavaScript and Python runners
make docker-run                       # serves http://localhost:8080 until Ctrl-C
```

This mode has no access control, so `make docker-run` publishes the port on loopback only. The
restactd [quick start](https://github.com/restact/restactd#quick-start) covers building from
source, and its [configuration](https://github.com/restact/restactd#configuration) section lists
the authentication settings.

The tour below runs against that server. `counters/{id}:increment` is one of the example verbs
restactd deploys at startup, and object properties are stored as strings, which is why the
verb returns `1` and the stored value reads `"1"`.

```sh
curl -s localhost:8080/.well-known/restact | jq .service   # features, languages, default capabilities and limits

curl -X POST \
  --data-binary 'function invoke(input) { return input.toUpperCase(); }' \
  'localhost:8080/act/modules?verb=text:shout&kind=function&lang=text/javascript'
curl 'localhost:8080/act/text:shout?input=hello'           # HELLO
curl -X POST 'localhost:8080/act/text:shout?input=hello'   # 405: a function is called with GET
curl -s localhost:8080/act/text:shout/meta | jq            # kind, capabilities, networkAccess

curl -X POST localhost:8080/act/counters/7:increment       # {"count":1} on a fresh host
curl localhost:8080/act/counters/7                         # {"count":"1"}, written by the verb

curl -X POST \
  --data-binary 'function invoke(input) { for (;;) {} }' \
  'localhost:8080/act/modules?verb=text:spin&kind=function&lang=text/javascript'
curl -i localhost:8080/act/text:spin                       # 429, "restact_code":"cpu-budget"
```

The first call reads the discovery document (draft section Discovery). The upload follows the
reference deployment profile (section Verb declaration), and the `405` and the `/meta` response
come from the method taxonomy (section HTTP Method Semantics). The `counters/{id}` verb is
deployed once and acts on the data of each counter it is called on (sections Verb Resolution and
Object Data Access). The last call is stopped by the compute limit (section Resource Limits).
To write your own verbs, continue with restactd's
[authoring guide](https://github.com/restact/restactd/blob/main/docs/authoring-verbs.md).

The tour runs with authentication off, so every request comes from the same anonymous caller. To see
whose authority a verb uses, follow restactd's
[walkthrough: one verb, two callers](https://github.com/restact/restactd/blob/main/docs/guides/caller-walkthrough.md).
It downloads a release, starts a server with authentication on, seeds a few library records with
different read policies, and calls the same URL as two users.

## Compared with other approaches

### Plain REST and OpenAPI

REST:ACT keeps methods, status codes, conditional requests and caching, and adds the `:verb`
suffix from AIP-136. It sits at Richardson Level 2 and extends the uniform interface on purpose, as
OData does with its actions and functions. A client that only does CRUD sees an ordinary REST API,
and discovery can point to a generated OpenAPI 3.1 document. OpenAPI describes an API whose
behavior its developers fixed; REST:ACT adds a way to change that behavior at runtime.

### RPC and gRPC

Procedures there are defined in an IDL and compiled into the server. A verb is addressed off a
resource, uses the HTTP method that matches its side effects, reports errors as RFC 9457 problem
details, and may carry a `restact_grpc_code` for clients that expect one. gRPC supplies code
generation, bidirectional streaming calls and a binary wire format, which the draft leaves out of
scope.

### GraphQL

The client picks the shape of a read at request time, over resolvers the server's developers
wrote. REST:ACT accessor verbs (`:get`, `:list`) play the role of resolvers and can compose child
accessors, but a new shape means deploying a verb. An ad hoc GraphQL read needs no deployment,
while a REST:ACT function is a cacheable `GET`.

### Serverless platforms

On AWS Lambda or Cloudflare Workers for Platforms the deploying account typically owns the
function's credentials and bill. A REST:ACT verb is deployed by an API client, runs as each
caller, is charged to that caller, and is addressed by the resource it works on. Workers for
Platforms runs customers' code in a multi-tenant setting, and REST:ACT specifies an open HTTP
surface and authority rules for that job. The draft allows such sandboxes as executors; restactd
ships in-process and process isolation only. A function platform gives code outbound network
access and any library. A verb gets no socket interface; with the optional `llm-connector` feature
it can ask the server for one bounded model completion through an owner-governed connector, and
its descriptor then reports `networkAccess: "outbound"`. That feature is specified in REST:ACT
Connectors ([`draft-byrd-restact-connectors-00.md`](draft-byrd-restact-connectors-00.md)).

### Wasm platforms

Spin and wasmCloud also run components with only the interfaces they are granted. There, the
application's developers or platform team build and deploy components with tools like `spin` and
`wash`. REST:ACT is a wire protocol for the clients of an API to upload components at runtime,
bound to objects and run under per-caller authority. Packaging, workload placement and multi-host
distribution belong to those platforms, and their standard interface sets are larger.

### MCP

The Model Context Protocol standardizes how an AI application discovers and calls the tools a
server's author exposes. REST:ACT standardizes how a caller installs a new verb. The two compose:
the `restact mcp` bridge serves a host's verbs as MCP tools and its objects as MCP resources, so
an agent can deploy a verb and call it in one session. Prompts and a session model are part of
MCP and outside REST:ACT.

The draft draws on OData, AIP-136, JSON:API and the Component Model.

## What REST:ACT does not solve

A bug in the WebAssembly runtime can expose host memory, and in-process isolation does not fully stop
speculative-execution side channels. The draft asks servers to patch runtimes quickly and to use
process or VM isolation for sensitive deployments; restactd offers process isolation with
`RESTACT_ISOLATION=process`.

The shared budget stops at a server boundary. Preventing call loops across servers is future work.

How a verb's writes commit, per key or all at once per call, is advertised per server rather than mandated. The specification is a `-00` draft with
one implementation.

## Demos

Demos in the restactd repository:

- [`DEMO.md`](https://github.com/restact/restactd/blob/main/DEMO.md): an agent writes and deploys a
  verb over MCP against a book library.
- [One verb, two callers](https://github.com/restact/restactd/blob/main/docs/guides/caller-walkthrough.md): the same
  function, called by two users, answers each from the records that user may read.
- [The playground](https://github.com/restact/restactd/tree/main/examples/playground): a static page that lists what
  a server advertises and deploys, invokes and edits JavaScript and Python verbs (`make run` and `make playground`).

## Specification documents

| Document | Status | Where |
|---|---|---|
| [`draft-byrd-restact-protocol-00.md`](draft-byrd-restact-protocol-00.md) | Normative | This repository |
| [`draft-byrd-restact-presentation-00.md`](draft-byrd-restact-presentation-00.md) | Normative, optional extension | This repository |
| [`draft-byrd-restact-connectors-00.md`](draft-byrd-restact-connectors-00.md) | Normative, optional extension | This repository |
| [`draft-byrd-restact-objects-00.md`](draft-byrd-restact-objects-00.md) | Normative, optional extension | This repository |
| [`draft-byrd-restact-events-00.md`](draft-byrd-restact-events-00.md) | Normative, optional extension | This repository |
| [`draft-byrd-restact-delegation-00.md`](draft-byrd-restact-delegation-00.md) | Normative, optional extension | This repository |
| [`draft-byrd-restact-mcp-00.md`](draft-byrd-restact-mcp-00.md) | Normative, optional extension | This repository |
| [`draft-byrd-restact-http-verbs-00.md`](draft-byrd-restact-http-verbs-00.md) | Normative, optional extension | This repository |
| [`registries/`](registries/) | Normative initial contents | This repository |
| [`concepts.md`](concepts.md) | Explanatory | This repository |
| WIT package `rest-act:plugin@0.1.0` | Normative (draft appendix) | [`wit/`](https://github.com/restact/restactd/tree/main/wit) in restactd |
| `x-restact` OpenAPI extension schema | Companion schema | [`openapi/`](https://github.com/restact/restactd/tree/main/openapi) in restactd |
| Architecture decision records | Explanatory | [`spec/decisions/`](https://github.com/restact/restactd/tree/main/spec/decisions) in restactd |

The registries' registration policy is in [`registries/README.md`](registries/README.md).

<!-- TODO(restact/restactd#357): link the rendered draft -->

### Cross-references

A draft cites a section of another draft by its heading, never by its number, in the form
`the "<Heading>" section of {{TAG}}`. `TAG` is the reference that the citing draft declares for
the other document: `RESTACT` for the core protocol draft, `RESTACT-PRESENTATION` for REST:ACT
Presentation Verbs, and `RESTACT-OBJECTS`, `RESTACT-EVENTS`, `RESTACT-DELEGATION`,
`RESTACT-CONNECTORS`, `RESTACT-MCP` and `RESTACT-HTTP-VERBS` for the Objects and Data, Events,
Identity and Delegation, Connectors, Model Context Protocol Facet, and HTTP Verbs extensions. A draft cites one of its own sections by its anchor, `{{anchor}}`. The core protocol
draft and the extensions taken out of it keep their explicit anchors unique among themselves, so a
section that moves from one to another keeps its anchor; only the anchors of the standard sections
every draft carries (introduction, terminology, security, IANA) repeat. The core cites an extension
only informatively, and an extension cites the core normatively. `check-xrefs.py` (below) checks
that every reference resolves. It checks the presentation draft against itself only.

## Implementations and tools

- [`restactd`](https://github.com/restact/restactd): the reference server, in Rust on Wasmtime.
- [`restact-conformance`](https://github.com/restact/restactd/blob/main/conformance/README.md): a
  black-box test runner for any server, pointed at it with `RESTACT_BASE_URL`. It skips the checks
  for features the server does not advertise.
- [`restact mcp`](https://github.com/restact/restactd/blob/main/cli/docs/mcp/README.md): the MCP
  bridge in the `restact` client, which serves a host's verbs as tools.
- [`restact-sdk`](https://github.com/restact/restactd/tree/main/sdk/rust): a Rust crate for writing
  verbs.
- [Interoperability results](interop/results.md): one JavaScript verb deployed and called by the
  same script on more than one host, with each host's core conformance reported separately from
  whether the workflow worked.
- [Agent plugins](https://github.com/restact/restactd/blob/main/plugins/README.md): skills that
  teach coding agents to author and call verbs.

## Contributing

Open an issue or pull request here; [CONTRIBUTING.md](CONTRIBUTING.md) says how a clarification,
a wire change or a new optional feature is proposed and decided, and how a disagreement between
implementations is settled. Report a vulnerability privately through GitHub's private
vulnerability reporting (this repository's Security tab), not in a public issue. If you cannot use
GitHub, email security@restact.org. Every change to normative text or to a registry needs a
maintainer's approval. A new capability should be optional and advertised through a feature token
rather than added to the mandatory core, with an ADR in `restact/restactd` and a registry entry
where it applies.

Contributions are accepted under the repository's licence, CC BY 4.0. Every commit must carry a
`Signed-off-by:` line certifying the [Developer Certificate of Origin 1.1](https://developercertificate.org/)
(`git commit -s` adds it). By contributing a change to an Internet-Draft you also agree that it may
be submitted to the IETF as part of that draft, under BCP 78 and BCP 79 and the IETF Trust's Legal
Provisions.

## Rendering the drafts

```sh
( set -e; for d in draft-*.md; do ./render-draft.sh "$d"; done )   # every draft, stopping at the first failure
./render-draft.sh draft-byrd-restact-presentation-00.md            # one draft
```

This needs `kramdown-rfc` (a Ruby gem) on `PATH` and `xml2rfc` on `PATH` or in the venv named by
`RESTACT_RFC_VENV`. It writes `<docname>.{xml,txt,html}` next to the source, and those are
gitignored. kramdown-rfc fetches cited references from bib.ietf.org into a gitignored `.refcache/`,
so the first render needs network access.

The protocol draft currently renders with xml2rfc warnings, about long lines and wide artwork and
tables. CI fails only on errors.

CI pins the tool versions in [`.github/workflows/render.yml`](.github/workflows/render.yml) and runs
two checks you can run yourself from the repository root:

```sh
python3 .github/scripts/check-links.py   # every relative link points at an existing file (anchors are not checked)
python3 .github/scripts/check-xrefs.py   # {{...}} references, section citations, registry cells
```

`check-xrefs.py` needs PyYAML (`pip install pyyaml`).

## License

The text in this repository (the drafts, the concepts and presentation-verb documents, and the
registries) is licensed under the [Creative Commons Attribution 4.0 International License](LICENSE)
(CC BY 4.0).

The Internet-Drafts are written for submission to the IETF. A submitted draft is also subject to
[BCP 78](https://www.rfc-editor.org/info/bcp78) and [BCP 79](https://www.rfc-editor.org/info/bcp79)
and to the IETF Trust's Legal Provisions Relating to IETF Documents, whose notices the rendered
drafts carry (`ipr: trust200902`).
