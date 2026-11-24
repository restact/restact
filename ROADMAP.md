# Roadmap: from one implementer's draft to a spec others can adopt

Written 2026-10-31. This is the working plan for the next phases of REST:ACT. It records the
assessment that produced it, the constraints that shape it, the property value decision, and the
order of the phases. The work itself is tracked in the [REST:ACT open-source release
project](https://github.com/orgs/stackumi/projects/2) and its issues, one tracker per phase
(see "Phases"); this file holds only what an issue list cannot: the argument.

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

Status on 2026-11-10, after the split (restact#40) and its decisions (restact#45, restact#81):

- Gap 1 is closed. Delegation, the LLM connector, secrets and mediated egress are in extension
  drafts, as are objects and data, events, and the MCP facet.
- Gap 2 is closed. Every server accepts `?input=` and advertises `query-input`; body input is the
  option.
- Gap 5 stands by decision. Code upload stays optional, so that a server whose verbs are deployed
  through another channel conforms. A server that serves the upload endpoint advertises
  `code-management` and `verb-reference-deployment`.

## Constraints

stackumi embeds restactd as a Cargo git dependency pinned to an exact revision, deploys 103
JavaScript verbs, and links to the protocol draft by filename from 17 documents. Every spec
change needs a maintainer's approval, after the maintainers check the deployed clients it could
affect, stackumi's among them ([CONTRIBUTING.md](CONTRIBUTING.md)). So:

- Reorganize text freely. Keep the core under the filename `draft-byrd-restact-protocol-00.md`.
- Change wire behavior only additively, each addition behind a feature token, so the pinned
  revision and every deployed verb keep working. stackumi adopts through its rev-bump skill.
- Never require a change to an existing verb.
- Nothing stackumi uses is deleted. Delegation, secrets, mediated egress, the LLM connector and
  presentation verbs move to extension documents; their tokens keep their names.

Facts that make the plan cheap, checked against `restactd/host/src/discovery.rs` and the stackumi
client:

- restactd advertises `data-plane`, `composition`, `code-management`, `query-input` and
  `verb-reference-deployment` unconditionally. Promoting them to core is spec text only. Only
  `query-input` was promoted (restact#45); the other four stay optional.
- The stackumi client invokes functions with `?input=`, never a `GET` body.
- 86 of stackumi's 103 verbs store JSON by stringifying into string properties, and 62 use
  per-property compare-and-swap. A string is a JSON value, so typed values are backward
  compatible: a stored string stays a string and no verb has to change.
- The `rest-act:plugin@0.1.0` WIT package freezes at the first public release that is not a
  release candidate. Until then the `object` interface's signatures may change outright; after it,
  every existing method is a permanent baseline.
- The feature-token registry already lets a row name an extension draft as its reference
  (`presentation-verbs` does).
- The JavaScript runner component runs unmodified in Node through jco with the published WASI
  shim (measured 2026-11-01: 6.5 ms to instantiate, 0.15 ms per invoke, error codes and the
  runner's 24 MiB heap cap intact). Node cannot interrupt wasm externally, so a Node host runs each
  invocation in a worker thread with a wall-clock deadline; adding `rquickjs`'s opcode interrupt
  handler (`set_interrupt_handler`) inside `js-runner` also gives the runner a built-in step bound
  on runtimes without `worker_threads` (such as Hono on Cloudflare Workers, alongside Cloudflare's
  Dynamic Workers `worker_loaders` isolation). The second implementation is therefore a routing,
  policy and data-plane job, not a runtime job.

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
| Typed values: a property holds any JSON value | Do it, before the WIT freeze and before publish | Phase 1: restactd#807, restact#37 |
| Sub-path writes: write or CAS at a JSON Pointer inside a value | Do it, additive, one token. A new method is allowed after the freeze, and the core profile does not include object data access, so it can follow publish | Phase 5: `object-patch-at`, restactd#812 |
| Nested ACLs: an access rule on a path inside a value | Reject. The property stays the authorization unit; an application that needs a finer boundary uses more objects, as stackumi does with one object per row. Record the rule in the core. | Phase 4: core text, restact#45 |

Typed values fix the wire typing, filtering and fidelity costs. Sub-path writes fix the
concurrency cost. Rejecting nested ACLs keeps the policy model and its security-sensitive
evaluation code where they are.

## What popularity needs that correctness does not

Specs do not get popular. Products do, and the spec rides along: OpenAPI on Swagger UI, GraphQL on
Relay and Apollo, MCP on Claude Desktop. So the order below puts the first-hour experience ahead
of the text, and reuses what already exists:

- One sentence people retell: "an MCP server that lets the agent write its own tools, safely."
  The audience compares against Cloudflare Workers for Platforms, Cloudflare's "Code Mode" (Dynamic
  Workers), and plain MCP servers, not gRPC: REST:ACT turns throwaway agent scripts into persistent,
  URL-addressed `:verb` endpoints governed by the object tree's policy and portable across clouds
  and LLM providers.
- The spelling is settled: REST:ACT in prose, `restact` as the machine name (visual identity,
  2026-10-15). `restact.org` and `restact.dev` are owned and `restact` is the searchable form, so
  the site, titles and package names use it. No rename.
- Two sites exist with the identity done and Cloudflare Workers deployment working:
  `../restact-site` (restact.org and .dev) and `../website` (stackumi.com). restact-site's
  `feat/site` branch is an Astro and Starlight site with a landing page, an interactive demo, an
  architecture diagram, a comparisons page and a tier-migration walkthrough; stackumi.com is one
  page. Both still carry `noindex` and a `robots.txt` disallow. What they need is finishing, not
  infrastructure.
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

Five phases, ordered for adoption: the first-hour experience ahead of the text. Phase 1 is the
pre-publish window, where anything that touches the WIT package or the repository history is
cheap; everything else follows the flip. Phase 3 starts during Phase 1 and is not a gate on it:
its first package is real content for the `@restact` npm scope on flip day if it is ready.
Phases 2 and 4 run in parallel after the flip; Phase 5 trails at stackumi's pace. Each phase is one tracker issue with sub-issues on the project board.

| Phase | Tracker | What it is |
|---|---|---|
| 1. The pre-publish window | [restactd#628](https://github.com/stackumi/restactd/issues/628) | The release checklist: licence, fresh single-commit snapshot of both repositories published at the same time, protections, the first downloadable release and the crates at launch. Added from this roadmap: typed property values (restactd#807, restact#37), `verb-schemas` (restactd#808, restact#38), and a built-in `rquickjs` opcode interrupt handler in `js-runner` (restactd#818), all before the WIT/runner freeze (restactd#798). |
| 2. The public face | [restactd#809](https://github.com/stackumi/restactd/issues/809) | restact.org, the playground and read-only admin console (restactd#490), rendered drafts, `restact mcp` in the official MCP Registry (`server.json`) with MCP Apps (`SEP-1865`) UI mapping for presentation verbs, one launch post. |
| 3. The npm package | [restact#39](https://github.com/stackumi/restact/issues/39) | The second implementation, core profile only. First the runner alone as `@restact/runner` (restact#46): the shipped JS runner hosted through jco (with the built-in QuickJS interrupt bound from restactd#818 plus a worker-thread deadline on Node, or Cloudflare Dynamic Workers on `workerd`), with optional TypeScript type-stripping (restactd#819). Then Hono and Express middleware on top of it. It is the install path, and it finds which MUSTs are restactd habits; the first found is the composition budget, which a host without wasmtime can bound by wall clock or engine steps. |
| 4. Spec split and conformance profile | [restact#40](https://github.com/stackumi/restact/issues/40) | Core plus four extension drafts (restact#41 to #44), the core trim with its spec-text decisions (restact#45), including a budget wording that admits a wall-clock bound, `restact-conformance --profile core` (restactd#811), the protocol ADRs moving here (restactd#343). The MCP facet has a draft of its own. IETF submission (restact#16) is decided after the split. |
| 5. Remaining host features | [restactd#810](https://github.com/stackumi/restactd/issues/810) | One token, one PR, one ADR each: `object-patch-at` (restactd#812), `query-method` (restactd#813) and the open post-release protocol features. |

Phase 1 is done when both repositories are public with a licence, a tagged release and a public
image exist, and the WIT package is declared frozen. Phase 3 is done when `npm install` plus ten
lines gives an existing app a working `:verb` endpoint that passes the core profile. Phase 4 is
done when every registry row names its defining document. The 13,000-word figure for the core was
a readability target and is dropped (restact#45): reaching it would move core rules into other
documents.

## Left alone on purpose

- Renaming "verb" or "REST:ACT". The spelling was settled on 2026-10-15, the domains and
  identity exist, and a rename touches thousands of occurrences and 103 verb files for a
  reviewer-confusion benefit. Mitigation: a terminology note in the core and consistent use of
  "method" for the HTTP method.
- Deleting delegation or the LLM connector. stackumi uses them. They move, they do not go.
- Access rules on a path inside a value (nested ACLs). The property stays the authorization unit;
  see "The property value model" above.
