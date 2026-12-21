# Contributing to the REST:ACT specification

A good place to start is a change you’d like to make to a site you use. Who
should be able to add it? What should happen when someone else tries it?
An example like that helps us see where the protocol needs work. The
[design principles](PRINCIPLES.md) give you questions to try against it.

- **Have a question about a draft?** [Open an issue](https://github.com/restact/restact/issues)
  with the document name, section heading and the sentence that gave you trouble.
  A sample request and the response you expected help too.
- **Found a typo or a broken example?** Send a pull request with the fix.
  [Run the documentation checks](#check-your-changes) and [sign off your commits](#license-and-sign-off).
- **Proposing a change to the protocol?** Start with an issue. See
  [the three kinds of change](#three-kinds-of-change) and
  [what to do when implementations disagree](#when-implementations-disagree).
- **Found a bug in a server?** File it in
  [restactd](https://github.com/restact/restactd/issues) or
  [restact-js](https://github.com/restact/restact-js/issues). Include the version
  and a small example with credentials and private data removed.

Report vulnerabilities privately through [GitHub Security](https://github.com/restact/restact/security/advisories/new)
or email <security@restact.org>. Keep the details out of public issues.

## What is where

| Material | Location |
|---|---|
| Core protocol and optional extensions | [Specification index](README.md#specification-documents) |
| Registries, including the feature tokens | [`registries/`](registries/README.md) in this repository |
| Conformance checks | [`conformance/`](https://github.com/restact/restactd/tree/main/conformance) in `restact/restactd` |
| Decision records (ADRs) | [`spec/decisions/`](https://github.com/restact/restactd/tree/main/spec/decisions) in `restact/restactd` |
| The WIT package `rest-act:plugin` | [`wit/`](https://github.com/restact/restactd/tree/main/wit) in `restact/restactd` |

The conformance suite reads a server’s discovery document and runs the core checks
plus checks for the features the server advertises. To find the draft section
behind a check such as `OPT/HTTPV-COMMIT`, look up its ID in `CHECK_DOCS` in
[`conformance/src/checkdocs.rs`](https://github.com/restact/restactd/blob/main/conformance/src/checkdocs.rs).
You can also search that table by section heading to find the checks for a draft
requirement. The [conformance README](https://github.com/restact/restactd/blob/main/conformance/README.md)
explains how to run the suite against another server.

## Who decides

Changes to the protocol requirements or a registry need approval from one
maintainer. Reviewers and implementers advise on the decision. The maintainer
records the ruling on the issue or pull request so others can cite it.

## Three kinds of change

### A clarification

The text is unclear, or two readers take different meanings from it, and the intended behavior is
not changing.

1. Open an issue in this repository. Label it `question`. Quote the sentence, say what each reading
   would make a host do, and say how you read it. If you have run into the question while
   implementing, say what your host does today.
2. A maintainer rules on the reading, or on the choice among the options in the issue.
3. A pull request here changes the text and closes the issue. Its description should say what the
   text now guarantees and what it does not. The rationale is the issue and the pull request; no
   ADR is needed unless the answer involved a design decision about the reference host.
4. Existing checks usually stay the same. Note on the issue whether a new test could
   distinguish the two readings over HTTP. Add any such test in `restact/restactd`.

### A wire change

A wire change affects something an HTTP client or verb can observe, such as a
header, status code, discovery field, verb property or WIT interface method.

1. Open an issue in this repository first, with the problem, the proposed change and the hosts and
   clients it affects. Do not start with a pull request.
2. Wire behavior changes only additively, behind a feature token the server advertises in discovery.
   A client or verb written for the existing behavior keeps working against a server that advertises
   the token, and a server that does not advertise it stays conformant. A change to existing
   behavior with no token is accepted only if a maintainer rules that nothing deployed depends on
   the old behavior. [How compatibility is assessed](#how-compatibility-is-assessed) says how.
3. A maintainer approves the direction on the issue. The pull request here carries the draft text,
   the registry rows and the feature token, and closes the issue.
4. The rationale for the design lives in an ADR in `restact/restactd`, written when the change is
   made in the reference host. The pull request here links it when it exists.
5. Include at least one conformance check that depends on the token in
   `restact/restactd`. A change is not complete until a second implementation could be tested
   against it.

### A new optional feature

An optional feature adds something a server can choose to offer, such as a new
extension or capability interface.

1. Open an issue in this repository describing the use case, what a server that offers it must do,
   what a client or verb sees when it does not, and the token name you propose.
2. A maintainer decides whether the feature belongs in the core, in an extension draft, or in
   neither. The default is an extension draft or an addition to one, never the mandatory core.
3. The pull request adds the draft text, a row in
   [`registries/feature-tokens.md`](registries/feature-tokens.md) (and in the other registries the
   feature touches), and states what discovery advertises.
4. An ADR in `restact/restactd` records the design decision. The registry row's [Reference
   cell](registries/README.md#the-reference-cell) cites the defining draft section, then the ADR.
5. Add conformance checks in `restact/restactd`. The suite skips them on servers
   that don’t advertise the token.

## How maintainers gather input

Anyone implementing REST:ACT can comment on a proposal. For wire changes,
new features and clarifications that affect behavior, maintainers may also
invite the authors of affected servers to weigh in on the issue.

Before approving a change, maintainers check the reference server’s tests and
examples and look for clients and applications that depend on the current
behavior. That includes applications the maintainers run. They summarize
what they checked and what they found on the public issue.

## How compatibility is assessed

**Deployed clients and verbs.** An addition behind a feature token should leave
existing clients and verbs working unchanged. For any other change, maintainers
check for existing uses as described above and record the results on the issue.

**Compiled verbs.** Changes under `wit/` need a maintainer’s approval.
The `rest-act:plugin@0.1.0` interfaces freeze at the first public release
that isn’t a release candidate, or earlier if a maintainer declares them
frozen. Release candidate notes explain that the interfaces may still change.

Before the freeze, an edit to an existing declaration must land together with
the matching updates to the server, SDK, runners, examples, conformance suite,
documentation, drafts and registries. Coordinate the pull requests so that
`main` stays usable throughout. After the freeze, additions get their own
feature tokens. A breaking change requires both a new package version and a
new feature token.

## When implementations disagree

Two servers can interpret the same sentence differently and both pass the
conformance suite. Here’s how to resolve that.

1. Open an issue labeled `question`. Quote the passage, describe each server’s
   behavior and list the checks that pass on each.
2. Describe the options and what each would require of the servers and the
   test suite. A maintainer chooses one and posts a dated ruling on the issue.
3. Update the draft in a pull request that closes the issue. A server that
   falls outside the clarified requirements needs to change to conform.
4. Note on the issue whether a new HTTP test could verify the ruling. Add
   any such check in `restact/restactd`. If both behaviors are allowed, the
   test must allow both.

The issue, dated ruling and pull request form the record. Add an architecture
decision record (ADR) when the decision also affects the reference server’s design.

## A worked example

An HTTP verb tries to update two objects. It returns a success status, but
when the server goes to save the changes, the second write fails. **Can the
caller assume the first write failed too?**

In November 2026 two servers handled this differently. The reference server
saved both writes together or discarded both. A JavaScript server saved each
object separately. If the second write failed, it returned the error and
kept the first write.

The [HTTP Verbs draft](draft-byrd-restact-http-verbs-00.md) said a verb
couldn’t report failure and still save changes. It was unclear whether
that guarantee covered a later failure on the server. The issue described
both implementations and asked whether to require all-or-nothing writes
at every [consistency level](concepts.md#what-if-two-volunteers-count-at-once).

On November 24 a maintainer ruled that the advertised level decides.
A pull request clarified “The commit predicate” and “Security Considerations”.

- A server error while saving replaces the verb’s response. At `eventual`
  or `conditional`, some changes may already have been saved.
- At `atomic-invocation` or above, a refused commit saves nothing. A `503` or
  `504` alone can also mean the commit succeeded or its outcome is unknown.

Both implementations could keep their behavior. The JavaScript server’s
documentation now explains what happens if a later write fails. The existing
`OPT/HTTPV-COMMIT` check covers the status chosen by the verb. A new test
for a failure while saving could require rollback only at `atomic-invocation`
or above. The ruling left the suite unchanged.

## Check your changes

Run both checks from the repository root. The second needs PyYAML
(`pip install pyyaml` in a Python virtual environment).

```sh
python3 .github/scripts/check-links.py
python3 .github/scripts/check-xrefs.py
```

The first checks relative file paths. Check links to headings and other
repositories yourself. The second checks draft references, section citations
and the [Reference cells](registries/README.md#the-reference-cell) in registries.

### Cross-references

Within a draft, cite the explicit anchor, such as `{{discovery}}`. Across drafts,
cite a heading by name, as in `the "Discovery" section of {{RESTACT}}`. A heading
survives renumbering. Declare the reference in the citing draft’s front matter.

Use `RESTACT` for the core draft and `RESTACT-OBJECTS`, `RESTACT-EVENTS`,
`RESTACT-DELEGATION`, `RESTACT-CONNECTORS`, `RESTACT-PRESENTATION`,
`RESTACT-MCP` or `RESTACT-HTTP-VERBS` for an extension. Extensions cite the
core normatively. The core cites extensions informatively.

Keep explicit anchors unique across the core and the extensions split from it
so sections can move without changing anchors. Standard sections such as the
introduction, terminology, security and IANA considerations can repeat.
The checker treats the presentation draft independently.

### Rendering the drafts

For draft edits, install the `kramdown-rfc` Ruby gem and `xml2rfc` for Python.
Put both on `PATH`, or set `RESTACT_RFC_VENV` to the virtual environment
containing `xml2rfc`. See [the render workflow](.github/workflows/render.yml)
for the versions CI uses.

```sh
./render-draft.sh draft-byrd-restact-presentation-00.md
```

To render every draft and stop on the first error, run this loop.

```sh
(
  set -e
  for draft in draft-*.md
  do
    ./render-draft.sh "$draft"
  done
)
```

The first render needs network access to fetch references from bib.ietf.org.
The script writes XML, text and HTML beside each draft. Git ignores these
files and the `.refcache/` directory. Check the output for `BROKEN REFERENCE`,
which CI treats as an error even if the render succeeded. Long lines, artwork
or tables can produce formatting warnings.

## License and sign-off

Contributions use the repository’s [CC BY 4.0 license](LICENSE).
Every commit needs a `Signed-off-by:` line certifying the
[Developer Certificate of Origin 1.1](https://developercertificate.org/).
Use `git commit -s` to add it.

By contributing a change to an Internet-Draft you also agree that it may be
submitted to the IETF as part of that draft under
[BCP 78](https://www.rfc-editor.org/info/bcp78),
[BCP 79](https://www.rfc-editor.org/info/bcp79) and the IETF Trust’s Legal
Provisions Relating to IETF Documents. The rendered drafts carry the
corresponding notices (`ipr: trust200902`).
