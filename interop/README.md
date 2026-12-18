# Deploying and calling a JavaScript function on any host

This guide is for someone writing a client or a second server. It separates what a client needs to
call a function that someone else deployed from what it needs in addition to deploy a JavaScript
function through the reference deployment profile. Each requirement points at the draft section
that defines it. [`results.md`](results.md) records one workflow run unchanged on more than one
host, and how each host did on the core conformance profile.

Drafts are cited by section heading, in the form the drafts use for each other: the "Discovery"
section of the [core draft](../draft-byrd-restact-protocol-00.md). The registries are in
[`registries/`](../registries/README.md).

## Calling a function someone else deployed

| What the client needs | Where it is defined |
|---|---|
| Read the discovery document at `<base>/.well-known/restact`. Under a prefix, the path is `<prefix>/.well-known/restact`. | The "Discovery" section of the [core draft](../draft-byrd-restact-protocol-00.md) |
| `service.features` always lists `query-input`. A function takes its input in the `input` query parameter. | The "Verb invocation (the bare verb)" section of the core draft; [feature tokens](../registries/feature-tokens.md) |
| Find the verb in `verbs[]` by its `route`, which already ends in `:<name>`. `verb.kind` gives the method: `function` is `GET`, `action` is `POST`. | The "Discovery" and "HTTP Method Semantics" sections of the core draft |
| Address the verb as `<base>/v1/<route>?input=<percent-encoded input>`, where `route` is the entry's route. | The "Object collection listing" section of the [objects draft](../draft-byrd-restact-objects-00.md) |
| Send a credential only if the verb's policy asks for one. Discovery is filtered per caller, so a verb missing from an anonymous listing can still exist. Refusals are Problem Details bodies (`401`, `403`). | The "Authorization policy" section (the paragraph on the anonymous principal) and the "Errors" section of the core draft |
| Do not assume the response media type. The draft does not fix it, so a client reads the response `Content-Type`. | The "Verb declaration (deployment profile)" section of the core draft |
| Need no optional feature token to call a function. | The "Conformance and Feature Discovery" section of the core draft |

## Deploying a JavaScript function adds these

| What the client needs | Where it is defined | If it is missing |
|---|---|---|
| `service.features` lists both `verb-reference-deployment` and `code-management`. A server that serves `POST /v1/modules` advertises both. | The "Verb declaration (deployment profile)" section of the core draft (paragraph "Discovering the reference profile"); [feature tokens](../registries/feature-tokens.md) | A refusal of `404`, `405` or `501` means the server does not accept deployment through this profile. Report it to the user as that; do not retry. |
| `service.features` lists `source-languages`, and `text/javascript` is in `service.acceptedSourceLanguages`. | The "Verb code: source and executable" section of the core draft; [source languages](../registries/source-languages.md); [feature tokens](../registries/feature-tokens.md) | `415` (`unsupported-language`) |
| `POST <base>/v1/modules?verb=<route>:<name>&kind=function&lang=text/javascript` with `Content-Type: text/javascript` and the code as the body. Every query parameter must be one the server recognizes. | The "Verb declaration (deployment profile)" section of the core draft | `400` (`invalid-input`) naming the parameter. A server with no per-verb compute limit answers `501` to `fuel`. |
| The program is `function invoke(input)`, and its return value is the response body. | Explanatory text in [concepts](../concepts.md); the `text/javascript` row of [source languages](../registries/source-languages.md) describes the reference runner, not an entry-point contract | A server-defined error |
| A non-anonymous credential once the server has authentication configured. The profile authorizes nobody by itself. | The "Authorization policy" section of the core draft (the paragraph on the anonymous principal); the "Discovering the reference profile" paragraph | `401` |
| Read `service.objectBinding`. A document without it describes `implicit`. Under `strict`, the object the route is bound to must exist before the deploy and the caller must be allowed to write it, so create it first through the data plane (feature `data-plane`). | The "Object Binding" section of the [objects draft](../draft-byrd-restact-objects-00.md); the "Discovery" section of the core draft | `409` (`object-binding`) under `strict` when the object is absent or the caller cannot read it; `403` when the caller can read the object but not write it |
| Know the server's born policy. With `verb-private-default` a new verb runs only for its owner. Pass `exec=public` to open it. | [Feature tokens](../registries/feature-tokens.md); the "Verb declaration (deployment profile)" section of the core draft | The owner can call the verb; anyone else gets `401` or `403` |
| Use an object-bound route. On a server with authentication configured, only an operator subject may define, replace or roll back a verb at root scope (`/:verb`, `{id}:verb`). | The "Verbs at Root Scope" section of the core draft | `403` (`forbidden`) |

