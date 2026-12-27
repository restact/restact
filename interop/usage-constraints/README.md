# Checking the result of an editable function

**2026-12-22 · Local experiment.** Members of a game club can edit the rule
that ranks games. What happens if the rule recommends a game the reader
isn’t allowed to choose? The club needs to check each result before showing it. See the [shared contract](../../USAGE-CONSTRAINTS.md#shared-contract-for-embedding-applications).

## How to test an implementation

The baseline tests use the existing API. The second set uses disposable
servers with the club’s rules compiled in. Both test the application.
The registration API described below is still a proposal.

| Behavior to preserve | Existing evidence | Add in the embedding library |
|---|---|---|
| Ordinary calls and schemas | [Wrapper comparison](experiment.mjs) | Repeat with absent and empty registrations. |
| Address and code changes | [Address tests](address.mjs), including fallback to inherited code | Reject patterns, invalid hooks, unknown `skip` names and a second `prepare` on one route at startup. Test the first upload after reserving a route. |
| Coverage | None. The prototype matches exact addresses. | Cover `club/rules/unstored:pick` with no object there, and an override below the route. Leave the parent, a sibling and `clubhouse` alone. |
| Several rules on one result | None | Combine a shape rule with a word check on `/`. Either one alone refuses. A specific refusal prevents the call to the broad check. Assert the order of filters and checks. |
| Errors | The [wrapper comparison](experiment.mjs) shows a helper's own error text reaching a direct caller. | A word in a raised message is refused. A `prepare` route replaces the message and any code outside the four allowed ones that the host did not raise, with and without a broad check. A raised `verb-not-deployed` still becomes `not-found`. |
| Decoded text | None | A word written with JSON escapes, or used as a member name, is found. A binary body has no `strings`. |
| No declared type | None | A function that declares no type returns a JSON object with an escaped word. The check gets `application/octet-stream`, no `value`, and the body as written in `strings`. The MCP tool returns the same text and no structured content. Declare `application/json`, and the check finds the word. |
| Stored objects and listings | None | Refuse a plain read, HEAD and an MCP object tool. Repeat after adding and deleting a `:get`, and with accessor dispatch off. Leave its values out of a listing and match no filter, including when the mask selects another member. Let a hook throw on one object and list the rest. Compare a conditional write before and after. |
| Actions | None | Assert that a held write is discarded and that nothing refused is stored for a retry or an operation. Record which effects remain. |
| Media types and custom responses | None | Check a `text/plain` function, a JSON body with escapes, a UTF-16 body, a header, an error status and a binary body. Where the host forces a download, the check gets the `Content-Disposition` that is sent. |
| Type of a prepared function | None | `application/json` and `application/json; charset=UTF-8` run. `application/json; note="any text"` and a second `charset` are `422 result-refused` before the function runs. |
| Events, writes and startup | None | Leave out a refused event and continue the stream. Omit a refused representation from a write's response. Refuse to start with an unserved kind that is not in `skip`. Run a hook that uses the network on a host with confined workers. |
| Filters | None | A changed answer is checked again and has its own ETag. A failing filter gives `500 internal`. Stored reads are never filtered. |
| Slow hooks | None | A hook that finishes after the deadline gives `504 timeout` and commits nothing. |
| Result validation | Fixed, reader and duration checks in [addressChecks](address.mjs) | Exercise invalid UTF-8, a byte order mark, repeated member names, unpaired surrogates and out-of-range numbers. Add an omitted byte limit, a deadline expiring during validation and preservation of accepted bytes. |
| Refusal and failure codes | The prototypes answer every refusal with `invalid-selection`. | Expect the statuses in the [contract](../../USAGE-CONSTRAINTS.md#failure-behavior). A preparation or predicate that throws or returns the wrong type gives `500 internal`. A verb that raises `result-refused` itself gets `invalid-input`. A parent can pass on a refusal the host raised. Without registrations a verb may use the code. |
| Original caller and changing permissions | [Live tests](address.mjs) with the [pause probe](native.rs) | Give the caller access to the object but deny the member. Repeat under an owner-running parent. |
| Worker agreement | The patched isolated worker runs the same compiled checks. | Exercise an older worker, a reply that differs from the approved result and an unchecked root calling a checked child. Assert zero guest executions for the older worker. |

For a release comparison, replace the patches with the host's registration
API in the test application. Keep the same callers and the same accepted
and refused answers, with the [contract's codes](#where-the-contract-differs-from-the-prototypes).
The runner boots a fresh server for each binding mode. It runs
`experiment` first to create the admin's shelf, then `addressChecks`
against that same server. Supply the MCP tool name for the revision
under test. The names in [run.mjs](run.mjs) match the pinned revisions.
Use [the ordinary commands](#reproduce) for the baseline and the
[address experiment](#reproduce-the-address-experiment) to reproduce
the historical comparison.

## What ran

The same [requests and assertions](experiment.mjs) ran as three
authenticated users on both implementations. The administrator controls
the shelf, the reserve catalog and the three functions that check results.
A member changes the ranking function. A reader invokes the functions.

| Configuration | Strict binding | Implicit binding |
|---|---|---|
| [restact-js at d76f2bc5](https://github.com/restact/restact-js/tree/d76f2bc5cede010344fe4c74df7681fb27c97f54), Node pool, in-memory core via Fetch | Pass | Pass |
| [restactd at 2cdbdc086](https://github.com/restact/restactd/tree/2cdbdc0861dff0b060580ef90ca06516360e4dbf), stock binary, in-memory store over HTTP | Pass | Pass |
| restactd with a [native caller](native.rs) registered in a separate binary | Pass | Pass |
| restactd with process isolation and a fresh filesystem store | Pass | Pass |

Both used the [same pinned QuickJS component](https://github.com/restact/restact-js/blob/d76f2bc5cede010344fe4c74df7681fb27c97f54/packages/runner/vendor/js_runner.json)
with SHA-256 `f361008769be983cd65f1998db8bcd047415fba1fcdb81c273bfeac244485d62`.
The harness checks the pin and the generated Node runner's component ID.

## What changed with each check

Every wrapper passes a copy of the reader's games to the ranking function.
It parses at most 512 JavaScript string units of returned text and accepts
up to five distinct IDs. The length check runs after composition. It bounds
parsing in this example, leaving execution and transfer limits to the host.

| Member's answer | Fixed list · `shelf:fixed` | Reader's games · `shelf:suggest` | Reader's games within 120 minutes · `shelf:tonight` |
|---|---|---|---|
| Kites alone, or an empty list | Accept | Accept | Accept |
| Kites and Red Moon in either order (45 + 90 minutes) | Accept | Accept | Reject |
| Night Ferry, in the catalog but hidden from the reader | Accept | Reject | Reject |
| One eligible game added after deployment | Reject | Accept | Accept |
| Kites plus four new 10-minute games | Reject | Accept | Accept |
| Six items, duplicate, invented ID, number, wrong shape, malformed or oversized JSON | Reject | Reject | Reject |
| Ranking function returns a guest-defined error | Reject | Reject | Reject |

An accepted response returned the expected array in order. The wrappers
answered the tested refusals with `422 invalid-selection`. That code comes
from the example. Directly invoking the helper still returned its own error
text. A client that displays a preview should control its error copy too.

Granting the reader access to the reserve object added Night Ferry on
the next call. Removing access took it out again. The member could read
the reserve game when the reader could not. The editable helper also
returned `[1]` directly despite its advertised string-item output schema.

## What the permissions protect

| Operation | restact-js | restactd |
|---|---|---|
| Member edits the admin's verb with explicit verb write access, strict binding | 403 | 403 |
| Same edit, implicit binding | 200 | 204 |
| Member edits the trusted wrapper or changes the admin's policy | 403 | 403 |
| Member redeploys the editable helper with `object=allow` | 200 | 201 |
| Reader calls the owner-only helper directly or through a relay | 403 | 403 |
| Restore the previous helper | Saved source via PUT | History and rollback |

With strict binding, the experiment puts `rules:rank` on a member-owned
object. With implicit binding, the admin owns `shelf:rank` and grants the
member write access. Implicit binding is a comparison case. Keep the
authenticated default of strict binding for a public demonstration.

- The initial helper has `object=deny` and `compose=deny`. After a source
  edit it still cannot read the shelf. After redeployment it can read the
  public games. This tests a capability grant, without conferring access
  to a private object.
- With public execution, both a direct call and an ordinary relay can
  return an invented ID. Making the helper owner-only also prevents the
  checked functions from getting an answer. Native callers on both
  servers report the same loss of permission under the reader's identity.
- Restoring bad code, deleting the helper and recreating it with bad code
  all leave the preview unable to display an invalid answer. A recreated
  admin-owned helper needs a new write grant for the member. Repairing the
  helper restores the preview at the same address.
- An inherited call to `shelf/branch:suggest` initially uses the wrapper.
  A local definition there can return arbitrary data, as can a sibling.
  The original `shelf:suggest` keeps checking results.

The preview test is an in-memory model of a gateway with one fixed
operation. It calls the real server as the reader. It does not exercise
a deployed proxy, browser, MCP client, traffic limits or tenant isolation
under load.

## Reproduce

Use Node 24 and the pinned Rust toolchain in clean sibling checkouts at
the revisions above. Install the JS workspace dependencies with the pinned
pnpm. From the protocol checkout, prepare the servers and run the two
standard configurations with both binding modes.

```sh
(cd ../restact-js && pnpm install --frozen-lockfile && node packages/runner/scripts/ensure-gen.ts)
(cd ../restactd && cargo build --locked -p restactd --bin restactd)
node interop/usage-constraints/run.mjs
```

For all eight cases use a disposable restactd source tree for the additional
binary. The isolated case needs a Linux host supporting the required worker
confinement. The second argument names the directory containing both binaries.

```sh
work=$(mktemp -d)
git -C ../restactd archive 2cdbdc0861dff0b060580ef90ca06516360e4dbf | tar -x -C "$work"
mkdir -p "$work/host/src/bin"
cp interop/usage-constraints/native.rs "$work/host/src/bin/usage.rs"
(cd "$work" && cargo build --locked -p restactd --bin restactd --bin usage)
node interop/usage-constraints/run.mjs ../restact-js "$work/target/debug" js rust native isolated
```

The [runner](run.mjs) generates short-lived test credentials, binds each
Rust server to a random loopback port and removes its temporary state at
teardown. Build artifacts remain in the disposable source tree. Pass just
`js` after the two paths to run only the in-process Fetch tests.

## Checking the editable address itself

The [restact-js patch](restact-js.patch) and [restactd patch](restactd.patch)
are small experiments for disposable copies at the revisions above.
They compile the club's table into the host, including the isolated Rust
worker. There is no deployment flag, upload field or discovery token.
The `-checked` suffix tells the harness to enable MCP and run the
[additional assertions](address.mjs). Applying the patches installs the rules.

The member owns `club/rules`. The first three functions deliberately echo
whatever IDs the caller submits, so passing in a fabricated list tests
whether the server has an independent basis for accepting the answer.

| Concrete address | Site rule |
|---|---|
| `club/rules:fixed` | Choose from all three games. |
| `club/rules:pick` | Only the member may include Night Ferry. |
| `club/rules:tonight` | Apply the same membership check and pass trusted durations to a pure function that enforces the 120-minute limit. |
| `club/rules:live` | Rank the current games from the admin's `lineup` object if the caller can read them. |
| `club/rules:plan` | Use that same list and additionally enforce 120 minutes. |
| `club/rules:missing` and `club/rules:failed` | Simulate an unavailable required check and a checker error. Refuse even a valid selection. |
| `club:pick` and `club/rules:other` | No rule. Keep the existing behavior. |

The server captures the catalog for the original caller at entry to
the checked function. Both patches reject results over 512 bytes before
parsing JSON and require an array of up to five distinct permitted IDs.
They check the deadline around validation and pass accepted bytes through
unchanged. Parsing and the trusted callback run synchronously. The checks
cannot interrupt an arbitrary host callback. The experiment uses bounded
local work and does not try to force a timeout.

### Where the contract differs from the prototypes

The patches came first. An implementation follows the
[shared contract](../../USAGE-CONSTRAINTS.md#shared-contract-for-embedding-applications)
where the two disagree.

| Case | Prototypes | Contract |
|---|---|---|
| Refused answer, incompatible target or unavailable catalog | `422 invalid-selection` | `422 result-refused` |
| An ordinary function raises the refusal code itself | Passed on to the caller | Answered as `invalid-input` |
| Checker throws (`club/rules:failed`) | `422 invalid-selection` | `500 internal` |
| Store failure while reading the catalog | `422 invalid-selection` | `503 unavailable` |
| Result size | Fixed at 512 bytes | Optional limit, never above the host's output cap |
| Child address such as `club/rules/unstored:pick` | Unchecked | Covered |
| Raised errors | Passed through unchecked | Checked, and replaced where a `prepare` applies |
| Stored objects, custom responses, actions and events | Not checked | Checked, or named in `skip` |
| Rules for one result | One | Any number of checks and filters |

### Results at the protected address

**All eight patched configurations passed on 2026-12-22.** Each ran the
original comparison on unrelated addresses, then the new assertions on
the club's addresses. The four configurations in the table above each
ran with strict and implicit binding. Native composition was checked in
the JS pool and the Rust binary with the registered probe.
The child address assertion was added after that run. It has run only on
restact-js, in both binding modes.

- Both implementations let the member request Night Ferry and refuse
  the same input from the reader. Sending the member’s output ETag with
  the reader’s request still gives a refusal. This tests the host’s
  conditional GET path. It says nothing about an external cache.
- A parent can catch a failed composition and return its own fallback.
  The native probes check whether composition succeeded. A caller
  without execute permission still gets the ordinary access denial.
- The MCP tests exercise both success and refusal using `invoke_verb`
  on restact-js and `call_function` on restactd at these revisions.
- The exact address keeps its rule when it inherits code, gains its
  own definition, is edited, restored, redeployed, deleted back to
  inheritance and recreated. Both incompatible media and an action
  deployed there receive a refusal. A call to `club/rules/unstored:pick`,
  where no object exists, runs the same code unchecked and returns the
  hidden game to the reader. The contract covers such addresses because of
  this result. The parent address and an unrelated
  sibling can still return the same invented ID.
- A rejected selection gives `422 invalid-selection` over HTTP without
  echoing the bad value. The MCP tool reports an error. Ordinary guest
  errors remain separate. These checks constrain successful results
  and leave the site's rendering and error handling responsibilities intact.

### Changing the catalog during a call

All eight configurations passed the live catalog checks. The four with
native probes also passed the mid-call revocation test.

The administrator writes `lineup.games` and grants read access to the
member, then grants and revokes it for the reader. The host checks the
owner and uses the original caller's object and property read permissions.
It takes the games from the same stored record and passes a fresh JSON
array to the guest in place of any caller input. The editor needs no
object grant. Each row contains only an ID and minutes.

| Test | Observed result |
|---|---|
| Missing, unreadable or member-owned catalog | Refuse even when the reader supplies IDs. |
| Admin permits the reader to see Red Moon (75 minutes) and Kites (45) | Both functions accept Kites followed by Red Moon. |
| Admin removes Red Moon and revokes reader access | The next request with the previous ETag fails, the parent catches a refusal and the MCP tool reports an error. The member sees only Kites. |
| Admin restores access and increases Red Moon to 76 minutes | Membership accepts both. The time check refuses both together, even if the guest edits its copy to say one minute. |
| Member returns a removed ID | Refuse the whole answer. |
| Authorized empty list, then 32 games | Accept an empty result, then the first five ranked IDs. |
| Duplicate ID, zero minutes, invalid ID or 33 games | Refuse the catalog. A subsequent valid update restores ranking. |

In the two hosts with native probes, `probe:pause` lets the harness wait
until the editable function has ranked the games. The admin changes the
catalog and verifies that the reader gets a 404 on the object **before**
the harness releases the guest. The pending call still returns its
original two IDs. The ordinary and isolated Rust binaries exercise the
changes **between** calls without that pause.

The example caps the projection at 32 games with distinct IDs of 1–32
lowercase ASCII letters, digits or hyphens and integer durations of
1–1440 minutes. Those limits belong to this fixture. The underlying
store still has to load the object. The test uses a single local list
and does not establish consistency across multiple objects or hosts.

### Reproduce the address experiment

From the protocol checkout with the same prerequisites, use fresh trees.
No changes to either sibling checkout are needed.

```sh
work=$(mktemp -d)
fixture="$PWD/interop/usage-constraints"
mkdir "$work/js" "$work/rust"
git -C ../restact-js archive d76f2bc5cede010344fe4c74df7681fb27c97f54 | tar -x -C "$work/js"
git -C ../restactd archive 2cdbdc0861dff0b060580ef90ca06516360e4dbf | tar -x -C "$work/rust"
(cd "$work/js" && git apply "$fixture/restact-js.patch" && pnpm install --frozen-lockfile && node packages/runner/scripts/ensure-gen.ts)
mkdir -p "$work/rust/host/src/bin"
cp "$fixture/native.rs" "$work/rust/host/src/bin/usage.rs"
(cd "$work/rust" && git apply "$fixture/restactd.patch" && cargo build --locked -p restactd --bin restactd --bin usage)
node interop/usage-constraints/run.mjs "$work/js" "$work/rust/target/debug" js-checked rust-checked native-checked isolated-checked
```
