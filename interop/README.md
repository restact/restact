# Calling and publishing a verb across servers

A client can call a REST:ACT function without knowing which language it uses
or which server runs it. Publishing a new function takes a few more checks.
Does this server accept uploads? Can it run JavaScript? Who can change code
at this path?

The [recorded test](results.md) used the same script to publish and call a
greeting on restactd and restact-js. [Follow the eight HTTP steps](#the-workflow-as-http)
or use the checklist below to build your own client.

## Try the pantry on both servers

The [pantry walkthrough](../README.md#try-it) uses restactd. To try the same
code on restact-js, [start the Hono example](https://github.com/restact/restact-js#try-it)
and stop before creating the game shelf. Copy the server’s `TOKEN=...` line
into a second terminal as directed there. Keep that token private.

Start at [Stock the pantry](../README.md#stock-the-pantry). Make two changes
to the requests in the README, [recount](../concepts.md#record-a-delivery)
and [pantry view](../presentation-verbs.md).

1. Set `BASE=http://127.0.0.1:8787/restact` instead of the restactd address.
   Keep the `/restact` prefix even for discovery.
2. Add `-H "Authorization: Bearer $TOKEN"` to each curl request to this server.
   Use the new base URL for the donation link too.

When you replace the function’s code, restact-js returns `200 OK` and
restactd returns `204 No Content`. On both servers, the next request to
`/act/pantry:needed` returns `Tomatoes (4), Beans (2)`. The Hono example
starts empty each time. If you restart it, copy the fresh token and create
the pantry again.

## Calling a function someone else deployed

Try these steps first if you’re writing a client or connecting an agent.
The section names refer to the [core draft](../draft-byrd-restact-protocol-00.md).

1. **Read discovery.** Append `/.well-known/restact` to the configured base URL.
   Use the caller’s credential. A verb missing from an anonymous listing may
   be available after sign-in. See “Base URL” and “Discovery”.
2. **Find the route.** Look in `verbs[]` for the entry’s `route`, such as
   `interop:greet`. Fill any `{id}` segment with a concrete object name.
   Check `verb.kind`. A function takes `GET` and an action takes `POST`.
   See “Verb Resolution and Inheritance” and “HTTP Method Semantics”.
3. **Call the function.** A request such as `GET /act/interop:greet?input=Ada`
   passes `Ada` to the function. Append `/act/` and the route to the base URL.
   The route itself has no leading slash or API root. Percent-encode the input
   and keep credentials out of the URL. Every server supports `query-input`.
   See “API root” and “Verb invocation (the bare verb)”.
4. **Read the response.** Check the status and `Content-Type`. A function can
   return plain text, JSON or another declared type. Permission failures
   such as `401` and `403` use Problem Details. See “Errors”.

## Before uploading JavaScript

The [feature registry](../registries/feature-tokens.md) explains the names
in `service.features`. For the deployment in this example, check these first.

| Check | What to look for |
|---|---|
| Upload endpoint | `verb-reference-deployment` and `code-management` advertise `POST /act/modules`. If this profile is unsupported, report the refusal (`404`, `405` or `501`) instead of retrying. |
| Language | Look for `source-languages` and `text/javascript` in `service.acceptedSourceLanguages`. An unsupported language gets `415`. |
| Caller | On a server with authentication, use a credential that can deploy here. Only operators can define, replace or roll back a root verb such as `:greet` or `{id}:greet`. |
| Object | With `service.objectBinding` set to `strict`, create the object first. You must own it and be allowed to write it. An absent object gets `409`. A caller who can read it but lacks permission gets `403`. An omitted binding mode means `implicit`. |
| Audience | With `verb-private-default`, only the owner can run a new verb by default. Use `exec=public` only when everyone should be able to run it. |
| Parameters | Send the source as the body, set both `lang=text/javascript` and `Content-Type: text/javascript`, and use parameters the server supports. An unknown parameter gets `400`. Asking for `fuel` on a host without a per-verb compute limit gets `501`. |

See “Verb declaration (deployment profile)”, “Authorization policy” and
“Verbs at Root Scope” in the core draft, and “Object Binding” in
[Objects and Data](../draft-byrd-restact-objects-00.md). A server that accepts
`text/javascript` calls `function invoke(input)` as the
[guest contract for JavaScript](../registries/source-language-javascript.md)
says. The [Source Languages registry](../registries/source-languages.md) lists
the other languages and their contracts.

## The workflow as HTTP

[`results.md`](results.md) runs these steps with a command-line client and records what each
host answered. Here they are as plain HTTP, for a client of your own. `$BASE` is the base URL,
including any prefix, and `$TOKEN` is a bearer token. Carry the token in a header, never in a URL.

**1. Discover.** Read the feature list and the accepted languages, and check for the tokens in the
table above.

    GET $BASE/.well-known/restact

**2. Create the object.** Skip this step under `implicit` binding.

    PUT $BASE/act/interop
    Authorization: Bearer $TOKEN
    Content-Type: application/json

    {}

**3. Deploy.** The body is the program. With no `exec` parameter the server’s default policy applies.

    POST $BASE/act/modules?verb=interop:greet&kind=function&lang=text/javascript
    Authorization: Bearer $TOKEN
    Content-Type: text/javascript

    function invoke(input) { return "Hello, " + input + "!"; }

**4. Find the new verb.** Use the same credential. Look for `route` set to
`interop:greet` and `verb.kind` set to `function`.

    GET $BASE/.well-known/restact
    Authorization: Bearer $TOKEN

**5. Check the metadata.** Ask about `meta` first. Send the second request
only if `Allow` includes `GET`. The core draft requires `HEAD` wherever a
verb property supports `GET`.

    OPTIONS $BASE/act/interop:greet/meta
    Authorization: Bearer $TOKEN

    GET $BASE/act/interop:greet/meta
    Authorization: Bearer $TOKEN

The response is a JSON object. Compare `route` and `verb` with the discovery
entry from step 4 as seen by a caller who can read the declarations. Fields
specific to a caller, such as `ownedByCaller`, stay out of `meta`. A server
that gates capabilities lists the granted ones in `grants`. It may also
include `owner`, `sourceMediaType` and `limits`. Ignore unknown fields.
See “Verb properties (the program itself)” in the core draft. The
[December test](results.md#workflow) predates these requirements.

**6. Invoke.** The body of the answer is `Hello, Ada!`.

    GET $BASE/act/interop:greet?input=Ada
    Authorization: Bearer $TOKEN

**7. Deploy a public verb.** The same program under another name, with `exec=public`.

    POST $BASE/act/modules?verb=interop:hello&kind=function&lang=text/javascript&exec=public
    Authorization: Bearer $TOKEN
    Content-Type: text/javascript

    function invoke(input) { return "Hello, " + input + "!"; }

**8. Call the public function.** A visitor can now get `Hello, Ada!` without a token.

    GET $BASE/act/interop:hello?input=Ada

These requests show the [recorded workflow](results.md#workflow) with today’s
`/act` paths. The December run used the earlier `/v1` API.
The test used the `restact` client and captured the results without recording
the raw HTTP traffic. For the corresponding interfaces, see the
[WIT package](https://github.com/restact/restactd/tree/f8adf552773d7e8ff44d40391296e6993fdd2cdb/wit)
and the [OpenAPI extension schema](https://github.com/restact/restactd/blob/f8adf552773d7e8ff44d40391296e6993fdd2cdb/openapi/x-restact-extension.schema.json)
at the tested revision.
