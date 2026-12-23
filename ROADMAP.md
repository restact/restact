# REST:ACT roadmap

Can a volunteer add a feature to a site, share it with someone else and keep
using it if the site changes servers? The [pantry example](README.md#try-it)
shows the first two steps. For the third, clients and servers need to agree on
how to publish code, what a call can do and whose permissions count.

This page explains the choices behind the release plan that began in October
2026. The [project trackers](#project-trackers) record the work and its current
status. The [drafts](README.md#specification-documents) define the protocol.

## What works across servers

[restactd](https://github.com/restact/restactd) runs as a standalone Rust server.
[restact-js](https://github.com/restact/restact-js) brings the same protocol to
JavaScript and TypeScript applications. You can [try the pantry on both](interop/README.md#try-the-pantry-on-both-servers).

In the [December 2026 interoperability run](interop/results.md), one client
published and called the same JavaScript function on both servers. Both also
passed the core checks in the configurations tested. They used different
versions of the same JavaScript runner. The results cover the HTTP requests
and access checks in that test. They leave room for other implementations,
languages and deployment environments to uncover different problems.

A repeat of that run is planned for the release candidate. If you’re building
another implementation, try the [HTTP workflow](interop/README.md#the-workflow-as-http)
and the [conformance suite](https://github.com/restact/restactd/blob/main/conformance/README.md).
[Report a disagreement](CONTRIBUTING.md#when-implementations-disagree) even if
both servers pass the tests. That’s often where the drafts need clearer wording.

## Decisions behind the release

### Keep the core small

Every server accepts function input in the URL. That’s what makes a link like
`/act/shelf:fits?input=5` work in a browser. Clients can also rely on discovery,
permission checks, execution limits and a common error format.

A site may want to offer people a way to call verbs while keeping code review
and deployment in its existing build process. That’s why HTTP upload stays
optional. A server offering `POST /act/modules` advertises `code-management`
and `verb-reference-deployment`. Other features, including events, delegation,
connectors and views, have [separate drafts](README.md#specification-documents).

### Let people use the data they already have

Early versions required strings for every property. A volunteer who wanted to
store a list first had to turn it into text. Client code, verbs and agents then
had to agree on how to turn that text back into a list.

With `typed-values`, a property can hold JSON values such as the pantry’s array
of items. Existing strings stay strings. A top-level `null` removes a property.
With `verb-schemas`, authors can also describe a verb’s inputs and outputs so
clients can tell what to send and what to expect.

Two decisions matter for shared data.

- **Access rules apply to a whole property.** Give information with a different
  audience its own property or object. A private note inside a public list is
  still public.
- **Editing part of a value is separate work.** If two volunteers count different
  items, writing the whole array can lose one of their edits. The
  [proposal for writes within a value](https://github.com/restact/restactd/issues/812)
  explores updating a single part of it. See the [current consistency guarantees](concepts.md#what-if-two-volunteers-count-at-once).

### Keep existing verbs working

The [compatibility rules](CONTRIBUTING.md#how-compatibility-is-assessed) explain
how maintainers check changes against existing clients and verbs. New optional
behavior gets a [feature token](registries/feature-tokens.md) so clients can
check for support before using it.

Compiled verbs depend on the [WIT package](https://github.com/restact/restactd/tree/main/wit).
A release candidate leaves room to revise the interfaces. The freeze comes at
the first public release that isn’t a release candidate, or earlier if a
maintainer declares it. After that, a breaking change needs a new package
version and feature token.

## Project trackers

The original plan grouped work into five areas. They overlap, and the links
include the reasoning behind completed decisions as well as open work.

| Area | Where to follow it |
|---|---|
| Release preparation | [Release checklist](https://github.com/restact/restactd/issues/628) for licensing, downloads, container images and the first release. |
| Website and tools | [Public documentation, playground and agent tools](https://github.com/restact/restactd/issues/809). |
| JavaScript implementation | [Original package proposal](https://github.com/restact/restact/issues/39) and [restact-js issues](https://github.com/restact/restact-js/issues) for the runner and framework adapters. |
| Protocol and conformance | [Splitting the drafts](https://github.com/restact/restact/issues/40), [core decisions](https://github.com/restact/restact/issues/45) and [the question of IETF submission](https://github.com/restact/restact/issues/16). |
| Optional server features | [Reference server extensions](https://github.com/restact/restactd/issues/810) and [current restactd work](https://github.com/restact/restactd/issues). |
| Editable functions | [Usage constraints](USAGE-CONSTRAINTS.md) and the [pre-release comparison](https://github.com/restact/restact/issues/362) explore how a site can check the answers an editable function returns. |

For new ideas, [start with the use case](CONTRIBUTING.md#three-kinds-of-change).
Include a request you’d like to make and what a site without the feature
should do when it receives that request.
