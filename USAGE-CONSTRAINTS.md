# REST:ACT usage constraints

*What promises can a site keep when someone else can replace a program?*

**Today**, both servers let a club validate recommendations in a
[function the club controls](#a-working-recipe-with-existing-verbs).
Callers who can invoke the editable helper directly can still get
other answers.

**Proposed for embedding applications**, an optional check follows
the editable address itself. A [local experiment on both servers](interop/usage-constraints/README.md#checking-the-editable-address-itself)
demonstrated this behavior. The [registration API](#implementation-plan)
below is a proposal. It adds no requirement to the REST:ACT drafts.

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

### Three ways to check the answer

| Level | What the site can require | Example |
|---|---|---|
| 1. Fixed schema | A result has a particular shape and allowed values. | Return at most five distinct IDs from a fixed list. |
| 2. Selection from data | Every returned ID belongs to a set the site supplies for this call. | Rank games available to this reader tonight. |
| 3. Trusted validator | A separately controlled function checks a rule that depends on the result as a whole. | The games together must fit into the club’s two hours. |

We tested plain JSON functions. Actions raise a separate question about
effects that may have happened before a result is rejected.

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

Use the existing recipe. Keep the runtime private behind a gateway that
exposes the exact checked operation. Keep reader credentials on the
server and allow edits only to the intended source. The experiment
modeled one preview route in memory. A real gateway still needs its own
routing, permission and isolation tests.

## When the editable address itself needs the guarantee

A second use case changes the decision. A page, a second verb and an
independent client all call the member's editable function directly.
Adding a wrapper only protects callers who use it.

**A site can require every successful result at one function address to
pass a site-owned check before any caller receives it.**

The [local prototype](interop/usage-constraints/README.md#checking-the-editable-address-itself)
tries that rule in disposable copies of both servers. The site binds
a check to `club/rules:pick`. The member can replace the code there.
Suppose the new version just returns the IDs in its input.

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

### Keep the server feature small

1. **Choose the check at the site.** Use the exact address being called,
   even if it inherits its code. Check execute permission as usual. An
   address with no rule behaves as before. Refuse an incompatible
   definition or a missing required check.
2. **Save the facts for this call.** For a fixed list this is just a
   constant. For a reader-specific list the site supplies trusted data.
   If the program needs the list too, give it a copy of that same
   snapshot. The site decides which fields to include.
3. **Check the whole answer once.** Bound the bytes before parsing, stay
   within the call deadline and check before returning success to a parent
   or evaluating an HTTP output ETag. On rejection or checker error, return
   a fixed failure without the proposed answer.

All three levels fit one decision. The fixed and reader-specific cases
differ in where the list comes from. The two-hour rule adds a small
trusted function over the durations of the selected games. It needs no
new execution authority, recursive calls or separate validator verb.

A check applies only to successful results at the selected address.
It does not constrain a parent's own output, other addresses, what the
program can read, or text in guest-authored errors. Keep the trusted
card renderer, preview error handling and grant limits. Leave actions
and custom HTTP responses outside this design.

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
[live catalog test](interop/usage-constraints/README.md#changing-the-catalog-during-a-call),
the administrator removes a game and revokes the reader's access while
ranking is paused. On each server the pending call returned both games.
The next call saw the revocation, even with the prior ETag.

The snapshot covers one invocation. Other functions in the same call
tree can see later changes. A site requiring immediate withdrawal would
need an additional check before release.

## What needs to be portable?

| Approach | When to use it |
|---|---|
| Ordinary checked function | The site chooses which operation it exposes. This covers the club preview today. |
| Local server check | The site needs to govern direct and composed calls to the editable address itself. |
| Optional extension | Independent clients or servers need to discover, require or transfer that promise. First identify one such client and the decision it must make. |

**Recommendation.** Keep the protocol unchanged. For a server that
needs this feature, start with one optional site hook per exact address.
It prepares the call and returns a check that remembers the authorized
data. A fixed check can leave the input alone. A selection check can
also supply the input. Keep both pieces under site control and run
the check in the same executor that runs the editable function.

Revisit a portable extension if, for example, a club needs to move its
editable function to another host and refuse to activate it until the
destination can enforce the rule. An output schema alone cannot tell
the club who controls the check or whether the destination runs it.

## Implementation plan

The [pre-release tracker](https://github.com/restact/restact/issues/362)
coordinates the [JavaScript implementation](https://github.com/restact/restact-js/issues/826),
[Rust implementation and worker checks](https://github.com/restact/restactd/issues/2373)
and [public explanation](https://github.com/restact/restact-site/issues/72).

**Proposed API, pending implementation.** Replace the prototype's
hard-coded club routes with one optional registration per concrete
function address. Start with sites that embed the server. A site that
uses the stock binary can keep the ordinary wrapper. Defer a settings
file, live reload, editable validators and protocol discovery.

### What the site configures

In restact-js, add an optional `resultChecks` list to `createCore`.
Here is the entire registration for a club that already provides
`clubEvening` in its own application code.

```js
createCore({
  ...options,
  resultChecks: [{ route: "club/rules:plan", prepare: clubEvening }]
})
```

In restactd, add the equivalent registration to `HostBuilder`.
An isolated worker compares the registered revision with its parent's.

```rust
let builder = HostBuilder::new()
    .register_result_check("club/rules:plan", "club-evening-v1", club_evening);
```

The site supplies **one function that prepares one call**. It returns
a byte limit, an optional replacement JSON input and a synchronous
predicate over the parsed JSON answer. Omitting the input preserves
the caller's bytes. The predicate must explicitly accept the answer.
The server owns parsing, deadlines, refusal and delivery. Changing
a registration requires restarting the host. Updating the games or
their read permissions takes effect on the next call.

| Club recipe | Preparation | Predicate |
|---|---|---|
| Fixed list | Keep the caller's input. Use the club's three IDs. | Accept up to five distinct IDs from that list. |
| Live selection | Read the authorized games once. Supply a copy of the projected rows as input. | Apply the same ID check to the saved list. |
| Two-hour meeting | Reuse the live selection. | Also sum the saved durations and require at most 120 minutes. |

For example, the club could write the following preparation function.
`gameRows` is the club's bounded projection from the [catalog experiment](interop/usage-constraints/README.md#changing-the-catalog-during-a-call).
It rejects malformed rows and duplicate IDs and keeps only IDs and
durations. Both helpers belong in the example application.

```js
async function clubEvening({ read }) {
  const games = gameRows(await read({
    path: "lineup", member: "games", owner: "admin"
  }))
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

Keep the host interface narrow. Offer one local member read during
preparation using the original caller's full principal. Check the
expected owner, object policy and member access against the same
record. A denied, missing or wrong-owner read ends preparation. The
site must keep write access to that data under its control. The hook
gets no write, compose or network API. It runs as trusted host code,
so only register bounded work. A deadline check cannot preempt a
blocking host callback.

### What the server enforces

1. **At startup**, validate and freeze the registrations. Use the
   server's concrete route parser and canonical keys. Reject duplicate
   keys, patterns, malformed entries and missing callbacks. Empty or
   absent configuration leaves all paths unchanged. Allow the site
   to reserve an address before its function exists.
2. **At each invocation**, run ordinary resolution, permission and
   admission checks. Look up the concrete address, including for
   inherited code. For a registered address require a plain uploaded
   JSON function running as the caller. Refuse incompatible replacements
   before executing them. Prepare once inside the executor. Count any
   replacement input against existing limits and give the guest a
   serialized copy.
3. **On success**, enforce both the host output cap and the prepared
   byte limit before parsing. Check the deadline around validation.
   Release the original bytes only on acceptance, before the parent
   receives them or HTTP evaluates an ETag. Apply this to every
   composition hop and MCP invocation.
4. **On failure**, discard the proposed answer. Use a fixed application
   refusal for rejected selections (`422 invalid-selection` in the
   experiment). Preserve normal access denials, guest errors, timeouts
   and host failures. Never expose rejected bytes or checker exceptions.
   A failed preparation or missing required rule must never fall back
   to unchecked execution.

### Isolated workers

Keep preparation and validation together in the worker. The Rust
[embedding entry point](https://github.com/restact/restactd/blob/2cdbdc0861dff0b060580ef90ca06516360e4dbf/host/src/lib.rs#L404)
already rebuilds the host on each worker start. Register the same
checks on that path. Use deterministic registrations and change the
revision whenever the rule or its static settings change. The revision
is an operator assertion. It cannot prove that two callbacks do the
same work.

When checks are configured, send a distinct internal request frame
carrying a bounded, sorted list of all registered route and revision
pairs. Validate the size of this list at startup. Even an unrestricted
root can call a checked child. A worker must match the whole list
before running any guest code. A worker with local checks must also
reject an ordinary request lacking the list.
The [current frame reader](https://github.com/restact/restactd/blob/2cdbdc0861dff0b060580ef90ca06516360e4dbf/host/src/frames.rs#L78)
rejects unknown frame types, so a worker at the tested revision will
refuse the new request. Fail the request on mismatch without retrying in
process. Keep the existing frame for installations with no checks.
This change stays inside restactd.

### Delivery and acceptance tests

1. **restact-js first.** Replace the route switch in the disposable
   patch with registrations supplied by the test app. Start with a
   fixed list. Test invalid startup options, an empty list of checks,
   ordinary siblings, an inherited definition and a missing function
   later created at a reserved address.
2. **Add the live recipes.** Move all club logic out of core. Reuse
   the existing grant, revocation, mutation, checker failure and
   mid-call tests. Add a readable object with a hidden member, a parent
   running as its owner and an expired deadline. Verify that the
   original reader's rights still govern the catalog read.
3. **Port to restactd.** Register the same recipes in an embedding
   binary. Test in-process and isolated execution. Until the worker
   check is ready, reject the combination of process isolation and
   configured checks at startup. Exercise missing, extra and stale
   registrations and an older worker. Use an unrestricted root that
   calls a checked child and assert no guest code ran on mismatch.
4. **Release gate.** Rerun the [eight configurations](interop/usage-constraints/README.md#results-at-the-protected-address)
   with application registrations replacing the patches. Run the
   original comparison with checks disabled. Confirm identical public
   outcomes for valid and rejected answers across both servers and
   document the two registration examples. Keep the protocol and
   discovery documents unchanged.
