# Calling and publishing a verb across servers

Use this guide to build a client that works with different REST:ACT servers.
Suppose someone opens a team report at `/act/team:report` and wants to
change the calculation. The URL tells you where to run the report.
Before saving an edit, check whether other teams share the program behind it.

| Goal | Request | What to check |
|---|---|---|
| Open a link | `GET /act/team:report` | [Find the function](#calling-a-function-someone-else-deployed) as the person opening it. |
| Add a feature | `POST /act/modules` | [Check support and initial access](#before-uploading-javascript), then [declare the function](../README.md#give-the-list-a-url). |
| Edit the program | `PUT /act/team:report/code` | [Replace the source](../README.md#change-the-rule-keep-the-link) of the intended definition. |
| Restore a version | `PUT /act/team:report/code` or `POST …/rollback` | [Use saved source or server history](#restoring-an-earlier-program). |
| Resume shared edits | `DELETE …/code` | [Check which rule would take over](#finding-the-rule-behind-a-link) before removing a local definition. |
| Share it | `PUT /act/team:report/policy` | [Set the full audience](../concepts.md#sharing-a-verb-and-sharing-authority) for `execute`. Omitted actions keep their settings. |

For code and policy, check `OPTIONS` on the property’s own URL. A method
in `Allow` tells you the site supports it. The caller still needs permission.
Before saving, [find the rule behind the link](#finding-the-rule-behind-a-link).

**[Edit code or redeploy?](../draft-byrd-restact-protocol-00.md#editing-an-existing-verb-verb-edit)**
If you’re only changing the program, edit its code. A new upload can
replace the verb and reset options such as its execution identity.
Both operations preserve recorded capability decisions unless you explicitly
change them during deployment. New code can still use those grants differently.
If you only want to add a missing feature, use a [create-only upload](#before-uploading-javascript).

[Try the pantry](#try-the-pantry-on-both-servers) or [follow the eight
requests](#the-workflow-as-http) from the [recorded test](results.md).

If someone else can edit the function, [check which answers the site
will accept](../USAGE-CONSTRAINTS.md#a-working-recipe-with-existing-verbs).
The [game club experiment](usage-constraints/README.md) compares what
happens when a reader calls the editable function directly or through
a function the club controls.

## Try the pantry on both servers

The [pantry walkthrough](../README.md#try-it) uses restactd. To try the same
code on restact-js, [start the Hono example](https://github.com/restact/restact-js#try-it)
and stop before creating the game shelf. Copy the server’s `TOKEN=...` line
into a second terminal as directed there. Keep that token private.

Start at [Stock the pantry](../README.md#stock-the-pantry). Make two changes
to the requests in the README, [recount](../concepts.md#record-a-delivery),
[second list](../concepts.md#what-can-we-spare) and [pantry view](../presentation-verbs.md).

1. Set `BASE=http://127.0.0.1:8787/restact` instead of the restactd address.
   Keep the `/restact` prefix even for discovery.
2. Add `-H "Authorization: Bearer $TOKEN"` to each curl request to this server.
   Use the curl commands to open the list. A browser tab won’t send
   your terminal’s token.

When you replace the function’s code, restact-js returns `200 OK` and
restactd returns `204 No Content`. On both servers, the next request to
`/act/pantry:needed` returns `Tomatoes (4), Beans (2)`. After you
[update the inventory](../README.md#change-the-count-keep-the-rule),
the same request returns `Tomatoes (4)`. The Hono example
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

## Finding the rule behind a link

Consider two offices that share a holiday calendar. The Paris team wants
its own date format. Reading code follows inheritance. Writing code targets the exact path
you name. To [choose where to save](../concepts.md#which-branches-will-see-my-edit),
check `route` in the response to `GET /act/offices/paris:holidays/meta`.

| `route` | Where to read and edit that definition |
|---|---|
| `offices/paris:holidays` | `/act/offices/paris:holidays/code` |
| `offices:holidays` | `/act/offices:holidays/code` |
| `offices/{id}:holidays` | `/act/offices/%7Bid%7D:holidays/code` |

Keep the site’s base URL prefix. A `GET …/code` response can also
identify shared code in `Content-Location`.
A server can omit that header or lack `meta`. If you can’t identify the
definition, ask the editor to choose a known target. Identical source
and matching entity tags don’t prove a definition is local.

To give Paris its own rule, save it at `/act/offices/paris:holidays/code`.
You need permission to add verbs to Paris and to read the shared code.
Your copy keeps the link working on `GET` for the same people, and you own it.
[The rules for an override](../draft-byrd-restact-protocol-00.md#overriding-an-inherited-verb-by-saving-code-code-override)
say what it keeps. A `409` means the shared rule has authority a code save can’t carry.
Then [upload a new function](#before-uploading-javascript)
with `verb=offices/paris:holidays` and `kind=function`.
A create-only upload checks for an existing definition at that
exact path. An inherited rule doesn’t block creation.

**Going back to sharing.** First confirm that Paris has its own
definition. Check the [next matching rule](../draft-byrd-restact-protocol-00.md#verb-resolution-and-inheritance-resolution)
and its permissions. A pattern like `offices/{id}:holidays` can take
precedence over `offices:holidays`. If you can’t establish what readers
will get, keep the local definition. After removal, check Paris’s
`/meta` again and open the calendar as an intended reader.

For an edit or removal with `verb-conditional-requests`, send
`If-Match` with the tag from the chosen definition’s `/code`.
That check covers the code you replace or remove. A shared rule or
its policy can change independently.

## Restoring an earlier program

First [identify the definition](#finding-the-rule-behind-a-link) and review
its current code. With a saved copy, send the earlier source to that
definition’s `/code` using `PUT` and the source’s media type.

With `verb-history`, a caller with `write` access can instead look up
earlier versions using `GET /act/team:report/history`. Check that
`OPTIONS /act/team:report/rollback` lists `POST` in `Allow`.

Two different versions matter when you restore from history.

| Question | What to send with `POST /act/team:report/rollback` |
|---|---|
| Which program do I want back? | In the JSON body, copy `sha256` from the chosen `history` entry. Include `sourceSha256` and `sourceMediaType` exactly when present. A `409` for a missing entry means you need to check history again. |
| Which program am I willing to replace? | With `verb-conditional-requests`, send the `ETag` from the current `GET …/code` in `If-Match`. On `412`, review the new code before deciding whether to proceed. |

The same `If-Match` check applies to restoring a saved copy with `PUT`.
Without `verb-conditional-requests`, coordinate with other editors. An old
version can still be in history after someone else has changed the program.

## Before uploading JavaScript

To **try a new function privately without replacing an existing one**,
read `GET $BASE/.well-known/restact` with the uploader’s credential.
Check both [tokens](../registries/feature-tokens.md) in `service.features`.

| Goal | What the client checks before sending code |
|---|---|
| Keep the first version private | Look for `verb-private-default` on a site with sign-in. Leave `exec` unset. Only the owner starts with permission to run, read or edit the verb. |
| Create only | Send `If-None-Match: *` on `POST /act/modules`. A server that advertises `verb-conditional-requests` honours it. Another server may answer `400` and deploy nothing. If an existing definition would be replaced, an otherwise authorized request gets `412` and changes nothing. |
| Replace only what I read | Send the member `deploymentTag` from `GET …/meta` in `If-Match` on `POST /act/modules`. A server that advertises `verb-conditional-deployment` honours it, and answers `412` if the verb has changed. Another server may answer `400` and deploy nothing. |

If either protection is missing, keep this draft local. A private verb
can be absent from the caller’s listing, and a lookup can’t reserve a
name. Setting `exec=owner` controls execution alone. Changing policy later
can’t undo an earlier disclosure.

**Can this site run the program?** Check these details for any
[reference upload](../draft-byrd-restact-protocol-00.md#the-reference-upload-reference-upload).

| Check | What to look for |
|---|---|
| Endpoint | `verb-reference-deployment` and `code-management` advertise `POST /act/modules`. Report an unsupported profile (`404`, `405` or `501`) without retrying. |
| Language | Look for `source-languages` in `service.features` and `text/javascript` in `service.acceptedSourceLanguages`. An unsupported language gets `415`. |
| Caller | Use a credential that can deploy here. On a site with authentication, only operators can define, replace or roll back [root verbs](../draft-byrd-restact-protocol-00.md#verbs-at-root-scope-root-scope) such as `:greet` or `{id}:greet`. |
| [Object](../draft-byrd-restact-objects-00.md#object-binding-object-binding) | With `service.objectBinding` set to `strict`, create the object first. You must own it and be allowed to write it. An absent object gets `409`. A caller who can read it but lacks permission gets `403`. An omitted mode means `implicit`. |
| Parameters | Send source in the body. Set both `lang=text/javascript` and `Content-Type: text/javascript`. An unknown parameter gets `400`. Asking for `fuel` without per-verb compute limits gets `501`. |

The [pantry function](../README.md#give-the-list-a-url) also needs
`object-data-read` and an `object` grant to read stock. The
[JavaScript contract](../registries/source-language-javascript.md)
defines `invoke(input)` and `obj.get`. See the [Source Languages registry](../registries/source-languages.md)
for other languages.

## The workflow as HTTP

[`results.md`](results.md) runs these steps with a command-line client and records what each
host answered. Here they are as plain HTTP, for a client of your own. `$BASE` is the base URL,
including any prefix, and `$TOKEN` is a bearer token. Carry the token in a header, never in a URL.

This test uses fresh names and code that can be public. It makes no
assumption that either service supports private or create-only uploads.

**1. Discover.** Check the upload endpoint and accepted languages.

    GET $BASE/.well-known/restact

**2. Create the object.** Skip this step under `implicit` binding.

    PUT $BASE/act/interop
    Authorization: Bearer $TOKEN
    Content-Type: application/json

    {}

**3. Deploy.** The body is the program. On a signed-in service with private defaults, omit `exec` to keep the new verb’s execution and source private to its owner.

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

**7. Let anyone run the verb.** Upload the same program under another name
with `exec=public`. The [default for reading the code](../draft-byrd-restact-protocol-00.md#creating-a-verb-verb-create)
still applies.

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
