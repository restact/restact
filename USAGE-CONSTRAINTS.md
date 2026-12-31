# REST:ACT usage constraints

A game club wants members to choose how to rank games. The club still needs
to make sure each reader sees only games they’re allowed to play. Where
should that check run if a member can replace the ranking code at any time?

**For a preview the club controls**, both servers can validate the answer
in a [separate function](#a-working-recipe-with-existing-verbs). That protects
the preview. Anyone who can call the editable function directly can still
get a different answer.

**For a guarantee at the editable address**, an application can
[register rules at startup](#what-the-site-configures). The
[comparison and test map](interop/usage-constraints/README.md#how-to-test-an-implementation)
show what we tried on restact-js from source and on restactd, including
the v0.1.0-rc.4 pre-release. Compare the
[shared contract](#shared-contract-for-embedding-applications) with
[the limits of each host](#registration-api).

This document specifies the behavior the two embedding libraries aim
to share. It adds no REST:ACT protocol requirement, discovery token,
deployment field or WIT interface. Clients cannot infer a check from
discovery or an output schema.

The [design principles](PRINCIPLES.md) distinguish editing code
from changing access or sharing. The same distinction applies to
deciding which results a site accepts.

## What may an editable function return?

**Let someone change how a decision is made while the site controls
which answers it will accept.** A club member can invent a ranking
algorithm. The club can promise that every suggestion is a game on the
shelf that the reader may see.

This is a choice for the site. A virtual world in the tradition of
LambdaMOO or Second Life might invite people to invent entirely new
objects and behavior, with community rules and moderation. A club
might restrict recommendations and leave other functions open.
Any protocol support should be optional for servers to implement and
optional to use on a supporting server. Leave ordinary verbs unchanged.
Once a site requires a check, a server that cannot perform it must
refuse to serve the unchecked result.

A site operator can’t review tomorrow’s edits in advance.
The sandbox, permissions and resource limits bound what that code can
read, change and consume. A result check adds a bound on what the
function at one address may answer. The operator reviews the check once
and does not have to review each new version of the program behind it.

### Three ways to check the answer

| Level | What the site can require | Example |
|---|---|---|
| 1. Fixed schema | A result has a particular shape and allowed values. | Return at most five distinct IDs from a fixed list. |
| 2. Selection from data | Every returned ID belongs to a set the site supplies for this call. | Rank games available to this reader tonight. |
| 3. Trusted validator | A separately controlled function checks a rule that depends on the result as a whole. | The games together must fit into the club’s two hours. |

We tested plain JSON functions. The contract also covers [actions](#actions),
whose effects may happen before a result is rejected.

Even a valid choice between two games can reveal a bit of private data.
Limit what the program can read independently of what it can return.

## A working recipe with existing verbs

**Give the member the ranking decision. Keep the final check with the club.**
The club owns `shelf:suggest`. With strict object binding the member owns
a separate object and its `rules:rank` function. Neither needs permission to
edit the other's code.

1. The reader calls `shelf:suggest`. It reads the games available to this
   reader, saves that list for this call and passes a copy to `rules:rank`.
2. The member's function ranks the candidates. It needs no object access
   or permission to call other functions. For example, a member who wants
   to play shorter games first can write this function.

   ```js
   function invoke(input) {
     return JSON.parse(input)
       .sort((a, b) => a.minutes - b.minutes)
       .map(game => game.id);
   }
   ```

3. The club's function checks the returned IDs against its own copy.
   It accepts up to five distinct IDs or rejects the entire answer.
   The preview looks up the cards from trusted data and controls the
   error message. It never displays arbitrary text from the helper.

Passing candidates as input is the level 2 recipe. A reader can send a
made-up list directly to `rank`, so the club always builds its own list.
The [tested function](interop/usage-constraints/experiment.mjs) also
shows how to use a fixed list or add a duration check. If Kites takes 45
minutes and Red Moon takes 90, both can be eligible individually. Only
the duration check rejects the pair for a two-hour meeting.

## What the experiment taught us

- **An output description is useful to readers.** Both servers returned
  `[1]` directly from a helper that declared an array of strings.
  Keep [`verb-schemas`](draft-byrd-restact-protocol-00.md#descriptions-and-schemas-deployment-documentation)
  descriptive. The club's check caught that response.
- **A private helper can break the feature.** Under ordinary
  [composition](draft-byrd-restact-protocol-00.md#composition-composition)
  the reader needs execute permission on the child. Even a host-provided
  caller lost access when we made the child owner-only. When public, the
  child returned invented IDs both directly and through another function.
- **The member's editing path matters.** With strict binding, verb write
  permission alone did not let a member edit a verb on the admin's shelf.
  On an editable definition, replacing the source preserved denied object
  access. A full redeploy could enable it. A site promising an immutable
  grant limit has to control redeployment too.
- **The address matters.** Replacing, restoring, removing and recreating
  the helper never made the checked preview accept an invalid ID. A
  more specific definition at `shelf/branch:suggest` could return
  different data. The original address stayed protected.

## Decision for the example

Use the existing recipe. For a public preview, keep the runtime private
behind a gateway that exposes the exact checked operation. Keep reader
credentials on the server and allow edits only to the intended source.
The experiment modeled one preview route in memory. A real gateway still needs its own
routing, permission and isolation tests.

## When the editable address itself needs the guarantee

A second use case changes the decision. A page, a second verb and an
independent client all call the member's editable function directly.
Adding a wrapper only protects callers who use it.

**The embedding API lets a site require every result at an address,
and below it, to pass its own checks before any caller receives it.**

In the [comparison](interop/usage-constraints/README.md#what-ran),
the site registers a rule on `club/rules:pick` before anyone uploads
code. The member can replace the code there. Suppose the new version
just returns the IDs in its input.

```js
function invoke(input) {
  return JSON.parse(input).ids;
}
```

A member and a reader both submit `{"ids":["night-ferry"]}`. Only the
member has access to that game. The site uses the identity of the
original caller to choose an eligible list independently of the input.
The member gets the game ID. The reader gets a refusal. A parent
function can catch that refusal and offer a fallback.

The same rule follows `:pick` to child addresses, even where there
is no stored object or a different definition answers. It leaves the
parent `club:pick` and the sibling `club/rules:other` alone. The
[earlier prototypes](interop/usage-constraints/README.md#checking-the-editable-address-itself)
checked only the exact address.

A check does not limit what a program can read. Keep the trusted card
renderer and the grant limits. Register a check for each function whose
answer visitors see, since a parent can rework a child's checked answer.

### Broad checks

The club's rule defines valid answers for one function. Other rules list
forbidden content, so they can cover a whole site. The club
might refuse any answer that contains a word from a list, or ask a
moderation model whether an answer looks malicious. Both can sit above
the ranking rule. An answer then has to satisfy all three.

A model reads text that an attacker may have written to persuade it.
Use it in addition to rules on shape and permissions, never in place of
them. It also adds delay and cost to each call and sends the answer to
whoever runs the model.

### When the catalog changes

The club can keep the list in an ordinary object, `lineup`, with
owner-only writes. The member can edit `club/rules:live` without gaining
write access to the list. The site reads `lineup.games` with the original
caller's permissions. If the caller cannot read the list, the call fails.
An authorized empty list is a valid input.

The editable function gets a copy of just the IDs and durations. For
this address the site supplies the entire input, so a visitor who submits
a made-up list cannot change the candidates. The function can use the
same shortest-first code as the ordinary wrapper. The site checks the
answer against the list it saved, even if the guest modifies its copy.

**Access is decided when this function reads the list.** In the
[live catalog test](interop/usage-constraints/README.md#what-ran),
the administrator removes a game and revokes the reader's access while
ranking is paused. With a native pause probe on each server, the
pending call returned both games.
The next call saw the revocation, even with the prior ETag. The isolated
worker comparison changed access between calls.

The snapshot covers one invocation. Other functions in the same call
tree can see later changes. A site requiring immediate withdrawal would
need an additional check before release.

### When to consider a protocol extension

A site that controls the public entry point can use the wrapper. A
site that promises the same result checks to direct callers would need
the host API or equivalent controls. Consider a portable extension if
a club needs to transfer its function to another host and require proof
that the new host will enforce the same rule before activating it.

## Shared contract for embedding applications

**A covered address returns a result that every applicable check accepted,
or it returns a failure.** The contract applies to the server delivering
that result. A parent can catch a failure and make its own decision.

| Decision | Behavior |
|---|---|
| Who sets the rules? | The embedding application at startup. A verb upload, policy change or source edit cannot add, replace or remove one. |
| What if nothing covers the address? | Use ordinary invocation. On a server without this facility the application must use a wrapper or decline to expose a route that requires a check. |
| Whose identity and permissions count? | The original request principal, including roles, groups, scopes and claims. Hooks can inspect it, and a catalog read uses its permissions. A parent switching to its owner cannot expand this read. When the server starts the call tree, as for a schedule, this is the registrant [limited to its subject](draft-byrd-restact-protocol-00.md#authority-limited-to-a-subject-attenuation). Ordinary execution and composition permission checks still apply. |
| What happens to the caller's input? | A `prepare` hook behaves as a wrapper that the site provides around the uploaded code. The host validates the request as usual. Preparation then either leaves the input alone or replaces all of it. A site that replaces it should tell callers that this function ignores their input. |
| How long is a decision valid? | One result. Two calls from the same parent are checked separately. The host never caches an approval. A hook whose verdict depends only on the content may remember it. |
| What can the guest change? | Its own copy of the input and its proposed result. The saved data and the hooks stay with the host. |

### What a registration covers

| Scope | Covers |
|---|---|
| `route: "club/rules:pick"` | `:pick` at `club/rules` and at every address below it. |
| `under: "club/rules"` | Every function and action, whatever its name, and every stored object and event topic, at `club/rules` and below. |
| `under: "/"` | The whole site. |

Coverage follows the canonical address in the request, independent of the
[definition selected by resolution](draft-byrd-restact-protocol-00.md#verb-resolution-and-inheritance-resolution).
It includes addresses that inherit their code, override it or have no
stored object. Without that, anyone could reach the code of a checked
function at `club/rules/anything:pick`, because resolution walks up from
the address and needs no object there. Paths match by whole segments, so
`club` does not cover `clubhouse`. The parent `club:pick` and the
sibling `club/rules:other` stay outside `route: "club/rules:pick"`.

Someone who overrides `:pick` below that point with a function that
returns something else gets refusals. The site can register the rule
lower down instead.

### Three kinds of hook

- **`prepare`** runs before the function and returns the rule for its
  answer. It can read a catalog and replace the input. It applies to plain
  JSON functions and needs a `route`.
- **`check`** looks at a result and accepts or refuses it. It works with
  either scope.
- **`filter`** looks at a result and may return a changed one. It works
  with either scope.

A registration has one scope and one hook. Several can cover the same
result:

1. Every covering `prepare` runs before the guest. If more than one
   supplies an input, the closest wins.
2. After the guest returns, the filters run.
3. Every covering `check`, and the predicate from every `prepare`, judges
   the filtered result. All of them must accept.

Within a step, the deepest path goes first. At the same path `route` goes
before `under`, and then registration order applies. The first refusal
ends the step. A specific shape check therefore refuses a bad answer
before a site-wide model has to read it. Adding a check can only make a
site stricter.

### What a check sees

| Kind of result | Includes |
|---|---|
| Function | The answer of a direct call, a composed call, an MCP tool or an asynchronous operation, whatever its media type. |
| Error | The code and message that a verb raised or passed on, or that the host gave when it refused something the verb set. |
| Object | The stored representation in a plain read or an MCP object tool, treated as the answer of a built-in `:get`. |
| Listing | Each object whose stored values a listing returns or compares with a filter. |
| Response | The body, status and headers of a [custom HTTP verb](draft-byrd-restact-http-verbs-00.md), including its own error responses. |
| Action | The answer of an action. |
| Event | The name and payload of each event sent to a client. The host leaves a refused event out of the stream. |

A `check` covers every kind its host serves. If a host serves a kind but
cannot show it to checks yet, it refuses to start until the registration
names that kind in `skip`. It asks only for kinds the scope can reach, so a
check on `club/rules:pick` need not name stored objects. A site can also
skip a kind by choice. The names
are `errors`, `objects`, `listings`, `responses`, `actions` and `events`.
Functions cannot be skipped. The answer of a custom HTTP verb is always a
response, even if the verb is an action. If the verb raises an error
instead of answering, the result is an error.

The uploader chooses which kind of verb to deploy. Skipping a kind lets
anyone who can deploy under that scope return unchecked answers with it.

Verbs that the application provides itself are covered like uploaded ones,
since they may pass on uploaded content. A filter makes no promise, so a
host only documents the kinds it filters.

Each result has its `kind`, `bytes` and `mediaType`, and a `value` if it is
JSON. The kinds are `function`, `error`, `object`, `response`, `action` and
`event`. A listed object is an `object`. JSON means `application/json`,
`text/json` or any `+json` type. An error also has its `code` and `message`.
Its bytes are the message as `text/plain; charset=utf-8`. A response also
has its `status` and `headers`, which map lower-case names to the values the
verb set. If the host replaces one of these values, the hook sees what is
sent, such as a `Content-Disposition` forced to `attachment`. The host need
not show what it adds itself, such as `private` in `Cache-Control`. The
content type is only in `mediaType`. An event also has its `name`. Its bytes
are the payload as the client gets it, its type is `application/json`, and
its `strings` start with the name. Its `route` is the topic's path. Frames
the host writes about the stream itself are not judged.

The declared type decides, not the bytes. If a verb declares no type, the
result's `mediaType` is `application/octet-stream`. It has no `value`, even
if the body parses as JSON, and `strings` holds a UTF-8 body as written,
JSON escapes included. The same holds over MCP: the client gets that body as
text and never as a decoded value, so it receives what the check read. A
check that needs the decoded words can refuse this type. A type the verb
sets as it answers counts as declared. So does a default that the server
shows in the verb's descriptor, such as `application/json` for a script.

An action or a response may have no body. It is then judged without a
`value`, whatever its declared type. A JSON function with no body is a
malformed answer.

Each result also has `strings`, the list of text it contains. It
holds decoded JSON strings and member names, an error's code and message,
or a text body as written. HTML and XML character references are not
decoded. For a response it then adds the header values, and the decoded
name from an encoded `filename*`. A search of the raw bytes would miss a word
written with JSON escapes. `strings` is `null` unless the body is valid
UTF-8 text and any declared charset is UTF-8, so a hook has to decide what
to do with other content. The header text of such a response is only in
`headers`. With no body, `strings` holds the header values alone.

The hook also gets the called `route`, the original `caller` and a `signal`
for its time limit. A predicate gets the parsed answer and a `signal` of its
own, since the one given to `prepare` ends with preparation.

A composed call is checked like a direct one. A hook that
calls a model can remember its verdict for identical content, so a parent
that relays a child's answer does not pay twice.

These are not results and stay outside this contract: source code,
descriptions, schemas and other verb metadata, metadata facets of an
object, discovery, generated API documents and routes the embedding
application adds. An uploader writes some of that text, so control who can
read it.

These rules apply to what leaves an address. Refusing a save or an action's
input is [tracked separately](https://github.com/restact/restact/issues/366).

A program that reads an object gets the stored data without a check. Its
own result is checked only if its address is covered. Use `under: "/"` when
stored content must not leave through any program.

### Stored objects

**A plain object read is checked as if a built-in `:get` had answered it.**
Adding, replacing or deleting a deployed `:get`
[accessor](draft-byrd-restact-objects-00.md#active-properties-accessor-verbs-active-properties),
or turning accessor dispatch off, does not change what is covered. A `:get`
route covers every plain read of those objects, including one that a
`:list` accessor answers, and their values in a listing. An accessor that
serves a data method is also covered at its own route. Where a `prepare`
covers `:get`, refuse any read that storage would answer, so deleting the
accessor cannot avoid the predicate. The refusal comes after authorization
and does not call the hook.

Authorization comes first, so a caller who may not read the object gets
the usual answer. Checks take no part in access decisions such as a
`readers:` matcher or the gate on an event stream. A refused read has no
representation and no entity tag. Conditional writes still compare the
stored object.

When the response to a write would carry a representation that a check
refuses, or that a `prepare` on `:get` covers, the write stands. The host
answers `201` for a new object or `204` for an existing one, with no body
or entity tag. This holds for any members the response would carry, also
for a writer who may not read the object.

Checks apply to every caller, the object's owner included. A hook can
decide by `caller` if someone needs to read refused content to repair it.

When a listing uses a filter or a field mask, check the whole
representation the caller may read, not only the selected members. If it is
refused, leave its values out and let no filter match it. The listing may
still name the object. Do the same where a `prepare` covers `:get`.

An object that holds a binary value can have JSON members too. A listing
returns only those members, so check them there, not the binary value. A
plain read returns the binary value and is checked on that.

A check does not stop anyone from storing refused content. It stops the
server from returning it.

### Actions

Check an action's result before the host commits its held writes, stores
the result or answers. On a refusal the host does not commit, as it would
not after a conflict or a passed deadline. A server that promises
[atomic invocations](draft-byrd-restact-protocol-00.md#consistency-consistency-txn)
then discards everything the action wrote.

Other servers can only discard what they still hold, so an object write
that took effect at once stays. Below the `transactional` level a refusal
cannot undo a child action that finished. No server can undo an event
already published or a call to another service. The answer is
withheld, but some effects may remain. Follow the host's existing rules
for retrying a failed action.

### Filters

A filter changes a result in place of refusing it. It might mask a word,
remove an unexpected member, sanitize HTML or drop one ineligible game.
It makes no promise. The checks that follow judge what it produced, since
a cleanup can break a shape or assemble something new. Removing a tag from
`<scr<script>ipt>` leaves `<script>`.

- A filter can change the `value` of a JSON function, action or response,
  the `text` of one with any other UTF-8 body, or the `message` of an error.
  Any other change, such as a status, header or error code, is a hook
  failure.
- The filtered result counts as the verb's output, over MCP as well.
- It never applies to stored objects, listings or events. A client could
  read a masked object, edit it and save the mask over the original.
  Publish a cleaned view from a separate function instead.
- The entity tag covers the filtered result, so a filter should return the
  same output for the same input.
- When nothing changes, the host passes the original bytes through. When
  something does, it serializes the new value and applies its limits again.
- The host logs which filter changed a result, without the content.

### Reads under someone else's program

A catalog read uses the original caller's permissions even below a parent
that [runs as its owner](draft-byrd-restact-protocol-00.md#execution-identity-exec-identity).
That parent receives an answer chosen from the caller's list, so its
author can learn which games the caller may choose without being able to
read the list. Register a live catalog only where that is acceptable.

Hooks see the caller's real identity. Uploaded functions get a
[pairwise subject by default](draft-byrd-restact-protocol-00.md#caller-identity-caller-identity),
so keep the caller's subject and claims out of the replacement input.

### Invocation order

1. **Resolve and authorize.** Preserve normal request validation, execution
   permissions, composition rules and admission limits. An absent definition
   gets the usual missing-verb response. Find the registrations even when
   the selected code is inherited. Where a `prepare` applies, require an
   uploaded function running as its caller with
   `produces=application/json`. That type may carry one parameter,
   `charset=utf-8`, unquoted and in any letter case. Any other parameter
   could hold text that callers receive and the predicate never sees, and
   makes the type incompatible. Refuse an action, custom HTTP verb, native
   target, owner-running target or incompatible media type before running
   it. A native *parent* may call an eligible function.
2. **Prepare once.** Supply a read-only view of the original caller and
   allow each hook at most one local member read, scoped to preparation.
   Check the expected owner, object read policy and property access on the
   same stored record. A failed read decides the outcome, whatever the hook
   does afterwards. A hook can also refuse the call by returning no
   preparation. Keep write access to this data under site control. The
   host grants no additional capabilities to the guest.
3. **Run with the prepared input.** Require an acceptance function. A byte
   limit is optional and must be a positive integer. If the replacement
   input is absent, pass the original bytes through. An explicit JSON
   `null` replaces the input with the bytes for `null`. Serialize
   replacement data separately from the saved facts. Enforce the ordinary
   request and guest input limits.
4. **Read the result.** Apply the host output cap, or the smallest
   prepared limit if that is lower, to the raw bytes, including
   whitespace. If the declared type is JSON, decode strict UTF-8 without a
   byte order mark and parse one JSON value. As for [declared
   schemas](draft-byrd-restact-protocol-00.md#descriptions-and-schemas-deployment-documentation),
   reject a repeated member name, an unpaired surrogate or a number
   outside the binary64 range. Also reject more than 64 levels of nesting.
   Both servers then pass a hook the same value.
5. **Filter and check.** Run the filters, then the checks. A hook may
   finish later, as a call to a model does, but it shares the invocation's
   time limit. A host may let a site give hooks more time than the guest,
   but never past the call tree's deadline or what a parent has left. Check
   the time before and after each one and pass on no result
   that arrives late. A deadline check cannot interrupt a hook that blocks,
   so hooks need bounded work. Only the boolean `true` accepts. Apart from
   a registered filter, never trim, reorder or reserialize the answer.
6. **Deliver the decision.** Finish all of this before a held write
   commits, an operation or idempotency record is stored, or a parent,
   HTTP handler or MCP tool receives the result. Apply [function caching
   and
   preconditions](draft-byrd-restact-protocol-00.md#verb-invocation-the-bare-verb-taxonomy)
   only to accepted output. A rejected answer cannot become a `304` or
   supply an output ETag. Mark every response from a covered address
   `Cache-Control: private` or stricter, even for a kind the site skips.

A stored operation result or an idempotent replay repeats an answer that
was approved when the verb ran. A site that tightens a rule should let
those records expire or clear them.

### Failure behavior

| Condition | Outcome |
|---|---|
| No registration covers the address | Follow the existing invocation path. |
| Invalid registration, or a kind the host cannot check and the site did not skip | Refuse to start. |
| A worker that cannot ask its parent for a verdict | `500 internal` before any guest code runs. Never retry unchecked. |
| Target incompatible with a `prepare`, or preparation refuses the call | `422 result-refused` before guest execution. |
| Missing, unreadable or wrong-owner catalog | `422 result-refused` before guest execution. The answer does not say which. |
| Malformed answer, prepared byte limit exceeded, or a check returns `false` | `422 result-refused`. Discard the entire result. The host's own output cap takes precedence. |
| A hook throws, or returns a value of the wrong type | `500 internal`. Log the exception and keep its text out of the response. |
| A replacement input over the host's input limit | `413 payload-too-large` before guest execution. |
| A replacement input that cannot be serialized | `500 internal` before guest execution. |
| Store failure during the catalog read | `503 unavailable`. |
| Deadline passed during preparation, execution, filtering or checking | `504 timeout`, even if a check accepted. |
| The guest raises an error where a `prepare` applies | First apply the draft's rules for codes that only the server attests. Run the filters and checks. If they accept, keep the code if it is `invalid-input`, `forbidden`, `not-found` or `conflict`, or a refusal the host raised in this call tree. Otherwise answer `invalid-input`. Replace the message with fixed text, which names the raised code only if the server attests that code. |
| The guest raises an error elsewhere | Run the filters and checks on it. If they accept, use the host's existing failure path. |
| The host itself refuses or ends this call, as for authorization, a limit or a trap | Preserve the host's existing failure path. Skip the hooks. A parent that passes such a failure on raises an error, so its own address checks it. |

A `prepare` route promises answers from a known set. The guest's own error
text and code would otherwise be a way to say anything else.

Three kinds of result have no single status to replace. If a hook refuses,
fails or runs late there, log it and withhold the content: drop the event,
leave out the values of the listed object and let no filter match it, or
leave the representation out of a write's response. One bad object then
cannot break a whole listing. The host documents the deadline it uses for
reads, listings and events.

The [runtime's message](draft-byrd-restact-protocol-00.md#errors-errors) in `restact_failure` goes
only to someone who may replace the code, so checks do not apply to it.
A refused error keeps that member for them.

`result-refused` has the same meaning on both servers. It is a `422` over
HTTP, an error with that code to the composing caller and a tool error
through MCP. The host writes a fixed detail that names neither the rule
nor the rejected value. A site has no setting for either.

This is one of the codes that [only the server attests](draft-byrd-restact-protocol-00.md#errors-errors).
While a host has at least one registration, a verb that raises
`result-refused` itself gets `invalid-input`, as it does for any other
such code. A parent may pass on a refusal that the host raised in the same
call tree. With no registrations the code stays available to verbs. It is
unregistered, so each host documents it.

The ordinary wrapper recipe keeps its own `invalid-selection` code, which
any function can raise. The prototypes used that code for both, which
the [experiment](interop/usage-constraints/README.md#where-the-contract-differs-from-the-prototypes)
lists among its differences from this contract.

## Registration API

The [pre-release tracker](https://github.com/restact/restact/issues/362)
coordinates the [JavaScript implementation](https://github.com/restact/restact-js/issues/826),
[Rust implementation and worker checks](https://github.com/restact/restactd/issues/2373)
and [public explanation](https://github.com/restact/restact-site/issues/72).

Both embedding libraries support checks and preparation, with different
limits. Neither tested version implements filters. See the
[restact-js guide](https://github.com/restact/restact-js/blob/6cf83f65f901f203042f7d2a230bfea7ae0548b4/packages/core/README.md#site-checks)
and [restactd’s comparison](https://github.com/restact/restactd/blob/v0.1.0-rc.4/docs/building-applications.md#differences-from-restact-js)
before choosing a rule.

For example, malformed catalog read arguments give 500 on restact-js
and 422 on restactd. On a prepared route, restactd replaces every raised
message. When a parent passes on certain failures from the host,
[restact-js keeps four fixed messages](https://github.com/restact/restact-js/blob/6cf83f65f901f203042f7d2a230bfea7ae0548b4/docs/decisions/0049-site-checks.md#8-raised-errors)
so callers can tell when retrying may repeat a write. These are documented
differences outside the club comparison.

A site running a stock binary can keep the ordinary wrapper. A settings
file, live reload, editable validators and protocol discovery are outside
this design.

### What the site configures

In [restact-js](https://github.com/restact/restact-js/blob/6cf83f65f901f203042f7d2a230bfea7ae0548b4/packages/core/README.md#site-checks),
pass `siteChecks` to `createCore`. The club can refuse banned words
anywhere on the site and apply an additional rule to the evening plan.

```js
createCore({
  ...options,
  siteChecks: [
    { under: "/", check: noBannedWords },
    { route: "club/rules:plan", prepare: clubEvening }
  ]
})
```

A broad check can be short. This one refuses content that is not text.

```js
function noBannedWords({ strings }) {
  return strings !== null &&
    !strings.some(text => banned.test(text.normalize("NFKC")))
}
```

In [restactd](https://github.com/restact/restactd/blob/v0.1.0-rc.4/docs/building-applications.md#site-checks),
use `HostBuilder`. The second argument is a revision that the site
changes with the rule. It names the rule's version in the operator's log.

```rust
let builder = HostBuilder::new()
    .register_site_check(Scope::under("/"), "banned-words-v3", no_banned_words)
    .register_site_prepare("club/rules:plan", "club-evening-v1", club_evening);
```

A `check` receives the result and its context and returns `true` or
`false`, or a promise of one. In Rust a check can also return a `Result`
and may block until the deadline. A `check` takes an optional `skip` list,
such as `skip: ["events"]`. The contract also describes a `filter` that
receives the same result and returns nothing to leave it alone, or an
object with the new `value`, `text` or `message`.

A **`prepare`** function prepares one call. It receives the original
caller, the called route and the scoped `read`. It returns a predicate
over the parsed JSON answer, which may also return a promise, with an
optional replacement input and an optional byte limit. Omitting the input
preserves the caller's bytes. Omitting the limit leaves the host's output
cap. Returning `null` (`None` in Rust) refuses the call.

The server owns parsing, deadlines, refusal and delivery. Changing a
registration requires restarting the host. Updating the games or their
read permissions takes effect on the next call. `caller` is the host's own
principal, with the real subject and claims that access policies compare.

| Club recipe | Preparation | Predicate |
|---|---|---|
| Fixed list | Keep the caller's input. Use the club's three IDs. | Accept up to five distinct IDs from that list. |
| List by caller | Keep the caller's input. Include Night Ferry only when `caller` is the member. | Apply the same ID check to the chosen list. |
| Live selection | Read the authorized games once. Supply a copy of the projected rows as input. | Apply the same ID check to the saved list. |
| Two-hour meeting | Reuse the live selection. | Also sum the saved durations and require at most 120 minutes. |

Here `gameRows` stands for the application's projection. It keeps only
IDs and durations, and returns `null` for malformed rows or duplicate IDs.
See the complete [JavaScript](interop/usage-constraints/club.mjs) and
[Rust](interop/usage-constraints/club.rs) examples for the bounds and checks.

```js
async function clubEvening({ read }) {
  const games = gameRows(await read({
    path: "lineup", member: "games", owner: "admin"
  }))
  if (games === null) return null
  const minutes = new Map(games.map(g => [g.id, g.minutes]))
  return {
    maxBytes: 512,
    input: games,
    accept(ids) {
      return Array.isArray(ids) && ids.length <= 5 &&
        new Set(ids).size === ids.length &&
        ids.every(id => minutes.has(id)) &&
        ids.reduce((sum, id) => sum + minutes.get(id), 0) <= 120
    }
  }
}
```

### Registration lifetime

Validate and freeze registrations at startup. Use the server’s concrete
route parser and canonical keys. Reject patterns, unknown `skip` names,
invalid revisions where required, missing callbacks and a registration
without exactly one scope and one hook. Allow several checks or filters on
one scope, but only one `prepare` per route. Empty or absent configuration
leaves all paths unchanged. A site can reserve an address before its
function exists.

Removing the local definition may expose inherited code. Saving an
[override](draft-byrd-restact-protocol-00.md#overriding-an-inherited-verb-by-saving-code-code-override)
can make the definition local again. In either case the rules follow
the called address. Editing, redeploying or restoring a verb cannot
alter a registration.

### Isolated workers

Run every hook in the parent. When a covered call runs in a worker, the
worker sends each covered result to the parent and waits for the verdict
before it commits. The worker asks for a preparation in the same way. The
parent parses the result, applies the time the call has left and answers
accept, refuse, fail or late.

When checks are configured, send a distinct internal request frame with
the scopes, so that the worker knows what to ask for. A worker that does
not know the frame refuses it. Fail that request and do not retry it in
process. Before the parent passes on an answer from a covered address,
compare it with the result it approved. Keep the existing frame for
installations with no checks. This change stays inside restactd.