The core draft's "Discovery" section requires discovery to carry the accepted source languages and
leaves the schema to the companion OpenAPI extension. The
[x-restact schema](https://github.com/restact/restactd/blob/f8adf552773d7e8ff44d40391296e6993fdd2cdb/openapi/x-restact-extension.schema.json)
names that member `acceptedSourceLanguages`, as does [concepts](../concepts.md).

The `meta` property is recommended, not required, so a client asks with `OPTIONS` before it reads
one. Where a server serves it, the "Verb properties (the program itself)" section of the core draft
fixes the least a client finds: a JSON object with the `route` and `verb` of the verb's discovery
entry, unchanged. It names four optional members, `owner`, `sourceMediaType`, `limits` and
`grants`, and a client ignores any member it does not know. On every verb property, `HEAD` is
served wherever `GET` is.
Beyond that, the `Allow` header of an `OPTIONS` request stays server-defined, so a client must not
depend on it for more than the methods it needs.

## Normative text and the interface description

The WIT package a guest component targets and the schema of the `x-restact` OpenAPI extension are
maintained with the reference server. These links are pinned to the revision the results were
produced on:

- [`wit/`](https://github.com/restact/restactd/tree/f8adf552773d7e8ff44d40391296e6993fdd2cdb/wit),
  package `rest-act:plugin@0.1.0`. The package is not frozen and may still change before the final
  release.
- [`openapi/x-restact-extension.schema.json`](https://github.com/restact/restactd/blob/f8adf552773d7e8ff44d40391296e6993fdd2cdb/openapi/x-restact-extension.schema.json),
  the schema of the `x-restact` extension.

## The workflow, as HTTP

[`results.md`](results.md) runs these steps with a command-line client and records what each
host answered. Here they are as plain HTTP, for a client of your own. `$BASE` is the base URL,
including any prefix, and `$TOKEN` is a bearer token. Carry the token in a header, never in a URL.

**1. Discover.** Read the feature list and the accepted languages, and check for the tokens in the
table above.

    GET $BASE/.well-known/restact

**2. Anchor the route, under `strict` binding only.** Create the object the verb will be bound to.

    PUT $BASE/v1/interop
    Authorization: Bearer $TOKEN
    Content-Type: application/json

    {}

**3. Deploy.** The body is the program. With no `exec` parameter the server's born policy applies.

    POST $BASE/v1/modules?verb=interop:greet&kind=function&lang=text/javascript
    Authorization: Bearer $TOKEN
    Content-Type: text/javascript

    function invoke(input) { return "Hello, " + input + "!"; }

**4. Find it in discovery,** with the same credential. The `verbs[]` entry has route
`interop:greet`, and `kind` `function`.

    GET $BASE/.well-known/restact
    Authorization: Bearer $TOKEN

**5. Ask what the verb's `meta` supports, then read it.** Read it only if `Allow` names `GET`. The
body is a JSON object whose `route` and `verb` equal those of the verb's entry in step 4. Rely on
no other member being present.

    OPTIONS $BASE/v1/interop:greet/meta
    Authorization: Bearer $TOKEN

    GET $BASE/v1/interop:greet/meta
    Authorization: Bearer $TOKEN

**6. Invoke.** The body of the answer is `Hello, Ada!`.

    GET $BASE/v1/interop:greet?input=Ada
    Authorization: Bearer $TOKEN

**7. Deploy a public verb.** The same program under another name, with `exec=public`.

    POST $BASE/v1/modules?verb=interop:hello&kind=function&lang=text/javascript&exec=public
    Authorization: Bearer $TOKEN
    Content-Type: text/javascript

    function invoke(input) { return "Hello, " + input + "!"; }

**8. Invoke it with no credential.** This is the calling-only path: discovery, then one `GET`.

    GET $BASE/v1/interop:hello?input=Ada

These requests follow the drafts. [`results.md`](results.md) uses the `restact` client, which
sends the equivalent requests, and does not capture its wire traffic.
