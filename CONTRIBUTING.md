# Contributing to the REST:ACT specification

This file says how a change to the specification is proposed, decided and recorded. It is written
for someone who implements a REST:ACT host or client and has only public material: this repository,
[`stackumi/restactd`](https://github.com/stackumi/restactd) (the reference host, its conformance
suite and its decision records), and each project's issues and pull requests.

Licence terms, the sign-off requirement, and how to report a vulnerability are in the
[README](README.md#contributing). Report a vulnerability privately, never in an issue.

## What is where

| Material | Location |
|---|---|
| Normative text: the core draft and the extension drafts | `draft-*.md` in this repository |
| Registries, including the feature tokens | [`registries/`](registries/README.md) in this repository |
| Conformance checks | [`conformance/`](https://github.com/stackumi/restactd/tree/main/conformance) in `stackumi/restactd` |
| Decision records (ADRs) | [`spec/decisions/`](https://github.com/stackumi/restactd/tree/main/spec/decisions) in `stackumi/restactd` |
| The WIT package `rest-act:plugin` | [`wit/`](https://github.com/stackumi/restactd/tree/main/wit) in `stackumi/restactd` |

The drafts say what a server must do. The conformance suite is the executable form of that text:
it reads a server's discovery document, runs the core checks and the checks for the features the
server advertises, and skips the rest. A check has an id such as `OPT/HTTPV-COMMIT`. The table that gives every id its
draft and section is `CHECK_DOCS` in
[`conformance/src/checkdocs.rs`](https://github.com/stackumi/restactd/blob/main/conformance/src/checkdocs.rs),
and the [conformance README](https://github.com/stackumi/restactd/blob/main/conformance/README.md)
explains how to point the suite at another server. To find the expectation behind a sentence of a
draft, search that table for the section's heading.

## Who decides

A maintainer decides. Every change to normative text or to a registry needs a maintainer's
approval, and one maintainer's approval is enough. Reviewers and other implementers advise; they do
not decide. A maintainer's ruling is recorded in writing on the issue or pull request it settles,
so that anyone can cite it.

## Three kinds of change

### A clarification

The text is unclear, or two readers take different meanings from it, and the intended behavior is
not changing.

1. Open an issue in this repository. Label it `question`. Quote the sentence, say what each reading
   would make a host do, and say how you read it. If you have run into the question while
   implementing, say what your host does today.
2. A maintainer rules on the reading, or on the choice among the options in the issue.
3. A pull request here changes the text and closes the issue. Its description should say what the
   text now guarantees and what it does not. The rationale is the issue and the pull request; no ADR is
   needed unless the answer involved a design decision about the reference host.
4. Conformance: usually no check changes, because the behavior the checks pin has not changed. The
   issue says whether a black-box check could pin the answer. A check, if one is wanted, lands in
   `stackumi/restactd`.

### A wire change

Something an HTTP client or a verb can observe changes: a header, a status or error code, a
discovery member, a verb property, a new method on a WIT interface.

1. Open an issue in this repository first, with the problem, the proposed change and the hosts and
   clients it affects. Do not start with a pull request.
2. Wire behavior changes only additively, behind a feature token the server advertises in discovery.
   A client or verb written for the existing behavior keeps working against a server that advertises
   the token, and a server that does not advertise it stays conformant. A change to existing
   behavior with no token is accepted only if a maintainer rules that nothing deployed depends on
   the old behavior. [How compatibility is assessed](#how-compatibility-is-assessed) says how.
3. A maintainer approves the direction on the issue. The pull request here carries the draft text,
   the registry rows and the feature token, and closes the issue.
4. The rationale for the design lives in an ADR in `stackumi/restactd`, written when the change is
   made in the reference host. The pull request here links it when it exists.
5. Conformance: the change comes with at least one check, gated on the token, in
   `stackumi/restactd`. A change is not complete until a second implementation could be tested
   against it.

### A new optional feature

A capability that a server may offer and a client may use, such as a new extension or a new
capability interface.

1. Open an issue in this repository describing the use case, what a server that offers it must do,
   what a client or verb sees when it does not, and the token name you propose.
2. A maintainer decides whether the feature belongs in the core, in an extension draft, or in
   neither. The default is an extension draft or an addition to one, never the mandatory core.
3. The pull request adds the draft text, a row in
   [`registries/feature-tokens.md`](registries/feature-tokens.md) (and in the other registries the
   feature touches), and states what discovery advertises.
4. An ADR in `stackumi/restactd` records the design decision. The registry row's [Reference
   cell](registries/README.md#the-reference-cell) cites the defining draft section, then the ADR.
5. Conformance: checks gated on the token, in `stackumi/restactd`. The suite skips them on a server
   that does not advertise the token.

## How maintainers gather input

For every wire change and every new feature, and for a clarification when the readings differ in
behavior, the issue stays open for comment before the ruling. A maintainer asks the authors of the
hosts and clients that could be affected, in the issue, and waits for their answers. Anyone who
implements the protocol can comment on the issue, and a maintainer may ask the authors of affected
hosts there.

Before approving, the maintainers also check the clients and applications already deployed against
the reference host, including the maintainers' own downstream applications, and look in the
reference host's tests and examples, for any use of the behavior that would change. The result is written on the issue in a sentence or two: what was
checked and what was found. A downstream application's own approval process does not change what a
public issue records; the issue states the facts that bear on the decision.

## How compatibility is assessed

- **Deployed clients and verbs.** A change that is additive and behind a token is designed so that
  no deployed client or verb has to change. For anything else the maintainers look for use of the
  behavior as described above, and the issue says what they found.
- **The WIT package.** `rest-act:plugin@0.1.0` can still change until its first public release
  that is not a release candidate, or earlier if a maintainer declares it frozen. A release
  candidate does not freeze it, and its release notes say that it may still change. Any change
  under `wit/` needs a maintainer's approval. A breaking change, meaning an edit to an existing
  declaration, lands as one coordinated change set: the reference host, the SDK, the runners, the
  examples, the conformance suite, the docs, and a pull request here for the draft and registries,
  merged in step, so that the main branch never holds a half-migrated state. After the freeze,
  additions stay additive, behind their own feature token, and a breaking change needs a new
  package version and a new feature token.

## When implementations disagree

Two hosts can read the same text differently and both pass conformance. This is the process for
that case.

1. Any implementer opens an issue here, labeled `question`, that quotes the text, states each
   host's behavior, and says which checks pass on each.
2. The options go in the issue, each with what it would require of each host and of the
   conformance suite. A maintainer rules on one and records the ruling as a comment with its date.
3. A pull request here changes the draft to match the ruling and closes the issue. A host whose
   behavior differs from what the text now permits is non-conformant on that point until it changes.
4. The issue says whether a black-box check could pin the ruling. A check, if one is wanted, lands
   in `stackumi/restactd`. If the ruling permits both behaviors, the check does not pin either.

The record is the issue, the dated ruling in it, and the pull request. An ADR is written when the
ruling is also a design decision of the reference host.

## A worked example

The question: what may a caller conclude when an HTTP verb answers below `400` and the server then
fails part of the commit of the verb's writes? "The commit predicate" in the HTTP Verbs draft
([`draft-byrd-restact-http-verbs-00.md`](draft-byrd-restact-http-verbs-00.md)) said that a verb can
never tell its caller that a request failed while the request's writes persist. It did not say
whether that was a rule about the verb or a guarantee to the caller. The question was raised in an
issue here, labeled `question`, and settled on 2026-11-24.

- **The hosts.** The reference host commits an HTTP verb's frame as one unit, so a refused commit
  leaves nothing written. A second host, written in JavaScript, advertises the `conditional`
  consistency level and commits each object with its own conditional write. It stops at the first
  refusal, answers with that refusal and keeps the writes that already landed. The core draft asks
  for all-or-nothing only at `atomic-invocation` and above, so the second host's behavior fit the
  text, but the section's closing sentence read as if it did not.
- **The issue.** It quoted the sentence, set out the case, described both hosts, and listed two
  options: keep the consistency levels and say so, or require all-or-nothing for an HTTP verb's
  frame at every level.
- **The ruling.** On 2026-11-24 a maintainer chose the first option and recorded it on the issue.
- **The text.** A pull request changed "The commit predicate" and one bullet of the Security
  Considerations. The commit of an HTTP verb's frame is as atomic as the advertised consistency
  level makes it. A refusal the server raises while committing, such as `409`, `503` or `504`,
  replaces the verb's response and belongs to the server. At `atomic-invocation` and above a refused
  commit leaves none of the frame's writes, though a `503` or `504` can also come after the commit
  completed, so neither tells the caller which. At `eventual` and `conditional` some can persist, so
  a caller cannot conclude from a server refusal that nothing was written. It closed the issue.
- **The implementations.** The reference host needed no change. The second host kept its behavior,
  and its documentation now says what it does when a later path is refused.
- **Conformance.** No check changed. `OPT/HTTPV-COMMIT` checks only that a verb's status of `400` or
  more discards the frame's writes and that a status below `400` commits them, so it passes on both
  hosts. The issue noted that a check for the partial-commit case would pin the answer. Under the
  option chosen, such a check could only assert the guarantee at `atomic-invocation` and above, and
  would have to leave `eventual` and `conditional` unpinned. No such check has been written.
