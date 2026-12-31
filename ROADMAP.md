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
versions of the same JavaScript runner. The run covered specific HTTP requests
and access checks. We still need results from other implementations,
languages and deployment environments.

A repeat of that run is planned for the release candidate. If you’re building
another implementation, try the [HTTP workflow](interop/README.md#the-workflow-as-http)
and the [conformance suite](https://github.com/restact/restactd/blob/main/conformance/README.md).
[Report a disagreement](CONTRIBUTING.md#when-implementations-disagree) even if
both servers pass the tests. That’s often where the drafts need clearer wording.

## Proposed release order for 0.1.0

The two implementations can prepare in parallel. The first npm packages
need the runners from the final restactd release, so we release restactd
first. Both implementations target 0.1.0. The [protocol documents](README.md#specification-documents)
remain drafts.

1. **Before either tag**, review the [restactd release checklist](https://github.com/restact/restactd/issues/628)
   and the [JavaScript release work](https://github.com/restact/restact-js/issues?q=is%3Aissue+is%3Aopen+label%3Aoss%3Apre-release).
   Confirm which host configurations the tests cover and prepare
   [npm publishing](https://github.com/restact/restact-js/issues/3).
2. **Release restactd and the Rust SDK.** Check the host against the
   specification revision named in the release notes. Prepare the
   [WIT freeze](https://github.com/restact/restactd/issues/798) and follow
   the [release runbook](https://github.com/restact/restactd/blob/main/docs/project/releasing.md)
   to rehearse and tag the same commit. The final tag freezes the WIT
   package. Once the release is available,
   publish the crates and record the tag and each WIT file’s digest in the
   [capability interfaces registry](registries/capability-interfaces.md#the-text-of-the-package).
3. **Release restact-js.** [Update the runners and conformance suite](https://github.com/restact/restact-js/issues/1121)
   from the published restactd archives. Repeat the conformance and
   isolation checks, record the revisions and limits of those tests,
   and [test the packed JavaScript packages](https://github.com/restact/restact-js/blob/main/CONTRIBUTING.md#releasing)
   before publishing all five packages together.
4. **Verify what people can install.** Start from clean installs, run the
   [same HTTP workflow](interop/README.md#the-workflow-as-http) and core
   conformance checks on both servers, and publish the versions, results
   and skips alongside the [earlier run](interop/results.md). Check the
   published guides and the [live example](https://restact.org/) before
   announcing both implementations together.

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

The original plan grouped work into five areas. The table also covers the
later work on editable functions. Each row links to decisions or open work.

| Area | Where to follow it |
|---|---|
| Release preparation | [Release checklist](https://github.com/restact/restactd/issues/628) for licensing, downloads, container images and the first release. |
| Website and tools | [Public documentation, playground and agent tools](https://github.com/restact/restactd/issues/809). |
| JavaScript implementation | [Package tracker](https://github.com/restact/restact-js/issues/1) and [restact-js issues](https://github.com/restact/restact-js/issues) for the runner and framework adapters. |
| Protocol and conformance | [Splitting the drafts](https://github.com/restact/restact/issues/40), [core decisions](https://github.com/restact/restact/issues/45) and [the question of IETF submission](https://github.com/restact/restact/issues/16). |
| Optional server features | [Reference server extensions](https://github.com/restact/restactd/issues/810) and [current restactd work](https://github.com/restact/restactd/issues). |
| Editable functions | [Usage constraints](USAGE-CONSTRAINTS.md) and the [pre-release comparison](https://github.com/restact/restact/issues/362) explore how a site can check the answers an editable function returns. |

For new ideas, [start with the use case](CONTRIBUTING.md#three-kinds-of-change).
Include a request you’d like to make and what a site without the feature
should do when it receives that request.
