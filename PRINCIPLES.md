# Design principles for a mutable web

**Editing what a website does should feel as natural as editing what it says.**

In a spreadsheet, you can fix a number, change the formula that uses it,
or add a formula of your own. We want people to have those same choices
on the sites they use, with the site’s permission.

These principles guide design and review. The [specification and registries](README.md#specification-documents)
define what servers and clients can rely on today.

## Start with the feature people use

Start at the link or button someone already uses. If they have
permission, let them find the program behind it, edit it or
[upload a new one](README.md#give-the-list-a-url) alongside it.

*Can someone add a feature without taking an existing one away?*

## Make the result predictable before saving

Show what changes and who will see it. For example, an editor could
warn someone updating a shared holiday calendar.

> This changes how both offices display dates. Each office keeps its
> own holidays and the same link.

If the site can’t tell [who shares the rule](concepts.md#which-branches-will-see-my-edit),
say what’s known and what still needs checking.

*Could I explain the result to someone else before I save?*

## Editing behavior should preserve how people use it

A source edit should preserve the link, how the program runs, its
audience and its permissions. Make those choices explicit for a first
upload or a new local definition.

*If I save the code unchanged, can the same people still use it in the same way?*

## Make sharing a separate choice

Let people share a feature while keeping its code private. By default,
a shared program uses each caller’s access. Even with unchanged
permissions, new code can reveal or change different things.

*[Who can run it, who can edit it and whose access does it use?](concepts.md#whose-permissions-count)*

## Make customization easy to reverse

An office that customized its calendar might want the latest shared
version, including improvements made since it branched off.

*Can I tell the difference between rejoining the shared version and
[restoring an earlier version](concepts.md#can-i-put-the-old-rule-back)
of my own?*

## How we judge a simplification

Read each change from the perspective of someone who’s never heard of
REST:ACT. How soon can they picture something they’d like to change on
a site they use? What makes them curious enough to keep reading?

Aim for **faster navigation along with improved comprehension**. Let the
reader’s next question guide the order. Reuse an example while it
saves the reader work. Can they recognize the same opportunity on
a site they already use?
