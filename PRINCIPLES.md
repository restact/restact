# Design principles for a mutable web

**Editing what a website does should feel as natural as editing what it says.**

In a spreadsheet, you can fix a number, change the formula that uses it,
or add a formula of your own. We want people to have those same choices
on the sites they use, with the site’s permission.

These principles guide design and review. The [specification and registries](README.md#specification-documents)
define what servers and clients can rely on today.

## Start with the feature people use

A volunteer who opens the [pantry’s donation list](README.md#try-it)
should be able to start at that link and find the rule behind it, if the
site lets them read it. If the list doesn’t exist yet, a volunteer with
permission can upload the first version. The next volunteer can adapt
the same rule to show [what the pantry can spare](concepts.md#what-can-we-spare)
and give it a link of its own.

*Can someone who uses this site find, change or add the behavior they need?*

## Make the result predictable before saving

Before pressing **Save**, people should be able to predict what will
change, who will see it and what will stay the same.

A volunteer who meant to change only one branch could catch the mistake
if the editor showed this before saving.

> Both branches will show quantities. Everyone who can open the list
> today keeps the same link. Stock counts stay the same.

If the site can’t tell which branches share a rule, say what’s known and
what still needs checking.

*Could I explain the result to another volunteer before I save?*

## Editing behavior should preserve how people use it

When a volunteer adds quantities to the list, donors should still be able
to open the same link. A source edit should preserve the way the program
runs, its audience and its permissions. A first upload or a new local
definition needs those choices made explicit.

*If I save the code unchanged, can the same people still use it in the same way?*

## Make sharing a separate choice

Luis can let Bob see what the pantry can spare while keeping the code
private. By default the list reads stock with Bob’s permissions. Giving
Bob the link shouldn’t lend him Luis’s access. Even with unchanged
permissions, new code can use them differently.

*[Who can run it, who can edit it and whose access does it use?](concepts.md#whose-permissions-count)
What could the new code reveal or change?*

## Make customization easy to reverse

Suppose two pantry branches share one rule. Before saving, a volunteer
should be able to tell [which branches will see the change](concepts.md#which-branches-will-see-my-edit).
Giving the north branch its own rule should be easy. Returning to the
shared rule should be just as clear. Other volunteers may have improved
the shared rule in the meantime.

*Can I tell the difference between using today’s shared rule and
[restoring an earlier version](concepts.md#can-i-put-the-old-rule-back)
of my own?*

## How we judge a simplification

Read each change from the perspective of someone who’s never heard of
REST:ACT. How soon can they picture something they’d like to change on
a site they use? What makes them curious enough to keep reading?

Aim for **faster navigation along with improved comprehension**. Let the
reader’s next question guide the order. Once they’ve seen the shopping
list, “How do I change it?” gives them a reason to learn about `/code`.
“Could I add a list of my own?” gives them a reason to learn about uploads.
