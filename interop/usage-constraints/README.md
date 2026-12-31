# Checking the result of an editable function

A club member can replace the program that ranks games. The club still
wants every suggestion to come from the reader’s shelf. The
[ordinary wrapper](experiment.mjs) protects a preview. A caller who
bypasses it can still get an invented ID. To cover direct callers too,
the application registers rules before starting the host. See the
[shared contract](../../USAGE-CONSTRAINTS.md#shared-contract-for-embedding-applications).

## What ran

**2026-12-31.** We built [restactd v0.1.0-rc.4][rc] from its pre-release
tag (`a05aa521`) and separately tested [restactd main][rust]
(`f090d44a`). Both builds used the debug profile and expose
`HostBuilder::register_site_prepare` and
`register_site_check`. [restact-js main][js] (`6cf83f65`) exposes
`createCore({ siteChecks })`. Its [changelog][changes] lists the API
as unreleased and the packages as private. No JavaScript release was tested.

[js]: https://github.com/restact/restact-js/tree/6cf83f65f901f203042f7d2a230bfea7ae0548b4
[changes]: https://github.com/restact/restact-js/blob/6cf83f65f901f203042f7d2a230bfea7ae0548b4/CHANGELOG.md#unreleased
[rc]: https://github.com/restact/restactd/releases/tag/v0.1.0-rc.4
[rust]: https://github.com/restact/restactd/tree/f090d44a7680063771ff9f5f7a2c7b11dd908d4f

Each cell starts a fresh server. Ordinary runs omit all site checks.
For Rust that means the stock server or just the native probes.
Checked runs repeat the ordinary comparison on unrelated routes, then
run [the address tests](address.mjs) with MCP enabled. All use the
[QuickJS component][pin] from rc.4, SHA-256
`f9825fc335db96870286eb54ff9433d80ef55c925cb9998dbd245405ddf0d6b0`.

[pin]: https://github.com/restact/restact-js/blob/6cf83f65f901f203042f7d2a230bfea7ae0548b4/packages/runner/vendor/js_runner.json

| Host and execution mode | Ordinary strict | Ordinary implicit | Checked strict | Checked implicit |
|---|---|---|---|---|
| restact-js main, Node pool via Fetch | Pass | Pass | Pass | Pass |
| restactd rc.4, in process | Pass | Pass | Pass | Pass |
| restactd rc.4, native caller | Pass | Pass | Pass | Pass |
| restactd rc.4, isolated workers | Pass | Pass | Pass | Pass |
| restactd main, in process | Pass | Pass | Pass | Pass |
| restactd main, native caller | Pass | Pass | Pass | Pass |
| restactd main, isolated workers | Pass | Pass | Pass | Pass |

The old fixture relied on public object reads. Its first JavaScript run
failed with a hidden shelf (409 on a strict edit, a refused ranking in
implicit mode). Objects now [start private](https://github.com/restact/restact/issues/413).
The fixture explicitly allows public reads of the shelf and test objects,
keeps writes with their owners and varies the catalog grants separately.
The strict edit still has to fail with 403. In implicit mode the permitted
edit returned 200 on restact-js and 204 on restactd. Redeploying the
helper returned 200 and 201 respectively.

### What the callers saw

The administrator owns the catalog. The member owns the editable
`club/rules` functions. The [JavaScript](club.mjs) and [Rust](club.rs)
applications register the same rules. Each selection allows at most five
distinct IDs and 512 bytes. These limits belong to the example.

| Request or change | Result |
|---|---|
| Submit Night Ferry to `:fixed` | Reader and member both get it. The fixed list includes all three games. |
| Submit it to `:pick` or `:tonight` | Only the member gets it. The reader’s list excludes Night Ferry. |
| Submit Red Moon and Kites, 90 + 45 minutes | The reader gets both from `:fixed` and `:pick`. The two-hour rule on `:tonight` refuses the pair. |
| Give the member access to `lineup.games` with Red Moon at 75 and Kites at 45, then grant the reader access | The member can rank both while the reader cannot. After the grant the reader gets both from `:live`, and both callers get them from `:plan`. Made-up input has no effect. |
| Remove Red Moon and revoke the reader’s access | The next reader call fails even with the old ETag. The parent catches the refusal and MCP reports a tool error. The member gets only Kites. |
| Restore access with Red Moon at 76 | The reader gets both from `:live`. The 121-minute plan fails for both callers. Editing the guest’s copy to shorten a game or add an ID cannot change the saved facts. |

The JavaScript pool and the Rust native caller use a probe to pause
the guest after ranking. Revocation during that pause leaves the pending
answer intact. The other Rust configurations change access **between**
calls. No mid-call pause ran there.

- The checked route follows inherited code, a local definition, edits,
  restore, redeploy, deletion back to inheritance and recreation. It
  also covers an unstored descendant and an override below it. The parent
  and a sibling return the invented ID. Restoring uses saved source on
  JavaScript and history on Rust. Switching the target to plain text or
  an action also triggers refusal.
- A refused answer gives `422 result-refused`. A matching ETag gives the
  member 304 and cannot turn the reader’s refusal into 304. The refusal
  has no output tag. An ordinary parent can catch the refusal. The native
  callers distinguish it from a permission denial. Both MCP facets use
  `call_function`.
- Refusing preparation on `:missing` gives `422 result-refused`. The
  failing check on `:failed` gives `500 internal` without its diagnostic.
  The JavaScript host logs `checker-text` during this expected failure.
  The ordinary wrappers still use their own `422 invalid-selection`.
  An unchecked helper returns `[1]` despite its string-item output schema.
- A missing, unreadable or wrong-owner catalog fails closed. An authorized
  empty list works. The guest sees only IDs and minutes. A duplicate ID,
  zero minutes, an invalid ID or 33 rows is refused. Repairing the list
  restores ranking.

### Reproduce the comparison

Use Node 22.24.0, the pinned pnpm (12.15.0) and the Rust toolchain
in the checkout. Run from this repository on Linux with Landlock.
The [runner](run.mjs) generates credentials, asks for free loopback
ports and removes each server’s temporary store. Isolated runs use
`RESTACT_ISOLATION=process` with default confinement. The other runs
use memory stores. Only the disposable Rust clone gets an extra binary.
No patch to either host is needed.

```sh
work=$(mktemp -d "$HOME/usage.XXXXXXXX") || exit 1
fixture="$PWD/interop/usage-constraints"
js="$work/js"
rust="$work/rust"
(
  set -e
  git clone https://github.com/restact/restact-js.git "$js"
  git clone https://github.com/restact/restactd.git "$rust"
  git -C "$js" switch --detach 6cf83f65f901f203042f7d2a230bfea7ae0548b4
  (cd "$js" && corepack pnpm install --frozen-lockfile && node packages/runner/scripts/ensure-gen.ts)
  node "$fixture/run.mjs" "$js" "$rust/target/debug" js js-checked

  export CARGO_BUILD_JOBS=3 CARGO_PROFILE_DEV_DEBUG=0
  mkdir -p "$rust/host/src/bin/usage"
  cp "$fixture/club.rs" "$rust/host/src/bin/usage/main.rs"
  cp "$fixture/native.rs" "$rust/host/src/bin/usage/"
  for rev in f090d44a7680063771ff9f5f7a2c7b11dd908d4f a05aa521ba71d8e00f79fd38694896edbdbb0ea6
  do
    git -C "$rust" switch --detach "$rev"
    (cd "$rust" && cargo build --locked -p restactd --bin restactd --bin usage)
    node "$fixture/run.mjs" "$js" "$rust/target/debug" rust native isolated
    node "$fixture/run.mjs" "$js" "$rust/target/debug" rust-checked native-checked isolated-checked
  done
)
```

We removed one registration at a time from temporary copies of
[club.mjs](club.mjs) and [club.rs](club.rs). We reran `js-checked` or
rebuilt the rc.4 application and ran `rust-checked`. Each of the seven
removals failed in both binding modes on both hosts. Without `:pick`,
the very first inherited call returned `200 ["guest-text"]`. Without
`:tonight`, the 135-minute selection succeeded. Without `:live` or
`:plan`, the guest got the wrong input and raised `script-error`.
The harness checks the refusal code as well as the HTTP status.

To reproduce one of these failures, remove `:pick` in a copy. Expect
two failed tests.

```sh
mkdir "$work/red"
cp "$fixture/"*.mjs "$work/red/"
sed '/route: "club\/rules:pick"/d' "$fixture/club.mjs" > "$work/red/club.mjs"
node "$work/red/run.mjs" "$js" "$rust/target/debug" js-checked
```

To try the same experiment in Rust, remove one registration from the
disposable binary, rebuild and run `rust-checked`. For example, without
`:fixed` the reader gets an invented ID. Restore the copy before rerunning
the comparison.

```sh
sed '/register_site_prepare("club\/rules:fixed"/d' "$fixture/club.rs" > "$rust/host/src/bin/usage/main.rs"
(cd "$rust" && CARGO_BUILD_JOBS=3 CARGO_PROFILE_DEV_DEBUG=0 cargo build --locked -p restactd --bin usage)
node "$fixture/run.mjs" "$js" "$rust/target/debug" rust-checked
```

## How to test an implementation

Start with the [ordinary calls](experiment.mjs), then run the
[address and catalog tests](address.mjs) on fresh hosts. The table
points to the hosts’ **own tests** at the revisions above. The Rust
citations refer to rc.4. We did not run the Rust suite.
A gap means we didn’t find the assertion in the host suite.

For the JavaScript citations we ran the following selection on Node 22.

```sh
(cd "$js/packages/core" && node --test --test-concurrency=1 test/siteChecks*.test.ts test/deploySchemas.test.ts test/scriptProducesDefault.test.ts)
```

The first run passed 649 of 650. The 9 MiB replacement input control in
[Prepare][jPrepare] timed out (504 instead of 200) during concurrent
builds. Rerunning that file alone passed all 93 tests. An unchanged
rerun of the full selection passed all 650 after the builds finished.

| Behavior | Expected outcome | restact-js tests | restactd tests |
|---|---|---|---|
| Ordinary calls and schemas | With the option absent or empty, preserve ordinary answers even when they contradict the output schema. | [Option O11][jOption] compares absent and empty lists over HTTP and MCP. [Deploy schemas][jschemas] checks that even a false output schema leaves the body unchanged. No empty-list schema comparison found. | [Registry][rregistry] builds nothing for an empty list. [Integration tests][integration] exercise no registrations in both execution modes. [HTTP tests][rschemas] cover schema metadata and edits. No empty-list schema comparison found. |
| Address and code changes | Reject invalid scopes, hooks, skip names and duplicate preparations. Apply a reserved rule on first upload and after edits. | [Option O2–O7][jOption] rejects patterns, bad hooks, unknown skips and duplicate preparations. [Prepare P13][jPrepare] registers before upload, edits, overrides and deletes. | [Registry][rregistry] rejects non-concrete scopes, bad revisions and duplicate preparations. Hook and skip types constrain construction. [Prepare][rprepare] registers before upload in `each_failure_is_answered_and_the_next_call_works`. |
| Coverage | Cover `club/rules/unstored:pick` and a local override below the route. Exclude parent, sibling and `clubhouse`. | [Function F5][jFunction] and [Prepare P13][jPrepare] cover inherited, unstored and overridden addresses and exclude parent, sibling and `clubhouse`. | [Result][rresult] covers inheritance, an override at the scope and unstored descendants. [Guard][rguard] checks preparation at a deeper address. [Registry][rregistry] tests whole segments, route names and parents. The [comparison](address.mjs) adds the override below the scope. |
| Several rules on one result | Combine a shape rule with a site-wide word check. Either can refuse. A shape refusal stops the word check. Verify filter and check order. | [Function F6][jFunction], [Prepare P9–P10][jPrepare] and [Goal][jGoal] cover order, early refusal and a site-wide word check. | [Registry][rregistry], [Prepare][rprepare] and [Result][rresult] test order and the first refusal. [Integration matrix][integration] tests a site-wide word check. Neither suite combines the exact shape and word example or orders filters. |
| Errors | Refuse a banned word in a raised message. With and without a broad check, verify prepared error text and codes against the [failure table](../../USAGE-CONSTRAINTS.md#failure-behavior). | [Errors E1, E14][jErrors], [Goal][jGoal] and [Prepare P12][jPrepare] cover refused messages, code replacement with and without a broad check, and `verb-not-deployed` becoming `not-found`. | [Error][rerror] and [Prepare][rprepare] cover the same cases, including four broad-check settings in `an_error_on_a_prepared_route_is_replaced`. |
| Decoded text | Find escaped JSON words and member names. Give binary data no `strings`. | [Function F7–F8][jFunction] and [Response H5][jResponse] check escaped strings, names and absent text for binary data. | [Result][rresult] checks decoded strings, member names and binary data in `strings_are_decoded_or_absent`. |
| No declared type | Return a JSON object with an escaped word. Expect octet-stream, raw text, no parsed value and no structured MCP content. Declare JSON and find the word. | [Script defaults][defaults] tests octet-stream for components and native verbs. [Function F7–F8][jFunction] tests a bad type and declared JSON. No matching test found for the undeclared escaped object through a hook and MCP. | [Result][rresult] tests the raw escaped text, no parsed value and declared JSON. [MCP classification][mcp] separately tests text without structured content. |
| Stored objects and listings | Refuse GET, HEAD and MCP before and after adding or removing `:get` and with dispatch off. Hide refused values from masks and filters, continue past a failed row and preserve conditional writes. | [Object G2, G9–G10, G14–G15][jObject] covers GET, HEAD, MCP and accessor changes. [Write W7][jWrite] checks conditional PUT. [Action A13][jAction] confirms there is no listing service. | [Object][robject] covers GET, HEAD, MCP, accessor dispatch on and off, and conditional PUT. [Listing][rlisting] covers deleting a prepared accessor, masks, filters and a failed hook on one row. Neither suite repeats every transport after each accessor change. |
| Actions | Discard held writes, record remaining effects and never store a refused answer for a retry or poll. | [Action A2–A4, A7–A8][jAction] checks held and immediate effects, native state, finished children and retries. No asynchronous operation case found. | [Action][raction] checks the same effects, retries and operations. A refused operation stores the refusal and withholds the answer. |
| Media types and custom responses | Check plain text, JSON escapes, UTF-16, binary, error status and headers including the disposition actually sent. | [Function F7–F8][jFunction] and [Response H1–H5][jResponse] cover plain text, JSON escapes, UTF-16, binary, headers, forced attachment and error status. | [Result][rresult] and [Response][rresponse] exercise those cases, including the forced disposition. |
| Type of a prepared function | Accept JSON with or without UTF-8 charset. Refuse a note parameter or duplicate charset with 422 before execution. | [Prepare P7][jPrepare] accepts plain JSON and UTF-8, rejects extra parameters and duplicate charset before execution. | [Prepare][rprepare] covers those types in `only_a_plain_utf8_charset_may_follow_the_type`. |
| Events, writes and startup | Drop a refused event and continue. Omit refused write bodies. Reject missing required skips at startup. Try a network hook with confined workers. | [Write W2–W3][jWrite] withholds refused representations. [Action A13][jAction] finds no event stream. [Option O9][jOption] needs no skips. | [Event][revent] drops refused events and continues. [Object][robject] checks write responses. [Registry][rregistry] needs no skips. [Integration tests][integration] open a file beside a confined worker. No network hook or startup failure for a missing required skip found in either suite. |
| Filters | Check the changed answer and its ETag. Expect 500 on filter failure. Never filter stored reads. | [Option O3][jOption] rejects registration. No filter behavior tests. | No filter API or corresponding tests found. |
| Slow hooks | Expect 504 after the deadline and no held writes committed. | [Action A3][jAction] and [Response H7][jResponse] expect 504 and no held writes committed. | [Time][rtime] and [Response][rresponse] assert late checks give 504 and discard held writes. |
| Result validation | Reject malformed JSON and invalid UTF-8. Test an omitted byte limit, expiry during validation and unchanged accepted bytes. | [Function F1, F9, F12][jFunction] tests unchanged bytes, malformed JSON and expiry during decoding. [Prepare P1, P5][jPrepare] covers omitted and explicit limits. | [Result][rresult] tests unchanged bytes, malformed JSON and a late hook. [Prepare][rprepare] uses omitted and explicit limits. No expiry specifically during decoding found. Both suites reject bad UTF-8, a BOM, duplicate names, lone surrogates and overflow. |
| Refusal and failure codes | Check the [failure codes](../../USAGE-CONSTRAINTS.md#failure-behavior), including 500 on hook failure. Distinguish forged and relayed refusals. Allow the code without registrations. | [Prepare P2, P4–P6, P11][jPrepare], [Read R2–R4][jRead] and [Errors E3–E6][jErrors] cover refusal, wrong types, exceptions, input limits, store faults, deadlines, forged and relayed refusals and the unregistered code. | [Prepare][rprepare], [Read][rread] and [Error][rerror] test refusals, errors and panics, input limits, store faults, deadlines, forgery, relay and no registration. Rust constrains return types at compile time. |
| Original caller and changing permissions | Allow the object but deny its member. Repeat below an owner-running parent. Recheck grants on the next call. | [Read R2, R7–R8][jRead] covers member denial and an owner-running parent separately. | [Read][rread] covers member denial, revocation and an owner-running parent. We found no test repeating the member-only denial through that parent on either host. |
| Worker agreement | Assert an older worker executes no guest code. Reject an altered reply and enforce checks on a child of an unchecked root. | No restactd worker protocol in this host. | [Process executor][process] rejects changed bytes or media type and missing verdicts. [Integration tests][integration] cover an unchecked root calling a prepared child and a worker with unexpected registrations running no verb. No test with an older worker binary found. |

[jschemas]: https://github.com/restact/restact-js/blob/6cf83f65f901f203042f7d2a230bfea7ae0548b4/packages/core/test/deploySchemas.test.ts#L472
[rguard]: https://github.com/restact/restactd/blob/a05aa521ba71d8e00f79fd38694896edbdbb0ea6/host/src/tests/site_checks_guard_tests.rs#L149
[rschemas]: https://github.com/restact/restactd/blob/a05aa521ba71d8e00f79fd38694896edbdbb0ea6/host/src/tests/http_tests.rs#L716
[defaults]: https://github.com/restact/restact-js/blob/6cf83f65f901f203042f7d2a230bfea7ae0548b4/packages/core/test/scriptProducesDefault.test.ts#L369
[integration]: https://github.com/restact/restactd/blob/a05aa521ba71d8e00f79fd38694896edbdbb0ea6/host/tests/site_checks_2373.rs
[mcp]: https://github.com/restact/restactd/blob/a05aa521ba71d8e00f79fd38694896edbdbb0ea6/host/src/mcp_facet.rs#L1886
[process]: https://github.com/restact/restactd/blob/a05aa521ba71d8e00f79fd38694896edbdbb0ea6/host/src/process_exec.rs#L10587
[jOption]: https://github.com/restact/restact-js/blob/6cf83f65f901f203042f7d2a230bfea7ae0548b4/packages/core/test/siteChecksOption.test.ts
[rregistry]: https://github.com/restact/restactd/blob/a05aa521ba71d8e00f79fd38694896edbdbb0ea6/host/src/tests/site_checks_registry_tests.rs
[jPrepare]: https://github.com/restact/restact-js/blob/6cf83f65f901f203042f7d2a230bfea7ae0548b4/packages/core/test/siteChecksPrepare.test.ts
[rprepare]: https://github.com/restact/restactd/blob/a05aa521ba71d8e00f79fd38694896edbdbb0ea6/host/src/tests/site_checks_prepare_tests.rs
[jFunction]: https://github.com/restact/restact-js/blob/6cf83f65f901f203042f7d2a230bfea7ae0548b4/packages/core/test/siteChecksFunction.test.ts
[rresult]: https://github.com/restact/restactd/blob/a05aa521ba71d8e00f79fd38694896edbdbb0ea6/host/src/tests/site_checks_result_tests.rs
[jGoal]: https://github.com/restact/restact-js/blob/6cf83f65f901f203042f7d2a230bfea7ae0548b4/packages/core/test/siteChecksGoal.test.ts
[jErrors]: https://github.com/restact/restact-js/blob/6cf83f65f901f203042f7d2a230bfea7ae0548b4/packages/core/test/siteChecksErrors.test.ts
[rerror]: https://github.com/restact/restactd/blob/a05aa521ba71d8e00f79fd38694896edbdbb0ea6/host/src/tests/site_checks_error_tests.rs
[jResponse]: https://github.com/restact/restact-js/blob/6cf83f65f901f203042f7d2a230bfea7ae0548b4/packages/core/test/siteChecksResponse.test.ts
[jObject]: https://github.com/restact/restact-js/blob/6cf83f65f901f203042f7d2a230bfea7ae0548b4/packages/core/test/siteChecksObject.test.ts
[jWrite]: https://github.com/restact/restact-js/blob/6cf83f65f901f203042f7d2a230bfea7ae0548b4/packages/core/test/siteChecksWrite.test.ts
[jAction]: https://github.com/restact/restact-js/blob/6cf83f65f901f203042f7d2a230bfea7ae0548b4/packages/core/test/siteChecksAction.test.ts
[robject]: https://github.com/restact/restactd/blob/a05aa521ba71d8e00f79fd38694896edbdbb0ea6/host/src/tests/site_checks_object_tests.rs
[rlisting]: https://github.com/restact/restactd/blob/a05aa521ba71d8e00f79fd38694896edbdbb0ea6/host/src/tests/site_checks_listing_tests.rs
[raction]: https://github.com/restact/restactd/blob/a05aa521ba71d8e00f79fd38694896edbdbb0ea6/host/src/tests/site_checks_action_tests.rs
[rresponse]: https://github.com/restact/restactd/blob/a05aa521ba71d8e00f79fd38694896edbdbb0ea6/host/src/tests/site_checks_response_tests.rs
[revent]: https://github.com/restact/restactd/blob/a05aa521ba71d8e00f79fd38694896edbdbb0ea6/host/src/tests/site_checks_event_tests.rs
[rtime]: https://github.com/restact/restactd/blob/a05aa521ba71d8e00f79fd38694896edbdbb0ea6/host/src/tests/site_checks_time_tests.rs
[jRead]: https://github.com/restact/restact-js/blob/6cf83f65f901f203042f7d2a230bfea7ae0548b4/packages/core/test/siteChecksRead.test.ts
[rread]: https://github.com/restact/restactd/blob/a05aa521ba71d8e00f79fd38694896edbdbb0ea6/host/src/tests/site_checks_read_tests.rs

## Historical comparison on 2026-12-22

The same [requests and assertions](https://github.com/restact/restact/blob/ac08d403663059cb988369454f5c56b84d29ba0e/interop/usage-constraints/experiment.mjs) ran as three
authenticated users on both implementations. The administrator controls
the shelf, the reserve catalog and the three functions that check results.
A member changes the ranking function. A reader invokes the functions.

| Configuration | Strict binding | Implicit binding |
|---|---|---|
| [restact-js at d76f2bc5](https://github.com/restact/restact-js/tree/d76f2bc5cede010344fe4c74df7681fb27c97f54), Node pool, in-memory core via Fetch | Pass | Pass |
| [restactd at 2cdbdc086](https://github.com/restact/restactd/tree/2cdbdc0861dff0b060580ef90ca06516360e4dbf), stock binary, in-memory store over HTTP | Pass | Pass |
| restactd with a [native caller](https://github.com/restact/restact/blob/ac08d403663059cb988369454f5c56b84d29ba0e/interop/usage-constraints/native.rs) registered in a separate binary | Pass | Pass |
| restactd with process isolation and a fresh filesystem store | Pass | Pass |

Both used the [same pinned QuickJS component](https://github.com/restact/restact-js/blob/d76f2bc5cede010344fe4c74df7681fb27c97f54/packages/runner/vendor/js_runner.json)
with SHA-256 `f361008769be983cd65f1998db8bcd047415fba1fcdb81c273bfeac244485d62`.
The harness checks the pin and the generated Node runner's component ID.

### What changed with each check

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

### What the permissions protect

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

### Reproduce the ordinary experiment

Use the [historical instructions and runner](https://github.com/restact/restact/blob/ac08d403663059cb988369454f5c56b84d29ba0e/interop/usage-constraints/README.md#reproduce)
at protocol commit `ac08d40` with Node 24 and the older host revisions
above. The current runner expects the registration APIs and new MCP tool
name.

### Checking the editable address itself

The [restact-js patch](restact-js.patch) and [restactd patch](restactd.patch)
are small experiments for disposable copies at the revisions above.
They compile the club's table into the host, including the isolated Rust
worker. There is no deployment flag, upload field or discovery token.
The `-checked` suffix tells the harness to enable MCP and run the
[additional assertions](https://github.com/restact/restact/blob/ac08d403663059cb988369454f5c56b84d29ba0e/interop/usage-constraints/address.mjs). Applying the patches installs the rules.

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

#### Where the contract differs from the prototypes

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

#### Results at the protected address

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

#### Changing the catalog during a call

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

#### Reproduce the address experiment

Follow the [archived patch and build commands](https://github.com/restact/restact/blob/ac08d403663059cb988369454f5c56b84d29ba0e/interop/usage-constraints/README.md#reproduce-the-address-experiment)
in a checkout of that same protocol commit. Use only disposable copies of
the old hosts. The patches play no part in the current comparison.
