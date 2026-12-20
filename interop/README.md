# Calling and publishing a verb across servers

Start with what the person using your client wants to do. For the pantry’s
donation list, each choice has a different HTTP request.

| Goal | Request | What to check |
|---|---|---|
| Open the list | `GET /act/pantry:needed` | [Find the function](#calling-a-function-someone-else-deployed) as the person opening it. |
| Add the list | `POST /act/modules` | [Check support and initial access](#before-uploading-javascript), then [declare the function](../README.md#give-the-list-a-url). |
| Edit the rule | `PUT /act/pantry:needed/code` | [Replace just the source](../README.md#change-the-rule-keep-the-link) of an existing local definition. |
| Share the list | `PUT /act/pantry:needed/policy` | [Set the full audience](../concepts.md#sharing-a-verb-and-sharing-authority) for `execute`. Omitted actions keep their settings. |

For code and policy, check `OPTIONS` on the property’s own URL. A method
in `Allow` tells you the site supports it. The caller still needs permission.
If the rule is [inherited](../concepts.md#which-branches-will-see-my-edit),
decide which branches should see the change before saving.

**[Edit code or redeploy?](../draft-byrd-restact-protocol-00.md#editing-an-existing-verb-verb-edit)**
Repeating the upload can replace an existing verb and reset options you
omit. A code edit keeps the existing grants. The new code can still use them differently.
For a first upload that must leave an existing definition alone, require
`verb-conditional-requests` and send `If-None-Match: *` on the upload.

[Try the pantry](#try-the-pantry-on-both-servers) or [follow the eight
requests](#the-workflow-as-http) from the [recorded test](results.md).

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

1. **[Read discovery](../draft-byrd-restact-protocol-00.md#discovery-discovery).**
   Request `GET $BASE/.well-known/restact` with the caller’s credential.
   Sign-in can reveal verbs missing from the anonymous listing.
2. **[Find the route](../draft-byrd-restact-protocol-00.md#verb-resolution-and-inheritance-resolution).**
   Look up `route` in `verbs[]`. Replace each `{id}` with an object name.
   Check `verb.kind`. An `action` takes `POST` and can use your write access.
   If you need a [write limit](write-scope.md), **stop** unless `service.features`
   includes `invocation-write-scope`. A server without it ignores `Restact-Write-Scope`.
3. **[Call the function](../draft-byrd-restact-protocol-00.md#verb-invocation-the-bare-verb-taxonomy).**
   For a `function`, send `GET` to the base URL plus `/act/` and the route,
   as in `GET $BASE/act/interop:greet?input=Ada`.
   Every server supports `query-input`. Percent-encode the input and keep
   credentials out of the URL.
4. **Read the response.** Check the status and `Content-Type`. A function
   can return text, JSON or another declared type.
   [Errors](../draft-byrd-restact-protocol-00.md#errors-errors) such as
   `401` and `403` use Problem Details.

## Before uploading JavaScript

The [feature registry](../registries/feature-tokens.md) explains the names
in `service.features`. For the deployment in this example, check these first.

| Check | What to look for |
|---|---|
| Upload endpoint | `verb-reference-deployment` and `code-management` advertise `POST /act/modules`. If this profile is unsupported, report the refusal (`404`, `405` or `501`) instead of retrying. |
| Language | Look for `source-languages` and `text/javascript` in `service.acceptedSourceLanguages`. An unsupported language gets `415`. |
| Caller | On a server with authentication, use a credential that can deploy here. Only operators can define, replace or roll back a root verb such as `:greet` or `{id}:greet`. |
| Object | With `service.objectBinding` set to `strict`, create the object first. You must own it and be allowed to write it. An absent object gets `409`. A caller who can read it but lacks permission gets `403`. An omitted binding mode means `implicit`. |
| [Audience](../draft-byrd-restact-protocol-00.md#creating-a-verb-verb-create) | With `verb-private-default`, only the owner can read or run a new verb by default. Without it, both are public by default. `exec` controls execution alone. A later policy change can’t undo an earlier disclosure. |
| Parameters | Send the source as the body, set both `lang=text/javascript` and `Content-Type: text/javascript`, and use parameters the server supports. An unknown parameter gets `400`. Asking for `fuel` on a host without a per-verb compute limit gets `501`. |

See the [upload parameters](../draft-byrd-restact-protocol-00.md#the-reference-upload-reference-upload),
[authorization policy](../draft-byrd-restact-protocol-00.md#authorization-policy),
[root verbs](../draft-byrd-restact-protocol-00.md#verbs-at-root-scope-root-scope)
and [object binding](../draft-byrd-restact-objects-00.md#object-binding-object-binding).

A server that accepts `text/javascript` calls `function invoke(input)` as the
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
