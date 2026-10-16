# REST:ACT specification

The specification of REST:ACT, a protocol that extends REST so clients invoke sandboxed
WebAssembly verbs over HTTP.

| Path | What it is |
|---|---|
| `draft-byrd-restact-protocol-00.md` | The Internet-Draft (`kramdown-rfc` Markdown source): the normative protocol. |
| `concepts.md` | The conceptual model and rationale in prose. Start here for the "why". |
| `presentation-verbs.md` | The `application/vnd.restact.ui+json` media type and the presentation-verb contract. |
| [`registries/`](registries/) | IANA-style registries: verb property names, capability interfaces, source languages, UI catalog node types, feature tokens, LLM providers. [`registries/README.md`](registries/README.md) has the registration policy. |

The draft and `presentation-verbs.md` are normative; the registries hold their initial entries; `concepts.md` and the ADRs (in `stackumi/restactd`) are explanatory.

## Related repositories

[`stackumi/restactd`](https://github.com/stackumi/restactd) holds everything else:

- the machine-readable contract: the WIT package [`rest-act:plugin@0.1.0`](https://github.com/stackumi/restactd/tree/main/wit)
  and the [`x-restact` OpenAPI extension schema](https://github.com/stackumi/restactd/tree/main/openapi);
- the [architecture decision records](https://github.com/stackumi/restactd/tree/main/spec/decisions);
- `restactd`, the reference server, and the conformance suite.

## Rendering

```sh
./render-draft.sh
```

This needs `kramdown-rfc` (Ruby gem) on `PATH` and `xml2rfc` on `PATH` or in the venv named by
`RESTACT_RFC_VENV`. It writes `draft-byrd-restact-protocol-00.{xml,txt,html}`, which are
gitignored. kramdown-rfc fetches cited references from bib.ietf.org into a gitignored `.refcache/`,
so the first render needs network access.

## Changing the specification

Open a pull request here. Every change to normative text or to a registry needs the maintainer's
approval. A new capability should be optional and advertised through a feature token rather than
added to the mandatory core, with an ADR in `stackumi/restactd` and a registry entry where it applies.
