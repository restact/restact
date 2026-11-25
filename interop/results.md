# Interoperability results

Results of 2026-11-25. One JavaScript function, deployed and called by one script, on more than
one host. The [guide](README.md) says what a client needs; this page records what happened.
These results will be re-run at the release candidate.

Two things are reported separately and must not be read as one. The **workflow** shows that a
function can be deployed and called the same way on each host. **Core conformance** shows whether
a host passes the core profile of the conformance suite. A host can succeed at the first and not
pass the second.

The `restactd` and `restact-js` repositories become public at the open-source release. Until then
the links to them, and the commands below that fetch from them, work only for people with access.

## Revisions

| Item | Value |
|---|---|
| `restactd` | commit `5241d9bbc4045bbd1e7ec6c6ec64134cf93b2958`, release `nightly-20261125` |
| `restact-js` | commit `c9ef9be6763c29cacf8a6c68b927116a3f3bdb9c` |
| Specification | commit `395c171a86ba9e60a07003a70d9fcb33207b0474` |
| WIT package | `rest-act:plugin@0.1.0`, not frozen; digest `b679e0240dd40649fe26289ae57a60a325f509bb3ea8e5aaf9c6e6bff188c28f` (see below) |
| `restactd` archive, `x86_64-unknown-linux-gnu` | sha256 `b540fbe91b8292d58f2351473131253579d83e444c5ae987ad9717c40c2740bd` |
| `restact` client archive | sha256 `31cf7420910f8551cd0f90f4cca8f03ca97dcd0e24824f4f8953feb8d3f5c011` |
| `restact-conformance` archive | sha256 `cac848cad3a8b3fadf8c8aed503e92c7ebb560b3e9fb8076e90c98310a8d165a` |
| `js_runner.wasm` in the `restactd` archive | sha256 `d31de8cdb02da18b9ea951bc983fb65081c5f62e634a3bc8f6d1847f6bca3b45` |
| `js_runner.wasm` vendored in `restact-js` | sha256 `d7e4ac38341505eae13b697c98b04b850476dc6ec0f3b07a612a34d16461b991`, the runner of release `nightly-20261123` |
| Workflow script | sha256 `2ec76e1c77dd7845dd5553211af42912be3b2eabc2aaeffbbab64a1900943d28` |
| Tools and system | Node 22.23.4, pnpm 12.15.0, Linux 7.2.15 on x86_64 |

The WIT digest is the output of this command, run in the `restactd` checkout at the commit above:

    (cd wit && export LC_ALL=C && sha256sum *.wit) | sha256sum

Each archive was checked against the `checksums.txt` of its release. The nightly releases carry
no attestation, so the sha256 values above are the record. Nightly assets are kept for 90 days
after their tag date. After that, run `make release-local VERSION=0.0.0-dev` in a `restactd`
checkout at the commit above. It runs the release scripts and writes tarballs of the same layout,
runners and fixtures included, into `dist/`; their hashes differ from the table. It needs Docker
on Linux. Extract them and point `RD`, `CLI`, `CONF` and `FIX` as described under Reproducing.

Both hosts run restactd's QuickJS runner component, built at two different releases; the table
gives each build's hash. The runs show that the host-side protocol surface, discovery, deployment,
invocation and policy, is portable between two server implementations. They do not show that two
independent JavaScript engines agree.

## Workflow

The script is listed in full at the end. It drives the released `restact` client, with `curl` for
the `OPTIONS` request, and uses the same JavaScript source on every host. Only `RESTACT_URL` and
the credential changed between hosts. Steps W1 to W8 are the steps of the [guide](README.md).

| Configuration | Result | Object binding | Notes |
|---|---|---|---|
| `restactd`, in-process, authentication on | pass, W1 to W8 | `strict`, so W2 created the anchor | |
| `restactd`, `RESTACT_ISOLATION=process`, authentication on | pass, W1 to W8 | `strict`, so W2 created the anchor | |
| `restact-js`, `examples/hono-node` (Node worker pool), unmodified | pass, W1 to W8 | `implicit`, so W2 was not needed | The example listens on a fixed port, so it and the script ran inside a private network namespace. |
| Control: `restactd` started without the JavaScript runner | fail at W1, as intended | | `acceptedSourceLanguages` lacks `text/javascript`. |

Two observations were recorded and not asserted, because the drafts leave them open:

- The `meta` body differs in shape. `restactd` returns the route and a verb descriptor with its
  capability envelope, limits and source media type. `restact-js` returns the verb's discovery
  entry and its owner.
- The `Allow` header of `OPTIONS` on the verb's `meta` property is `GET, OPTIONS` on `restactd`
  and `GET, HEAD, OPTIONS` on `restact-js`.

The response `Content-Type` of the invocation was not captured, so no result is reported for it.

## Core conformance

The core profile of `restact-conformance` was run with `--profile core`, using the one binary in
the revisions table on every configuration.

**Claim rule.** A host passes the core profile on a configuration, at a suite revision, when that
one run exited 0, printed no FAIL line, and skipped no check for a missing harness input. A WARN
is a `SHOULD` check and does not block the claim. Every other skip is listed with its reason and
does not block it.

| Configuration | Exit | Pass / fail / warn / skip | Mandatory failures | Warnings | Skips for a missing harness input | Passes core |
|---|---|---|---|---|---|---|
| `restactd`, in-process, `implicit` binding | 0 | 153 / 0 / 0 / 5 | none | none | none | yes |
| `restactd`, `RESTACT_ISOLATION=process`, `implicit` binding | 0 | 154 / 0 / 0 / 4 | none | none | none | yes |
| `restact-js`, through its own conformance harness | not shown by the harness; non-zero follows from the FAIL | 92 / 1 / 2 / 67 | `AUTHZ/ROOT-SCOPE-DEFINE-403` | `CORE/LIM-02`, `CORE/LIM-05` | `AUTHZ/ROOT-SCOPE-REPLACE-403` | **no** |

`restactd` was run with `implicit` binding because the suite's setup deploys its fixtures onto
objects that do not exist, which `strict` binding refuses. The workflow table above used `strict`.

### Skips

`restactd`, in-process (5): `CORE/RESERVED-READSET-01` (targeted invalidation advertised, its
headers are governed by the Events document), `CORE/RESERVED-DELEG-AUD-01` (delegated tokens
advertised, governed by the Delegation document), `CONS/ATOMIC-DISCARD` (the server advertises a
weaker consistency level), `IDENT/REAL` and `IDENT/REAL-PY` (feature `identity-real` not
advertised).

`restactd`, process isolation (4): the same, without `CORE/RESERVED-READSET-01`.

`restact-js` (67): one names a missing harness input, `AUTHZ/ROOT-SCOPE-REPLACE-403` (its harness
does not set `RESTACT_TOKEN_OPERATOR`, so there is no existing root verb to replace). Every other
skip is a feature the host does not advertise, a source language it does not accept
(`text/x-python`), a weaker consistency level, or a behavior the host lacks (it does not honor
`Idempotency-Key`, and exposes no properties for a deployed verb). The features involved include `async-operations`, `binary-values`,
`event-subscriptions`, `object-policy-read`, `object-query`, `openapi-document`, `prop-matchers`,
`readers-matchers`, `runs-as-owner`, `verb-conditional-requests` (`OPT/COND-01`, `OPT/COND-02`,
`OPT/CODE-01`), `verb-not-deployed`, `verb-private-default`, `verb-schemas`, the caller-identity
features and `compose-patterns`.

The full list is in the output of a run (see Reproducing).

### `restact-js` does not pass core

- **`AUTHZ/ROOT-SCOPE-DEFINE-403` fails.** The check has an ordinary credential define a verb at
  the server root, `:confrootd`, and wants `403`. The host answers `201` and deploys it.
- **`AUTHZ/ROOT-SCOPE-REPLACE-403` is skipped for a missing harness input.** The `restact-js`
  harness does not set `RESTACT_TOKEN_OPERATOR`, so the check has no existing root verb to
  replace. Under the claim rule that skip alone is enough to withhold the claim.
- **`CORE/LIM-02` warns.** The check wants `429` for a runaway loop. The host reaches its
  two-second time limit first and answers `504`.
- **`CORE/LIM-05` warns.** The host refuses a `mem_mb` below 24 with `501`, where the check
  wants `201`.

`CORE/LIM-01` passes: a verb that exhausts its memory limit gets `507`.

