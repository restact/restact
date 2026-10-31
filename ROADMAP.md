# Roadmap: from one implementer's draft to a spec others can adopt

Written 2026-10-31. This is the working plan for the next phases of REST:ACT. It records the
assessment that produced it, the constraints that shape it, and the phases in order. Each phase
names what changes, what it must not change, and how we know it is done.

## Assessment

The differentiated part of REST:ACT is the authority model: untrusted code runs as the caller,
attenuates through composition, draws on one budget, and a `GET` is provably side-effect free. The
HTTP grammar is a thin layer over AIP-136 custom methods. The protocol draft at 34,000 words and
65 feature tokens reads as one implementer's design history rather than a core others can adopt.

The use case with pull in 2026 is an agent that is asked a question no tool answers, writes a
small verb, deploys it next to the data, and calls it under the user's own authority. The
reference server already does this over MCP (restactd `DEMO.md`). stackumi is the product built
on the whole stack: a multiuser workspace whose every screen is a view verb.

Gaps a reviewer would raise, in order of weight:

1. Scope. The draft carries delegation, an LLM connector, secrets, mediated egress and more as
   normative text in the protocol document.
2. A function reads its input from a `GET` request body, which RFC 9110 gives no semantics and
   intermediaries drop. The `?input=` form is optional and behind a token.
3. Property values are UTF-8 strings only (see "The property value model" below).
4. A verb has no input or output schema, so an agent sees an opaque string in and out.
5. Code upload is optional, so the mandatory core is AIP-136 plus a discovery document.
6. One private implementation, no licence, no release, no second implementer.
7. Comparisons omit the closest cousins (Extism, Shopify Functions).

## Constraints

stackumi embeds restactd as a Cargo git dependency pinned to an exact revision, deploys 103
JavaScript verbs, and links to the protocol draft by filename from 17 documents. Every spec
change goes through stackumi's `docs/spec-changes.md` for approval. So:

- Reorganize text freely. Keep the core under the filename `draft-byrd-restact-protocol-00.md`.
- Change wire behavior only additively, each addition behind a feature token, so the pinned
  revision and every deployed verb keep working. stackumi adopts through its rev-bump skill.
- Never require a change to an existing verb.
- Nothing stackumi uses is deleted. Delegation, secrets, mediated egress, the LLM connector and
  presentation verbs move to extension documents; their tokens keep their names.

Facts that make the plan cheap, checked against `restactd/host/src/discovery.rs` and the stackumi
client:

- restactd advertises `data-plane`, `composition`, `code-management`, `query-input` and
  `verb-reference-deployment` unconditionally. Promoting them to core is spec text only.
- The stackumi client invokes functions with `?input=`, never a `GET` body.
- 86 of stackumi's 103 verbs store JSON by stringifying into string properties, and 62 use
  per-property compare-and-swap. A string is a JSON value, so typed values are backward
  compatible: a stored string stays a string and no verb has to change.
- The `rest-act:plugin@0.1.0` WIT package freezes at the first public release. Until then the
  `object` interface's signatures may change outright; after it, every existing method is a
  permanent baseline.
- The feature-token registry already lets a row name an extension draft as its reference
  (`presentation-verbs` does).

## The property value model

Today every user-data member value is a UTF-8 string, on the data plane and in the `object`
interface, and a server MAY refuse a non-string member with `422`. The costs of that, as they
show up in stackumi:

- Any structured value is a JSON blob in one string property. 86 of 103 verbs parse JSON out of
  properties and 62 use compare-and-swap on them.
- Concurrency granularity is the blob. Two writers changing different fields of one blob conflict
  on CAS and must retry or merge in verb code. The block-editing verbs carry a
  revision-and-operations layer in JavaScript to cope.
- Authorization granularity is the blob. Property ACLs, `final` and `inherit` apply per property,
  so nothing inside a blob can have its own rule. The workaround is more objects, one per row.
- The data plane is opaque to a generic client. `GET /obj` returns strings of JSON, an MCP
  resource shows a string, OpenAPI cannot type the members, and `filter=key=value` is whole-string
  equality.
- Type fidelity is each verb's job: `String(Number(v))`, `"true"` and `"false"`, and
  `{"count":"1"}` for every external reader.
- Changing one field re-parses and re-serializes the whole blob inside the verb, charged to the
  caller.

The fix is three parts, decided separately:

| Part | Decision | Where |
|---|---|---|
| Typed values: a property holds any JSON value | Do it, before the WIT freeze and before publish | Phase 1 |
| Sub-path writes: write or CAS at a JSON Pointer inside a value | Do it, additive, one token. A new method is allowed after the freeze, and the core profile does not include object data access, so it can follow publish | Phase 5, `object-patch-at` |
| Nested ACLs: an access rule on a path inside a value | Reject. The property stays the authorization unit; an application that needs a finer boundary uses more objects, as stackumi does with one object per row. Record the rule in the core. | Phase 4 text |

Typed values fix the wire typing, filtering and fidelity costs. Sub-path writes fix the
concurrency cost. Rejecting nested ACLs keeps the policy model and its security-sensitive
evaluation code where they are.

## What popularity needs that correctness does not

Specs do not get popular. Products do, and the spec rides along: OpenAPI on Swagger UI, GraphQL on
Relay and Apollo, MCP on Claude Desktop. So the order below puts the first-hour experience ahead
of the text, and reuses what already exists:

- One sentence people retell: "an MCP server that lets the agent write its own tools, safely."
  The audience compares against Cloudflare Workers for Platforms and plain MCP servers, not gRPC.
- The spelling is settled: REST:ACT in prose, `restact` as the machine name (visual identity,
  2026-10-15). `restact.org` and `restact.dev` are owned and `restact` is the searchable form, so
  the site, titles and package names use it. No rename.
- Two placeholder sites exist with the identity done and Cloudflare Workers deployment working:
  `../restact-site` (restact.org and .dev) and `../website` (stackumi.com). Both are one Astro page
  with `noindex` and a `robots.txt` disallow. What they need is content, not infrastructure.
- restactd already publishes a Starlight documentation site to GitHub Pages, and stackumi
  publishes its own. The landing page links to them; moving them under restact.org is optional
  and later.
- The second implementation is the distribution channel, not a proof. As an npm package that adds
  `:verb` endpoints to an existing Hono or Express app, running the shipped JavaScript runner
  component through jco, it is the install path for the ecosystem where adoption happens.
- The playground is the credibility proof. A project that claims to run hostile code safely runs a
  public playground. The in-memory mode with no data directory is already ephemeral; one
  container per visitor with a short lifetime behind the existing limits is small work.
- Metrics that are not stars: verbs deployed in the playground by strangers, npm downloads, MCP
  registry installs, and discovery documents seen on hosts we did not run.

## Phases

### Phase 1. The pre-publish window

Everything that is cheap only while the repositories are private and the WIT package is unfrozen.

- Decide whether to move restactd and restact-specs to a `restact` GitHub organization. A
  transfer is free now and GitHub redirects; after publish it costs links. Optional.
- Add a LICENSE to this repository and to restactd matching the provisional
  `Apache-2.0 OR MIT` already in restactd's `Cargo.toml`. Close stackumi #277 or record the
  decision there.
- Run a secret scan over both histories before any visibility change. Neither `gitleaks` nor
  `trufflehog` is installed yet; install one and keep it in CI.
- Typed property values (below).
- `verb-schemas`: optional `inputSchema` and `outputSchema` (JSON Schema) accepted at deploy and
  returned in `meta` and discovery; verbsmith maps them onto MCP tool schemas. Pulled forward
  because without it an agent-written verb is a tool that takes a string.
- Freeze `rest-act:plugin@0.1.0`.
- Make restact-specs public first, then restactd. stackumi stays private for as long as wanted.
- Tag restactd `v0.1.0` with the existing release scripts. Push the Docker image to a public GHCR
  path.

Done when: both repositories are public with a licence, a tagged release and a public image
exist, and the WIT package is declared frozen.

#### Typed property values

A property holds any JSON value, on the data plane and in the `object` interface. The draft
already reserves this as an increment. It goes in this phase because the WIT package freezes
at the end of it: before the freeze `get`, `set`, `set-at-if` and the query row can change signature; after
it the string methods are a mandatory baseline forever and typed access is a second parallel API.

Scope in restactd:

- The property type changes from a map of string to string to a map of string to JSON value, in
  24 non-test files (203 occurrences). Postgres already stores attributes as jsonb and the file
  store serializes through serde, so storage changes little.
- The object entity tag canonicalizes nested JSON deterministically (RFC 8785 style).
- The listing filter gains typed comparison; the query cursor's order value becomes typed.
- The `object` interface's values become a JSON value type. The JS and Python runner bridges hand
  a verb a string for a string and a parsed value for anything else.
- The data plane accepts any JSON member value; the `422` non-string refusal goes away.
- The companion OpenAPI extension schema, the conformance suite and the spec text follow.
- Designed with the Phase 5 sub-path write in mind: JSON equality for the compare-and-swap
  `expected` value is defined on the canonical form, and JSON Pointer is named as the path
  syntax, so `object-patch-at` later is a pure addition and not a second redesign.

Compatibility: a string is a JSON value, so every stored property and every deployed verb keeps
working. Only a verb that writes a typed value sees new behavior. stackumi's 17 verbs that parse
JSON out of properties can migrate one at a time or never; ADR-0012's "all values strings" tables
become an optional simplification later, not required work.

Cost: roughly one to two focused weeks, against the host's 3,388 tests. Policy
evaluation code touches the new type, so the review is the security kind.

Done when: a typed `PUT` round-trips through the data plane and a verb, the entity tag is stable
across equivalent serializations, the filter compares a number as a number, and every existing
stackumi verb passes unchanged against the new revision.

### Phase 2. The public face

- `restact.org` landing page in `../restact-site`: the sentence, a two-minute recording of the
  forge loop from restactd `DEMO.md`, the playground, and install paths for Docker, the MCP
  bridge and later npm. Links to the restactd documentation site and the rendered drafts.
  Canonical `restact.org`, `restact.dev` redirected. Remove `noindex` and the `robots.txt`
  disallow.