The two root-scope checks are in the suite release the run used. The `restact-js` list of
[expected results](https://github.com/stackumi/restact-js/blob/c9ef9be6763c29cacf8a6c68b927116a3f3bdb9c/packages/hono/test/conformance/expected.ts)
pins the suite of release `nightly-20261122` and does not include them. The harness reported
`core: 4 problem(s)` and exited non-zero: the unexpected FAIL, the pass count (92, where the list
expects 90), the skip count (67, where it expects 68) and the skipped root-scope check. Its
HTTP-verbs pass matched its expected results, with 21 passed and 1 skipped.

### How the `restact-js` run departs from the suite as shipped

The suite's own setup cannot run against `restact-js`. It deploys one fixture with a compute
limit, `fuel`, and a server with no per-verb compute limit must answer `501` to that parameter,
so the setup stops. The `restact-js` harness therefore differs from the shipped suite in these
ways:

- It runs with `RESTACT_CONFORMANCE_NO_SETUP=1`, so the suite deploys nothing itself.
- It deploys JavaScript ports of the fixtures through `POST /v1/modules` beforehand, at the
  routes the suite expects. A port can drift from the fixture it stands in for.
- It deploys the slow-verb fixture without `fuel`.
- It enables its MCP endpoint.
- It does not show the binary's exit code. The non-zero exit in the table is inferred from the
  FAIL line and the harness's own rules.

## Reproducing

The commands assume `$RUN` is an empty working directory, and `$TAG` is `nightly-20261125`. The
downloads are untrusted data, so each goes in its own directory.

Fetch and check the three archives, one directory each, from the `restactd` release:

    gh release download $TAG -R stackumi/restactd -D $RUN/dl-host -p 'restactd-v0.0.0-nightly.20261125-x86_64-unknown-linux-gnu.tar.gz' -p checksums.txt
    gh release download $TAG -R stackumi/restactd -D $RUN/dl-cli  -p 'restact-v0.0.0-nightly.20261125-x86_64-unknown-linux-gnu.tar.gz' -p checksums.txt
    gh release download $TAG -R stackumi/restactd -D $RUN/dl-conf -p 'restact-conformance-v0.0.0-nightly.20261125-x86_64-unknown-linux-gnu.tar.gz' -p checksums.txt
    (cd $RUN/dl-host && sha256sum --check --ignore-missing checksums.txt)

Repeat the check in `dl-cli` and `dl-conf`, then extract each archive into its own directory. Set
`RD` to the extracted `restactd` directory, `CLI` to `bin/restact` in the extracted `restact`
client directory, `CONF` to the extracted `bin/restact-conformance`, and `FIX` to the
`share/restact-conformance/fixtures` directory of the conformance archive.

**Workflow on `restactd`.** Start a host with authentication on, mint a token, and run the script.
For process isolation add `RESTACT_ISOLATION=process`, a fresh `RESTACT_DATA_DIR` and a fresh
`RESTACT_COMPILE_CACHE_DIR` outside the data directory. Under `env -i` an isolating host refuses
to boot without the cache directory.

    SECRET=$(openssl rand -hex 32)
    env -i PATH="$PATH" RESTACT_BIND=127.0.0.1:9272 RESTACT_JWT_SECRET="$SECRET" "$RD/bin/restactd" &
    HOST=$!
    until curl -sf -o /dev/null http://127.0.0.1:9272/.well-known/restact; do kill -0 "$HOST" || exit 1; sleep 0.2; done
    TOKEN=$(RESTACT_JWT_SECRET="$SECRET" "$RD/bin/restactd" token mint --sub interop-user --ttl 1h)
    RESTACT_URL=http://127.0.0.1:9272 RESTACT_TOKEN="$TOKEN" CLI="$CLI" OUT="$RUN/wf/r1" sh workflow.sh
    kill "$HOST"

**Workflow on `restact-js`.** In a clone of the `restact-js` repository at the commit above, run
`pnpm install --frozen-lockfile`, then `pnpm build`, then
`pnpm --filter @restact/example-hono-node start`. The example prints a `TOKEN=` line and listens
on `127.0.0.1:8787` under `/restact`. Run the script with `RESTACT_URL=http://127.0.0.1:8787/restact`
and that token. The port is fixed, so this run used a private network namespace
(`unshare --user --map-root-user --net`, then `ip link set lo up`) for the example and the script.

**Core conformance on `restactd`.** Start the host as above with `RESTACT_OBJECT_BINDING=implicit`,
`RESTACT_ADMIN_RESET=sub:conf-operator` and `RESTACT_ADMIN_REOWN=sub:conf-operator`, and for the
second run `RESTACT_ISOLATION=process RESTACT_POLICY_INHERITANCE=1` with a fresh `RESTACT_DATA_DIR`
and `RESTACT_COMPILE_CACHE_DIR`. Mint tokens with `restactd token mint`: `alice` and `bob` with
`--scope identity:disclose`, `gina` with `--group builders`, `client:conformance`, `conf-operator`,
`conf-deleg-reg` and `conf-deleg-door`. The token for `RESTACT_TOKEN_DELEGATED_AUD` is a token for
subject `alice` with an `aud` claim of `restact-delegated`, which `token mint` does not set; sign
one HS256 token by hand with `exp` an hour ahead. Then run:

    env -i PATH="$PATH" RESTACT_BASE_URL=http://127.0.0.1:9272 \
      RESTACT_CONFORMANCE_TOKEN="$ALICE" RESTACT_TOKEN_ALICE="$ALICE" RESTACT_TOKEN_BOB="$BOB" \
      RESTACT_TOKEN_GROUPS="$GINA" RESTACT_TOKEN_CLIENT="$CLIENT" RESTACT_TOKEN_OPERATOR="$OPER" \
      RESTACT_TOKEN_DELEGATED_AUD="$DAUD" RESTACT_TOKEN_DELEG_REG="$DREG" RESTACT_TOKEN_DELEG_DOOR="$DDOOR" \
      RESTACT_FIX_DEMO="$FIX/demo.wasm" RESTACT_FIX_WC="$FIX/word_count.wasm" \
      RESTACT_FIX_NET="$FIX/netizen.wasm" RESTACT_FIX_COUNTER="$FIX/counter.js" \
      RESTACT_FIX_HTTP="$FIX/http_probe.wasm" RESTACT_CONFORMANCE_TIMING=1 \
      "$CONF" --profile core; echo "exit $?"

**Core conformance on `restact-js`.** In the clone, with both paths absolute:

    RESTACT_CONFORMANCE_BIN="$CONF" RESTACT_CONFORMANCE_FIXTURES="$FIX" pnpm conformance

The harness runs the core profile, then the HTTP-verbs profile. Read the core pass.

### The workflow script

This is `workflow.sh` as it ran, with sha256
`2ec76e1c77dd7845dd5553211af42912be3b2eabc2aaeffbbab64a1900943d28`. It needs `jq`, `curl` and the
`restact` client. Its W6 step mentions `Content-Type`, but `restact -v` does not print response
headers, so the content type was not captured.

```sh
#!/bin/sh
# One portable deployment workflow. Inputs: RESTACT_URL, RESTACT_TOKEN (env), CLI (path to restact), OUT (dir).
# Only RESTACT_URL and RESTACT_TOKEN differ between hosts. Each step writes $OUT/<step>.{out,err,exit}.
set -u
: "${RESTACT_URL:?}" "${RESTACT_TOKEN:?}" "${CLI:?}" "${OUT:?}"
export RESTACT_URL RESTACT_TOKEN
mkdir -p "$OUT"
D=$(mktemp -d "${TMPDIR:-/tmp}/wf.XXXXXX") || exit 2
trap 'rm -rf "$D"' EXIT
printf 'function invoke(input) { return "Hello, " + input + "!"; }\n' > "$D/greet.js"
cp "$D/greet.js" "$D/hello.js"
printf '{}\n' > "$D/anchor.json"
( umask 077; printf 'Authorization: Bearer %s\n' "$RESTACT_TOKEN" > "$D/hdr" )

fail() { echo "WORKFLOW FAIL at $1: $2" >&2; echo "FAIL $1: $2" >> "$OUT/summary.txt"; exit 1; }
ok()   { echo "ok   $1${2:+: $2}"; echo "ok $1${2:+: $2}" >> "$OUT/summary.txt"; }
# run STEP CMD...: captures stdout, stderr and exit code
run() { s=$1; shift; "$@" > "$OUT/$s.out" 2> "$OUT/$s.err"; echo $? > "$OUT/$s.exit"; return "$(cat "$OUT/$s.exit")"; }
: > "$OUT/summary.txt"

# W1 discover
run W1 "$CLI" discover --raw || fail W1 "discover exit $(cat "$OUT/W1.exit")"
jq -e . "$OUT/W1.out" > /dev/null || fail W1 "discovery is not JSON"
SVC='(.service // .)'
need=""
for t in query-input verb-reference-deployment code-management source-languages; do
  jq -e --arg t "$t" "$SVC.features | index(\$t)" "$OUT/W1.out" > /dev/null || need="$need $t"
done
[ -z "$need" ] || fail W1 "features missing:$need (text/javascript deployment is not advertised)"
jq -e "$SVC.acceptedSourceLanguages | index(\"text/javascript\")" "$OUT/W1.out" > /dev/null \
  || fail W1 "acceptedSourceLanguages does not contain text/javascript"
BINDING=$(jq -r "$SVC.objectBinding // \"implicit\"" "$OUT/W1.out")
jq "{version: $SVC.version, features: $SVC.features, objectBinding: ($SVC.objectBinding // \"implicit\"), consistency: $SVC.consistency, acceptedSourceLanguages: $SVC.acceptedSourceLanguages}" "$OUT/W1.out" > "$OUT/W1.facts.json"
ok W1 "objectBinding=$BINDING"

# W2 anchor (strict binding only)
if [ "$BINDING" = strict ]; then
  jq -e "$SVC.features | index(\"data-plane\")" "$OUT/W1.out" > /dev/null || fail W2 "strict binding but no data-plane token"
  run W2 "$CLI" put interop "$D/anchor.json" || fail W2 "put exit $(cat "$OUT/W2.exit")"
  ok W2 "anchor created"
else
  echo "n/a" > "$OUT/W2.out"; ok W2 "skipped, binding is $BINDING"
fi

# W3 deploy, server's born policy
run W3 "$CLI" deploy "$D/greet.js" --verb interop:greet --kind function || fail W3 "deploy exit $(cat "$OUT/W3.exit")"
ok W3

# W4 listed for the same credential
run W4 "$CLI" discover --raw || fail W4 "discover exit $(cat "$OUT/W4.exit")"
jq -e '[ ((.service // .).verbs // .verbs // [])[] | select((.route=="interop:greet") or (.route=="interop" and (.verb.name=="greet" or .name=="greet"))) | (.verb // .) | select(.name=="greet" and .kind=="function") ] | length > 0' "$OUT/W4.out" > /dev/null \
  || fail W4 "interop:greet (function) not listed in discovery"
ok W4

# W5 meta: OPTIONS first, then GET if Allow names GET. Body recorded, shape not asserted.
curl -sS -o "$OUT/W5.options.body" -D "$OUT/W5.options.headers" -X OPTIONS -H "@$D/hdr" "$RESTACT_URL/v1/interop:greet/meta" > "$OUT/W5.out" 2> "$OUT/W5.err"
echo $? > "$OUT/W5.exit"
ALLOW=$(grep -i '^allow:' "$OUT/W5.options.headers" | tr -d '\r' | head -1)
echo "$ALLOW" > "$OUT/W5.allow"
case "$ALLOW" in
  *GET*) run W5get "$CLI" get 'interop:greet/meta' || fail W5 "get meta exit $(cat "$OUT/W5get.exit")"
         jq -e 'type=="object"' "$OUT/W5get.out" > /dev/null || fail W5 "meta body is not a JSON object"
         ok W5 "OPTIONS $ALLOW; GET meta is an object" ;;
  *)     ok W5 "OPTIONS answered '$ALLOW'; no GET, meta not read" ;;
esac

# W6 invoke; record the response Content-Type
run W6 "$CLI" call interop:greet --query input=Ada || fail W6 "call exit $(cat "$OUT/W6.exit")"
[ "$(cat "$OUT/W6.out")" = "Hello, Ada!" ] || fail W6 "body is not exactly 'Hello, Ada!'"
"$CLI" -v call interop:greet --query input=Ada > /dev/null 2> "$OUT/W6.verbose" || true
grep -i 'content-type' "$OUT/W6.verbose" > "$OUT/W6.contenttype" 2>/dev/null || true
ok W6

# W7 public deploy
run W7 "$CLI" deploy "$D/hello.js" --verb interop:hello --kind function --exec public || fail W7 "deploy exit $(cat "$OUT/W7.exit")"
ok W7

# W8 anonymous invoke: no credential at all
run W8 env -u RESTACT_TOKEN "$CLI" call interop:hello --query input=Ada || fail W8 "anonymous call exit $(cat "$OUT/W8.exit")"
[ "$(cat "$OUT/W8.out")" = "Hello, Ada!" ] || fail W8 "anonymous body is not exactly 'Hello, Ada!'"
ok W8
echo "WORKFLOW PASS"
```