- Rendered drafts published from the existing `render.yml`, replacing the "link the rendered
  draft" TODO in the README.
- Playground: one ephemeral restactd per visitor, in-memory, short lifetime, existing limits and
  quotas, authentication-free on its own origin only.
- verbsmith listed in the MCP registries.
- README comparisons lead with Cloudflare Workers for Platforms, MCP, Extism and Shopify
  Functions; the AIP and OData lineage moves to the spec. Replace the two "hosted demos" TODO
  markers.
- One launch post built around the sentence.
- `stackumi.com` in `../website`: stays the placeholder until the product decision; when a
  hosted read-only showcase with the three demo users exists, it links there as the "and it
  scales to a whole application" proof. One wedge story first.

Done when: a stranger can read the sentence, watch the loop, deploy a verb in the playground and
install the MCP bridge without cloning anything.

### Phase 3. The npm package, which is also the second implementation

A new repository: the core profile only, in TypeScript, as middleware for Hono and Express,
running JavaScript verbs through the shipped runner component via jco. It exists to be
installed, and as a side effect it finds which MUSTs are restactd habits. Every finding becomes
a spec PR here.

Done when: `npm install` plus ten lines gives an existing app a working `:verb` endpoint that
passes the core profile, and the spec changes it forced are merged.

### Phase 4. Spec split and conformance profile (parallel with 2 and 3)

Docs and one file. Important for anyone who evaluates seriously, not for the first hour.

#### Split the draft

No host, WIT or token change, so no stackumi rev bump. One PR per extension draft so each is
reviewable. One entry in stackumi's spec-change log covers the phase.

The core keeps its filename and shrinks to roughly a third of today's text: introduction,
terminology, conformance, addressing, method semantics, resolution, the capability model and WIT
contract, the deployment profile, limits, composition, the policy model with runs-as-caller and
runs-as-owner, the consistency vocabulary, errors, discovery, a trimmed security section, IANA.

Four extension drafts take the rest, cut along existing section boundaries:

| Extension draft | Sections it absorbs | Approx. words |
|---|---|---|
| REST:ACT Objects and Data | native representation, object binding, listing and query, object data access, declared data properties, accessor verbs, collections, conditional requests, verb history, asynchronous operations, JSON:API | 7,500 |
| REST:ACT Events | events, publishing, SSE delivery, verb subscriptions, lifecycle hooks, schedules | 4,000 |
| REST:ACT Identity and Delegation | path-scoped sub-tokens, delegated tokens, client actors, the provenance facet, operator ownership recovery | 5,000 |
| REST:ACT Connectors | model completion, the mediated outbound call, the mediated secrets mount, the LLM providers registry | 4,700 |

Presentation Verbs already exists as an extension and is unchanged.

Three spec-text decisions ride in the same pass:

- The `?input=` query parameter becomes the core input form for a function. Body input becomes
  the option. The `query-input` token is kept as always-true for old clients and marked so.
- Code upload through the reference deployment profile becomes mandatory. `code-management` and
  `verb-reference-deployment` are kept as always-true tokens.
- The recursive grammar beyond `/obj:verb/<property>` is marked an extension point rather than
  core behavior.

Each registry row gains a "defined in" reference. `render-draft.sh` already takes a filename.
The link checker in CI verifies the moved anchors.

Done when: the core renders under 13,000 words, every extension renders, every registry row
names its defining document, and stackumi's link check passes against the new tree.

#### Conformance core profile

The suite in `restactd/conformance` already gates checks on advertised tokens. Add a core profile
flag that runs only the checks the split core requires, and reclassify the five promoted tokens
from optional to core. One file changes.

Done when: `restact-conformance --profile core` passes against restactd and lists which checks it
ran.

### Phase 5. Remaining host features

One token, one restactd PR, one ADR each. stackumi bumps into them at its own pace.

- `object-patch-at`: a write, or a compare-and-swap, at a JSON Pointer inside a property value,
  gated exactly like `set-at-if` and under the same rule that a CAS commits against committed
  state and is not admitted under atomic-invocation buffering. This is what lets an editor CAS
  one block instead of a whole page blob. It depends on typed values.
- `query-method`: accept HTTP `QUERY` for a function as an alternative to `?input=`.

### Later, only after Phase 3

Submit the core as an independent-stream `-00` if a second implementer exists. Take the WIT
package to the Bytecode Alliance separately. Otherwise leave REST:ACT as a GitHub specification,
which is how OpenAPI and JSON:API grew. Nothing here helps adoption, so nothing here is urgent.

## Left alone on purpose

- Renaming "verb" or "REST:ACT". The spelling was settled on 2026-10-15, the domains and
  identity exist, and a rename touches thousands of occurrences and 103 verb files for a
  reviewer-confusion benefit. Mitigation: a terminology note in the core and consistent use of
  "method" for the HTTP method.
- Deleting delegation or the LLM connector. stackumi uses them. They move, they do not go.
- Access rules on a path inside a value (nested ACLs). The property stays the authorization unit;
  see below.
