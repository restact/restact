# REST:ACT experience plan

**Editing what a website does should feel as natural as editing what it says.**

A contributor opens Acorn issue #122, **Give older issues a chance**.
The dark theme leads with 84 votes after six days. A broken export has waited
90 days and has 42 votes. Could each day count as a vote? The contributor
can implement the request in the very tracker where it was filed.

The moment to remember is a second client asking the same server the same
question and getting a different answer. Then give visitors room to ask
**“What could I add to a site I use?”**

## What visitors can try · December 29, 2026 UTC

| Where to start | What the visitor can verify |
|---|---|
| [Guided sample app](https://restact.org/issues/?implement=122&guided=1) | Choose **Apply in this tab**. The preset moves #123 above #124. The browser shows a sample result without running the displayed JavaScript. |
| [Public live demo](https://restact.org/issues/?implement=122) | Open the editor without signing in. After visitor verification, try saving JavaScript, rerunning the triage bot and checking the result in another browser. If the server is unavailable, try the guided preset. |
| [Run it locally](https://restact.org/issues/build/#run-it-locally) | Anyone can run the same rule on their own server and check the HTTP responses with curl. |

The [public website](https://github.com/restact/restact-site/tree/0d586e944d90c0c84f59d926be48ec309612ef4b)
deploys from `restact-site/main`. Its documentation covers restactd RC.3.
The [live demo](#production-walkthrough--december-29-utc) runs website
`0d586e9` with restactd RC.2 and its matching runner. Deployments to the VPS
are manual. See [Acorn setup and checks](https://github.com/restact/restact-site/blob/0d586e944d90c0c84f59d926be48ec309612ef4b/TRACKER.md).

**Next steps.** The production walkthrough confirmed that the edit
changed the ranking and a reader could open the result. Keep Turnstile
and the existing limits. See [what the demo counts](https://restact.org/privacy/).
Run the [newcomer review](#first-review-with-newcomers)
in production. Include the [outstanding browser checks](#private-tunnel-rehearsal--december-28)
in the next planned outage rehearsal.

## The first visit

Start with **Try a live sample app** on the homepage. The steps below
describe the live tracker. Choose **Use the guided example instead**
to test the prediction with a preset in the current browser tab.

| Visitor’s question | Where the site answers it |
|---|---|
| Can I build this myself? | The sample app opens #122 with the suggested edit. Compare the votes and ages of #124 and #123 before changing the rule. |
| What does this code receive? | Compare the two return statements. Open **Edit full JavaScript** to see a sample record beside the function and expand the full JSON. |
| What will change? | #123 scores 42 + 90 = 132. #124 scores 84 + 6 = 90. Predict which one will come first before saving. |
| How can I tell the server ran it? | Choose **Save change to server**. Compare the two responses from `GET /act/issues:priority`. Choose **Open raw JSON**, restore the previous rule in Acorn and refresh the JSON tab. The first ID changes from 123 back to 124. |
| Can I inspect what the page actually does? | Expand **Under the hood**. In Developer Tools → Network, filter by `/act/`. Inspect the JavaScript in the PUT and the IDs in the next GET. Add #114 and switch to `unanswered` to see the new endpoint in use. |
| Who sees it? | Expand **Share a read-only link** and open the link in a second browser profile. Save a change in the editor, then choose **Run again on the server** in the reader. Revoke the link from the editor. |
| What could another app do with my rule? | Run the triage bot beside the JSON link. Restore the rule in Acorn and run the bot again. The server changes the order and the bot picks a new headline. |
| Can I keep the original? | Choose **Save options** and **Add a view** for a second URL. The tracker discovers the new function. Switch between views or try #119 for new contributors and #114 for unanswered issues. |
| Do I have to use a preset? | On the live server, expand the JavaScript, change the function or create your own. A failed save keeps the draft. Restore the previous source after a bad result. |
| What else could I build? | After a save, **What’s next?** offers another feature request, the build guide and a related example. The homepage and main menu also lead to `/examples/`. |
| Where can I get help? | **About this demo** in the tracker header answers questions about the current mode, links and expiry. The [project FAQ](https://github.com/restact/restact-site/blob/0d586e944d90c0c84f59d926be48ec309612ef4b/src/pages/faq.mdx) covers the idea, practical use and the open-source project. |
| When is it worth running uploaded code? | `/compare/` walks through one support inbox request. Decide who should own the rule, who needs to reuse it and whether a setting or an ordinary endpoint would cover it. |
| Could I use it in my app? | `/issues/build/` traces the HTTP requests and shows where the site owns the data, permissions and presentation. `/club/` and `/club/build/` teach input and data changes in a smaller example. |

The public site checks live availability before opening the editor.
When the live host is unavailable, visitors can still use presets in
their tab. Append `&guided=1` to an exercise URL to skip the live check.
The website owns the editor and preview links.
Browsing the issues and drafting code take no live capacity. The first run,
save or share starts a temporary session. On the shared restactd host the
first successful save gives the visitor a private copy. Even when every
editing slot is taken, another visitor can try the original and keep a draft
open while using the guided example in another tab.

Projects expire after five idle minutes or 20 minutes total. Show the
deadline and warn one minute before expiry. Typing and **Keep working**
extend idle time. Reader refreshes do not. **End project** removes the
copy and its links. Let visitors download saved views as JSON or a draft
as JavaScript. Keep unsaved code in the open tab through expiry and offer
a fresh save. Reloading discards the draft.

A reader arriving from a shared link sees the original order by votes and
the result of a real GET. Describe the observable difference, including
filtered or empty results. The reader cannot infer the author's code from
the IDs. Let them try the original exercise in a new tab. If the link has
expired, give them a way to try the tracker anyway.

**For the later recording**, expand **Under the hood** and choose
**Run original first**, then **Open JSON**.
Leave the JSON tab and a reader window open before saving. Keep the
address visible on refresh. Pause long enough for someone to predict
which issue wins. Follow with the new contributor view or show the Network
panel with #114 if the first story already feels complete. Keep reader
credentials and cookies out of the recording. Write and rehearse the
script in the recording session.

An alternative ending is to open the morning triage bot after saving #122.
Restore the old rule in the tracker and rerun the unchanged bot. Hold on
the new headline and the previous one. Pick one second client for the
short introduction so the viewer can follow the change.

## First five minutes · December 24 review

This was a walkthrough of the site and browser flows. We still need to
observe people who have never used REST:ACT.

| Visitor | What got in the way | What to check with a newcomer |
|---|---|---|
| Curious developer | The homepage left the execution location implicit. On a phone the save confirmation came after the full list. | Can they name where the code runs, spot the changed result and find the request without prompting? |
| Skeptical architect | The comparison started with a table of technologies. It took several sections to connect the choice to a real decision. | Can they explain when a saved search, an API endpoint or a plug-in makes more sense? |
| Potential adopter | **Build your own** meant rebuilding Acorn. The visitor had to invent the connection to their own application. | Can they name the data, the author, the allowed result and another client for their own example? |

### Guide the first edit

Keep the issue list on the left and the current task on the right. On a
phone, show the editor first. The visitor should see the request, one
changed line, a prediction and one primary action. The blue explanation
names both competing issues and shows how the score changes. Hide it as
soon as someone writes a different rule.

Let the request choose a sensible default. Update the priority rule for
#122. Give #119 and #114 their own names and URLs. Keep **Save options**
available for either choice and warn the editor when a reader link already
exists for the view they are changing.

Keep progress where the visitor pressed **Save change to server**. Opening a
project includes reading the original rule's result. Show the write next,
then **Saved. Running on the server…** only after the server accepts the
code. Let fast requests finish immediately. If the write fails, keep the
draft and bring the error into view. If only the result fails, offer to
repeat the GET without resending the JavaScript.

Keep the Network instructions in one place. Opening **Under the hood**
or **Share a read-only link** closes the other section. Neither is
required for a first save. On success, use the green callout to suggest
an independent check. Leave further exercises below the result. Reserve
amber for time limits and recovery. A failed request needs a way forward
beside the draft.

### First save and independent check

In fresh Chromium sessions, the save button initially fell below the
viewport on a laptop and a phone. The phone also hid the two issues on the
homepage and put the raw response below the entire list. Measurements
below give the bottom edge of the save button in CSS pixels from the top
of the initial viewport.

| Viewport | Initial layout | Compact editor | Simplified editor |
|---|---:|---:|---:|
| 1366 × 768 | 814 | 660 | 613 |
| 390 × 844 | 963 | 716 | 673 |

The homepage, editor and guide fit horizontally at ten sizes from 320 to
1366 pixels wide. Both primary actions fit in the first screen at 360 × 800.
At 320 × 740, reaching them still takes a short vertical scroll.

At 320 × 640 with the full editor open and Save at the bottom edge, a
rejected write once put the entire error below the screen. A Chromium
check with reduced motion and a simulated 429 now keeps Save, the retry
message and the guided link visible together. A simulated 503 while
opening a project also preserved the draft for a successful retry.

Keep both issues on the homepage and the main action in view. Offer the
original run and Network instructions without requiring them. A direct
save requests the original IDs, uploads the new function and requests
the IDs again. Show those two responses together for the same URL. On a
phone, put the bot, raw JSON and comparison above the list. Adding a view
gets a separate URL. Guided presets must say that no request was sent.

The [build guide](https://github.com/restact/restact-site/blob/0d586e944d90c0c84f59d926be48ec309612ef4b/src/pages/issues/build.mdx)
starts with a browser-only check. For the local exercise, the four downloads
come from the same sample records and functions as the editor. The commands
on a fresh Hono example returned `[124,123,…]`, then `[123,124,…]` and
`[116,110]` for the new contributor view.

### From an Acorn edit to another application

Start with the question in the [GitHub example](README.md#an-issue-tracker-and-a-bot).
The tracker shows every issue. A bot preparing a morning message needs
only the first ID and a title. Neither client has to know the scoring rule.

After a successful live save, **Run the triage bot** opens
the [app guide](https://github.com/restact/restact-site/blob/0d586e944d90c0c84f59d926be48ec309612ef4b/src/pages/start/app.mdx)
at the live result. Each run makes its own GET for the selected view in
the current browser project. No code, results or credentials travel in the
link. Use the reader link to share a project with another person.
Direct visits to the guide show a labeled sample.

The initial guide layout put the rerun button 1,058 pixels down a
390-pixel-wide phone screen. Linking directly to the bot brings that to
413 pixels. Keep the previous headline visible on a successful rerun.
Check that empty results, errors and ended projects clear the old message.

Keep Acorn as the live demonstration. The [examples](https://github.com/restact/restact-site/blob/0d586e944d90c0c84f59d926be48ec309612ef4b/src/pages/examples.astro)
let visitors compare two sample outcomes without starting a server. Show
the consequence first, then the request and response. Each choice includes
matching records, source and commands for a fresh local server. The tabs
make no requests. Check all ten cases on both servers with `pnpm test:examples`.

| Start with | Follow the link to | What changes |
|---|---|---|
| #122 · Votes and age | `/examples/#support` | The support lead combines urgency and waiting time for two clients. |
| #119 · Starter tasks | `/examples/#marketplace` | A buyer shares a filter. Each neighbour supplies their own door width. |
| #114 · Unanswered issues | `/examples/#community` | A coordinator shares missing volunteer counts without publishing the roster. |
| A custom rule | `/examples/#project` | A POST changes a task's stage. A later read shows the saved state. |
| An assistant writing code | `/examples/#assistant` | A maintainer can review the release note check once and run it without another model call. |

### From a saved result to a first project

In a fresh Chromium profile, start at the homepage, implement #122 and
save the suggested change. Run the bot and check that it names #123.
Follow the support inbox link, switch to the four-hour deadline and
look for a decision the visitor's own team makes twice.

The table gives the top edge of each next step in CSS pixels from the
top of the viewport, before scrolling. The first pair measures the bot
link after saving. The second pair compares the original end-of-page
guidance with the new question beside the support example.

| Viewport | Bot before | Bot now | Project guidance before | Project question now |
|---|---:|---:|---:|---:|
| 390 × 844 | 1,753 | 148 | 5,034 | 882 |
| 1366 × 768 | 897 | 556 | 4,301 | 793 |

The first edit still uses GET, PUT and GET. Opening the bot makes
an independent GET and previews a message without sending it anywhere.
Each example now offers another use for the idea and a link to the
relevant guide. On the support page, a dashboard and daily email could
use the same shipment deadline. Ask newcomers to suggest another pair
of clients and say who should be able to change the deadline. The
browser checks establish visibility and behavior. We still need people
to judge whether the examples help them find their own use case.

### Keep the rule you just wrote

After a successful edit, **What’s next? → Run this view locally** offers
the current rule and all seven records. A developer can keep a custom view
under its own name, reproduce the result locally and change one record.
Keep this optional and collapsed. The first visit needs no installation.
Guided visitors can take a preset with them. Reader links only share results.

On December 25, a Chromium check downloaded both files and copied the two
command blocks from each view. Each test used a fresh local restactd on
an available loopback port. The first block installed the view. The second
replaced only the records and called the same URL again.

| View | First result | Change to the local data | Second result |
|---|---|---|---|
| `priority` with votes and age | #123 leads | Give #124 an age of 60 days | #124 leads with 144 points |
| `firstIssues` | `[116,110]` | Label #123 a good first issue | `[123,116,110]` |
| `unanswered` | `[114,116,110]` | Give #114 a reply | `[116,110]` |
| Custom `popularIssues` with more than 40 votes | `[124,123]` | Lower #124 to 20 votes | `[123]` |

For a developer who wants to go further, ask which fields their app would
publish, who can edit the rule and how the app would check the returned IDs.
Keep the two-issue Express and Hono exercise available for the next step.

## First integration · December 24 review

Keep the browser demo first. When a developer is ready to try their own
code, let them choose a starting point at `/start/`. Use the same pair of
issues throughout the app and client guides so they can focus on what
changes in their system.

| Starting point | First useful result | What to ask a newcomer |
|---|---|---|
| Run restactd at `/start/#server` | Install a function, call it with curl and see a separate action persist two visits. | Can they tell which request installed the code and which one ran it? |
| Keep an app at `/start/app/` | Mount the TypeScript implementation in Express or Hono. Run the same bot before and after the rule changes. | Can they name what stays in the app, who owns the snapshot and what has to be deployed again? |
| Write a client at `/start/client/` | Find or install the ranking, edit the source and verify the same GET with curl after the client exits. | Can they explain why curl sees the change and what happens if someone else edits first? |

The local exercises use one writer and public sample data. The embedded
example takes a snapshot on startup. Show the path to caller-specific database
queries, persistent storage and real authentication before connecting private
records. Keep the original route working if the ranking fails.

The largest setup cost in the embedded path is packaging the unpublished
libraries. The guide pins a tested revision and the website checks the same
install commands with `pnpm test:start`. Revisit this step when packages ship.
For shared editing, check discovery for `verb-conditional-requests`. A client
that compares source before saving can still lose a concurrent update on a
server without that feature.

The local walkthrough returned `[124,123]` and then `[123,124]` on Express,
Hono and standalone restactd. On both embedded servers, the downloaded
`bot.mjs` printed the dark theme first and the export bug after the edit.
The original app route kept its order. The bot prints a preview locally
and sends nothing to a chat service. We still need to learn how quickly
a newcomer can follow it. Observe someone starting with an empty directory
and record where they first leave the guide to look for help.

## First review with newcomers

### Invitation

> Could you spare ten minutes to try an open-source project’s website?
> No preparation, account or installation needed. I’d like to watch you
> explore and hear what you expect as you go. It’s fine to get stuck or
> decide you’d normally leave. That’s useful feedback.

### Before the session

Ask the visitor to open the [public homepage](https://restact.org/)
in a fresh browser profile. Start timing when the homepage appears.
Let the visitor choose a path and record whether they reached the live
or guided exercise. Keep the rest of this guide on your side.

In a **separate** profile, try #122. Check that the bot leads with #123
after saving and #124 after restoring and rerunning. End that project.
If only the guided demo is available, record that and skip the independent
server check. A live project expires after five idle minutes or 20 minutes
total. Do the hands-on part before a long discussion.

### Ten minutes with the visitor

Ask one question at a time. Let them choose their first click in silence.
If they ask what to do, try “What would you expect to happen?” Write down
the first point where you needed to help. A visitor who finds their own
way through the documentation has succeeded without a hint.

| Time | Say aloud | Watch for privately |
|---|---|---|
| 0–2 min | “Take a look as you normally would. What do you think this is for?” | First click, first description in their words, where they would leave. |
| 2–4 min | If they need a goal, “An export bug has waited 90 days. Can you give older issues a better chance?” | Can they find the edit and predict which issue will lead? Record if you supplied the goal. |
| 4–6 min | “What changed? Who else would see it? How could you check?” | In live mode, can they get evidence outside the list and explain where the rule runs? Listen for the difference between a shared result and a fresh visitor’s project. |
| 6–8 min | “Can you give a new contributor a short list of starter tasks and keep the current ranking?” | Can they find #119, get #116 and #110, then get back to their ranking? Skip this if time is short. |
| 8–10 min | “Think of a site you use. What would you change there? Who should be allowed to change it?” | Ask for the page, the data and one other place the result would help. If they draw a blank, let them browse Examples and ask again. Record what prompted the idea. |

Ask permission before recording. Keep notes local and omit names, code,
credentials and reader links. End the test project after the session.

### Copy for each session

```text
Device and mode (live or guided)  ______________
First click and first description  _____________
First pause or reason to leave  ________________
Predicted result and actual result  ____________
What convinced them, if anything  ______________
Who they think can see the change  _____________
First hint given and what happened next  _______
Their own idea before / after Examples  ________
One thing to change and retest  _________________
```

Distinguish a missed control from a misunderstood concept. If they can
find the bot but still think the browser sorted the list, ask what the bot
received. If they expect a guided preset to affect someone else, review
where the mode is explained. Keep the first observation separate from
their answer after a hint.

## Finding the demo

The [issue tracker and bot](README.md#an-issue-tracker-and-a-bot) example
works inside GitHub. It gives readers a prediction to make before they
install anything. The pantry remains the hands-on local walkthrough.

| Entry point | First action |
|---|---|
| Homepage | **Try a live sample app** jumps to **Change a ranking rule**. The issue card opens #122. The unanswered issues link opens #114. |
| Site navigation or FAQ | **Sample app** in the menu and the FAQ’s **issue tracker** link open `/issues/?implement=122`. |
| Project README | Predict the bot’s next post, then try a live save, a guided preset or the local walkthrough. |
| Shared project | The reader can rerun the saved view or start their own edit. A revoked or expired link still offers the original exercise. |
| Search result | The canonical `/issues/` page checks whether the live server can take a new project. The homepage also offers an independent guided exercise. |

### Discovery review · December 24

Lead with **A web you can shape.** The people who use a site can help
decide how it works. With permission they can change a rule, add a
feature or share it with others. Start with the feature someone wants.
Introduce the server, the API and the permissions as we show how it works.
Ask a first-time visitor what they would change on a site they use.

For the first click, keep #122 as the short edit. The feature request and
both example rows fit above the main button at 320 × 740. The second
example gives an unanswered issue list its own URL and leaves the original
priority ranking intact. Ask readers which approach they would want on
their own project.

Give visitors two distinct ways to pass the demo on.

- **Copy exercise link** shares a starting point. It includes only the
  exercise number, even if a project already has a reader link.
- **Create read-only link** grants temporary access to the saved result.
  Treat the link as private. Never include it in a public post or preview.

The [homepage preview](https://github.com/restact/restact-site/blob/0d586e944d90c0c84f59d926be48ec309612ef4b/public/og.png)
introduces the vision. The [repository preview](https://github.com/restact/restact-site/blob/0d586e944d90c0c84f59d926be48ec309612ef4b/scripts/og/github.png)
pairs it with the change a contributor made to Acorn. The
[Acorn preview](https://github.com/restact/restact-site/blob/0d586e944d90c0c84f59d926be48ec309612ef4b/public/og-acorn.png)
on the tracker and related guides shows the two responses to the same GET.

Keep the GitHub homepage set to `https://restact.org` and
consider the following About description in place of the document list.

> A web you can shape. REST:ACT is an open, experimental HTTP protocol
> that lets people change how a site works and share new features with
> others, with the site’s permission.

The project already has API design, protocol and WebAssembly topics.
Review [GitHub’s social preview settings](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/customizing-your-repositorys-social-media-preview)
when ready to update the live repository.

### Sharing the exercise

Share [the exercise](https://restact.org/issues/?implement=122) in public.
It starts on the static site so visitors can use the preset if the VPS
is offline. The [guided link](https://restact.org/issues/?implement=122&guided=1)
skips the live check. A reader link grants access to a particular project’s
results and belongs only with its intended recipients.

We checked the public homepage, both exercise links, the build guide and
the privacy page. The exercise links both declare `/issues/` as canonical.
The sitemap lists the canonical pages and `robots.txt` allows indexing.
Both preview images and all four [build guide](https://restact.org/issues/build/)
downloads matched the published revision. Actual previews in sharing
clients and search results still need a check.

## Background

[Documentation PR #346](https://github.com/restact/restact/pull/346)
merged into `main` at `366b36c`. It set out the principles behind the prototype.

Read [PRINCIPLES.md](PRINCIPLES.md), then try the [first visit](#the-first-visit).
Acorn checks the returned issue IDs in the launcher and displays titles
from its own catalog. The [security guide](https://restact.org/security/#checking-what-an-editable-function-returns)
explains this pattern and the separate [site checks](USAGE-CONSTRAINTS.md#shared-contract-for-embedding-applications)
available to applications embedding a server.

## What to preserve

- **Start on a useful page.** Put the edit affordance beside the result.
  Let people discover the program through the feature they use. Introduce
  “verb”, HTTP and the sandbox when they help explain what just happened.
- **Keep three choices distinct.** Change the data, change the rule that
  uses it, or add a new rule alongside it. Think spreadsheet cells and
  formulas. Upload belongs in the smallest useful experience.
- **A source edit preserves how people use the feature.** Keep its URL,
  invocation method, audience, execution identity and grants. New code can
  still reveal different information. Make sharing a separate decision.
- **Make consequences visible and reversible.** Before saving, say which
  definition will change and who can use it. Admit uncertainty. Restoring
  code leaves current data and policy alone. Rejoining an inherited rule
  is a different operation.
- **Keep the idea bigger than the example.** One example saves setup.
  Stop when it has done its job. An assistant can help write the program,
  but nobody should need an agent, a chat transcript or a tutorial to use it.

## Secondary tutorial · Friday Game Club

The following original brief explains the [game shelf](https://github.com/restact/restact-site/blob/0d586e944d90c0c84f59d926be48ec309612ef4b/CLUB.md).
Acorn is the main experience.

For the first local pass, try **restact-js on Node with Hono** on loopback.
It already has a [game shelf](https://github.com/restact/restact-js#try-it),
a [club page and rule edit](https://github.com/restact/restact-js/blob/main/docs/getting-started.md)
and a [small server](https://github.com/restact/restact-js/blob/main/examples/hono-node/src/server.ts).
Reuse their data and requests. Keep the first pass in an example app.
Avoid changes to either runtime or the protocol.

1. **Use it.** Seed the three games, `lastPlayed: "Kites"` and the original
   `shelf:fits` function. Open “What can we play?” for four players.
   Show **Kites** and **Red Moon**, plus “We played Kites last week.” Give the
   result a bookmarkable page URL. Changing the player count changes
   this request only.
2. **Edit it.** Choose **Edit rule** beside the suggestions. Show the
   actual short JavaScript function. Offer “Skip the last game” as an
   optional one-line edit that adds `&& g.title !== obj.get("lastPlayed")`
   to the filter. Let the visitor type their own edit too.
3. **Save and check the shared link.** Explain that everyone using this club’s
   filter will get the revised suggestions. Save, then fetch the answer
   again. Reopen the original four-player page in a separate reader session.
   It now shows **Red Moon**. The shelf, last game and link stayed the same.
   Offer **Restore previous rule**.
4. **Add something missing.** “Could one more person join?” Start from
   the original filter and let the visitor upload a second function that
   fits both four and five players (`g.min <= n && n + 1 <= g.max`).
   With the sample data it returns **Kites**. Give it its own link on
   the page and keep the first link working. Show who will be able to
   use the new feature before uploading.

If another example makes the effect clearer with less setup, use it.
The [pantry walkthrough](README.md#try-it)
is a tested alternative on both servers.

The live page should call the saved server function on every fresh visit.
The starter returns titles. For the shared preview, give the seeded games
stable IDs, return those IDs and let the page look up the titles.
Keep the browser editor small and keyboard accessible. Preserve drafts
on errors, show recovery beside the edit and render results as text.
An optional request view can explain the HTTP after the first success.

## What sits behind the buttons

In Acorn the browser sends JavaScript to `PUT /act/issues:priority/code`
or `POST /act/modules?verb=issues:unanswered…`. The next GET to the
selected verb supplies the issue IDs. Switching views or opening a reader
link calls the verb directly through the same website. The website maps the
editor cookie or reader link to a specific object and identity, then checks
the returned IDs. REST:ACT enforces the object and verb permissions.
`/_issuetracker` handles project setup, editor metadata, sharing and teardown.
The guided alternative makes no REST:ACT calls.

The examples here use the club. The tracker uses the same operations with
`issues:priority` and `issues:firstIssues`. See the [tracker tutorial](https://github.com/restact/restact-site/blob/0d586e944d90c0c84f59d926be48ec309612ef4b/src/pages/issues/build.mdx).

The [restactd playground](https://github.com/restact/restactd/tree/main/examples/playground)
already distinguishes **Deploy** from **Update verb**. Look at `loadVerb`
and `authorAndDeploy` in [play.js](https://github.com/restact/restactd/blob/main/examples/playground/play.js).
Borrow the working request flow. The new idea is to start with the
visitor’s page, where the effect of an edit is immediately visible.

The Hono example mounts at `/restact`. Keep that prefix in the base URL.

| Intent | Request relative to the base URL |
|---|---|
| Check support as the current caller | `GET /.well-known/restact` |
| Get suggestions | `GET /act/shelf:fits?input=4` |
| Identify the definition and read its source | `GET /act/shelf:fits/meta`, then `GET /act/shelf:fits/code` with `Accept: text/javascript` |
| Replace the known local function’s source | `PUT /act/shelf:fits/code` with `Content-Type: text/javascript` |
| Upload a new function | `POST /act/modules?verb=shelf:roomForOneMore&kind=function&lang=text/javascript&produces=application/json` with `Content-Type: text/javascript` |

- Start with an exact local definition. Writing inherited code at the child
  can create a new local definition. Check the [override rules](draft-byrd-restact-protocol-00.md#overriding-an-inherited-verb-by-saving-code-code-override)
  and [identify the definition](interop/README.md#finding-the-rule-behind-a-link) first.
- Check [upload defaults and create-only support](interop/README.md#before-uploading-javascript).
  With `verb-conditional-requests`, send the code’s own `ETag` in
  `If-Match` for edits and restores, and `If-None-Match: *` for creation.
  On `412`, keep the draft and offer a comparison. Without these protections,
  use a disposable shelf with one writer and fresh names. A lookup cannot
  reserve a name. Don’t promise private uploads or conflict protection.
- Use synthetic data and a scoped editor identity. Keep operator tokens
  out of the page and shared links. Enforce permissions on the server.
  See the [session provider](https://github.com/restact/restact-js/tree/main/examples/session-provider-node)
  and [two-caller example](https://github.com/restact/restact-js/tree/main/examples/two-principal-node).
  The local starter’s in-memory state lasts until restart. Say so.

## Public playground

Keep the welcome page, original example and documentation available as
static assets. When someone first needs a live session, verify [Turnstile on the server](https://developers.cloudflare.com/turnstile/get-started/server-side-validation/)
and let them run the public example. Allocate a private object on first save.

- Let visitors edit JavaScript functions over the seven fixed sample
  issues. Disable arbitrary HTTP endpoints, uploads of other file types,
  external calls, secrets, LLMs, background work and unrelated data access.
- Offer an explicit, revocable, read-only preview link. Keep it stable
  across saves until the workspace expires. Measure whether visitors need longer
  to edit. Show the expiry, offer reset and let the editor download their work.
- Validate results on the server and render only trusted catalog cards.
  Reject the entire invalid result. Give readers a fixed error, keep
  drafts and diagnostics with the editor, and keep raw endpoints, source,
  visitor labels and logs out of the preview. No public gallery.
- Limit workspace creation, saves, code size, storage and execution per
  visitor and globally. Start small, measure and adjust. Bound queues,
  logs and disk use. Expire stored work and provide a way to stop
  uploads and execution. Provide abuse reporting and workspace revocation.

### Website safeguards

The [Acorn launcher](https://github.com/restact/restact-site/blob/0d586e944d90c0c84f59d926be48ec309612ef4b/TRACKER.md#admission-and-overload)
checks the configured HTTPS origin and verifies a Turnstile proof before
opening a hosted session. The first run, save or share triggers the check.
Browsing the sample, drafting, reading a shared link and using guided mode
require no challenge. The launcher still binds only to loopback.

Bound new sessions globally, separate reader and editor allowances and
limit uploads within the editor allowance. Give queued calls four seconds
to start. Explain when to retry, keep the draft available and offer a
guided tab. When a save succeeded and only the result request failed,
let the visitor repeat the GET without uploading code again.

A stopped restactd ends all temporary projects and links. The launcher
backs off before starting a fresh host on demand. The open editor can
download its last known saved views and keep editing an unsaved draft.
The operator can restart in guided-only mode to pause live work.

Hosted editors and readers can expand **Report abuse** to find a common
project reference and a private contact. The reference grants no access.
An operator on the host can revoke that project and all its links. Pending
work loses access and the server discards an in-flight result before
releasing the private copy. This does not prevent a new session.

Local checks use simulated Turnstile responses and a real restactd process.
They cover rejection, overload, runtime failure and revocation. When changing the
hosting configuration, recheck the real challenge, cookie, cache rules,
report delivery and crash recovery in a controlled trial.

## Hosting and runtime choice

**Use fixed-price hosting and aim for under $10/month without sponsorship.**
At capacity, offer the guided exercise instead of provisioning more servers.

The public setup uses static assets, Turnstile and a
[Cloudflare Tunnel](https://developers.cloudflare.com/tunnel/) to
one fixed-price Linux VPS with local storage. Scale manually. Avoid any
metered service visitors can trigger, including logging and third-party
APIs. [Workers spending limits](https://developers.cloudflare.com/workers/platform/spend-management/)
can lag and cover only some charges. Keep the static example available
when the live playground is full or offline.

### Guided VPS check · December 26

The Ubuntu 26.04 LTS trial host has four vCPUs and about 7.2 GiB of usable
RAM. A dedicated service account runs the guided launcher on
`127.0.0.1:8788`. The [host setup](https://github.com/restact/restact-site/blob/d16cf0110a679d2b1a650b4ca8583f1da994e88a/ops/host/README.md)
covers recovery access, the firewall, security updates and monitoring.
The five-minute health check reported a successful run after a deliberate
test alert reached the operator.

Chromium reached the VPS through a private SSH connection at 390 and
1440 CSS pixels wide. Applying the #122 preset moved #123 ahead of #124
in both layouts. The browser made no API calls. The separate origin probe
received 200 for the tracker and the expected 503 for the paused verb.
This verified the guided build at `eb5330a`. Repeat the check on the
candidate build before inviting testers.

### Live candidate · December 26

Use the published [restactd RC.2 Linux x86-64 release](https://github.com/restact/restactd/releases/tag/v0.1.0-rc.2)
and its bundled JavaScript runner for the private trial. The development
build at `7e20bbfdef83` uses a different runner. Both passed the local
website tests. RC.2 gives us a downloadable pair with a verified checksum
and GitHub build attestation. The [packer](https://github.com/restact/restact-site/blob/35b06649be9b4b2357e66f77113461c96d056de5/ops/acorn/pack-runtime.sh)
also pins the single signing dependency used from the restact-js workspace.

The candidate website at `d16cf01` passed all 11 admission tests, both inputs
for each of the five examples and the Chromium walkthrough against RC.2.
The walkthrough included a host restart, recovery of saved work and rejection
of old reader links. Visitor verification was simulated.

For a local comparison, run `bash scripts/tracker/measure.sh restactd 4 warm 2`
with each matched pair. Two runs in opposite order on Node 24.22.3 used four
projects, two active clients, four CPUs, 3 GiB RAM and no swap. Median
save-to-result times were 195 and 209 ms for RC.2 and 220 and 242 ms for the
development build. Each run measured only 12 saves under substantial CPU
pressure. Use this as a regression check.

### Isolated VPS rehearsal · December 26

The [private rehearsal](https://github.com/restact/restact-site/blob/35b06649be9b4b2357e66f77113461c96d056de5/ops/acorn/RUNTIME.md)
passed on the VPS with the same candidate and Node 24.24.0. Separate
identities could run the shared example. Saving created private copies,
and deleting one left the other usable. All 11 admission tests passed.
The active guided site stayed on loopback throughout.

The [capacity checks](https://github.com/restact/restact-site/blob/6adf87cafed9fc25577228ed54cad6c8691a38ed/ops/acorn/RUNTIME.md#check-capacity-before-inviting-more-testers)
varied the number of saved projects separately from the number of clients
sending requests. The group included clients, website, restactd and workers.
It had three CPUs, 3 GiB of RAM, no swap, 256 tasks and 512 MiB of temporary
storage. Opening a session and getting the first result took 2.60–2.68 seconds
on a cold start across three runs. The warm median ranged from 139 to 194 ms.

| Saved projects | Active clients | First save p95 | Later save median | Later save p95 | Verb GETs/s | Peak memory |
|---:|---:|---:|---:|---:|---:|---:|
| 8 | 4 | 229 ms | 175 ms | 245 ms | 27 | 138.5 MiB |
| 64 | 4 | 237 ms | 168 ms | 190 ms | 26 | 187.8 MiB |
| 64 | 8 | 454 ms | 354 ms | 427 ms | 27 | 204.8 MiB |

Each row is one run. Save times include the GET that returns the new order.
The first save also creates the private copy. Each active client made six
later edits and 20 repeated reads. At the copy limit an extra visitor could
still run the original and received a busy response on save.

**Keep 64 private copies and four concurrent host operations for the private
trial.** With four active clients, going from eight to 64 copies added 49 MiB
of peak memory with little change in median save time. Doubling active clients
at 64 copies roughly doubled median save time while read throughput stayed
near 27 per second. The test bypassed rate limits and the edge. Check bursts
through the protected hostname before estimating public capacity.

In a separate run, four editors kept working while 16 abandoned projects
expired in each of 12 waves. The test shortened idle expiry to ten seconds.
All 192 expired editor sessions and their reader links returned 410. Each
wave admitted a replacement and returned to five objects after cleanup.
Across 384 edits the median save took 166 ms and the 95th percentile was
203 ms. The group peaked at 237 MiB. After cleanup, restactd resident
memory rose from 77.7 to 78.8 MiB and the store from 1,520 to 1,544 KiB
between the first and last waves. Track both in a longer run with normal
timeouts to see whether they level off.

The [engine recovery rehearsal](https://github.com/restact/restact-site/blob/4ebea1ab0ad3d3f26673b8bbb2eeb95435aec9e2/ops/acorn/RUNTIME.md#check-cold-start-and-engine-recovery)
returned the original result in 2,558 ms cold and 115 ms after ending
the first session. Killing the isolated restactd process invalidated
both editor and reader access. After the restart delay a fresh session
returned the original in 432 ms and saved successfully. The launcher
stayed up. The [permanent hostname trial](#permanent-hostname--december-27)
covered a separate launcher crash.

### Protected preview · December 26

On the temporary hostname, signed-out requests to the home page, issue
tracker, priority verb and session endpoint all redirected to Access.
The connector required the application's Access token and forwarded all
paths to the loopback listener. A signed-in tester opened the guided
exercise, then completed Turnstile and saved a rule after live activation.
The shared restactd process started and the connector reported no errors.

The private preview also needed the Access cookie when a reader fetches
the verb. Chromium reproduced a missing cookie on that GET. The website
fix at `9515978` passed a local test with a simulated Access cookie.
The launcher checks the reader token independently of any editor cookie.

After the live upgrade to `9515978`, the service passed its loopback
probe and all four signed-out requests still redirected to Access.
In a second browser session signed into Access, a tester opened a fresh
read-only link and reran the priority verb after saving #122 in the
editor. The export bug (#123) replaced the dark theme (#124) at the top.
After the editor revoked the link, the reader could no longer fetch the
result. This tested revoking one link. The next trial covered a whole project.

The hosted triage bot picked the export bug (#123) after the tester
saved the change proposed in #122. The tester restored the previous rule
in Acorn and reran the bot in its existing tab. It picked the dark theme
(#124) again. Only the server rule changed.

When switching from the reader test to the bot test, the tester lost
their place and restarted from the homepage with step-by-step guidance.
The cause is still unclear. In the first unprompted session, watch what
the visitor does after saving and whether they discover the bot on their
own. If they open it, see whether they know where to restore the rule
and how to check the new result.

### Permanent hostname · December 27

The private live demo moved to `demo.restact.org`. Signed-out requests
to the homepage, tracker, priority verb and session endpoint redirected
to the expected Access login. The connector required Access and the
launcher rejected the old hostname.

With two independent browser sessions, each with a saved rule, the
operator revoked one project using its **Report abuse** reference.
The session and private copy counts both fell from two to one. The
affected editor reported expiry and its reader could no longer refresh.
The other editor restored the previous rule successfully. The runtime
stayed up. On December 28, we confirmed that the private security
contact received the test report.

In a signed-out test alternating between `/act/issues:priority` and
`/_issuetracker`, the first 60 requests redirected to Access. Request
61 and a check on the other path returned 429. Both paths redirected
again 12 seconds later. The public homepage stayed available and the
connector request count did not increase. Test shared networks and
authenticated traffic separately before drawing capacity conclusions.

The first scheduled [live monitor](https://github.com/restact/restact-site/blob/4831b3d829582ca432c2da9927e687e53317001d/ops/host/README.md#monitor-the-live-demo)
check passed. At that point it expected private access. For a guided
fallback rehearsal,
move the live check aside while keeping the host and tunnel checks active.
Restore it afterward. Recheck the route fingerprint after access changes.

The operator deliberately killed the live launcher. systemd cleaned up
the old restactd process and started a new launcher about four seconds
later. The next scheduled monitor check passed. In the same browser
window, the tester refreshed the tracker and saved #122 again. The new
launcher started one restactd process on demand. The restart count
remained at one and the tunnel recorded no request errors. The four
seconds measure launcher restart time only. A visitor still needs to
start a new project and wait for the engine to load.

### Private website upgrade · December 28

The private demo moved from `41491a6` to the [merged website](https://github.com/restact/restact-site/commit/b4af87610cf51d67f125c414bc61704908294375).
The engine, JavaScript runner and service unit matched the previous
release byte for byte. The operator reported zero sessions and zero
private copies before the rehearsal and again before the switch.

On the VPS, the candidate passed the permission checks and all 13
admission tests. With eight projects and four active clients, the
median time from save to result was 169 ms across 24 saves. The 95th
percentile was 202 ms. These are loopback measurements.

After activation, the release files matched the manifest. The launcher
returned 204 on its readiness check. Signed-out requests to the homepage,
tracker, priority verb, session endpoint and readiness endpoint all
redirected to Access. In a fresh Chromium session on `restact.org`,
applying the #122 preset put #123 first without contacting the live demo.
The first scheduled monitor check after the switch passed. The tunnel
reported four connections and zero request errors.

### When the live demo is unavailable

In a local Chromium test, a simulated 503 on the first save left the
custom draft in place. Acorn offered **Open the guided demo**. Following
that link opened the same feature request (#122) in a new tab. Applying
the preset moved #123 to the top without making another API call.

For first visits, [website PR #82](https://github.com/restact/restact-site/pull/82)
keeps the entry page on `restact.org`. With the launch flag enabled, a
credential-free check waits up to 2.5 seconds for the launcher to accept
new visitors. On failure the selected exercise opens in guided mode.
**Try live again** opens another tab and leaves the preset result intact.
An operator can also pause live execution by switching to guided-only mode.

Local Chromium checks covered all three exercises with simulated outages,
capacity errors, a login redirect, a late success and a fresh live retry.
The December 27 trial ran website revision `41491a6` with restactd
RC.2 and its JavaScript runner. All 13 admission tests passed. Before the first
visitor, `GET /_issuetracker/ready` on loopback returned 204, allowed
`https://restact.org` and set no cookie. The engine stayed idle. Signed-out
requests to the demo homepage, tracker, priority verb, session endpoint and
readiness check all redirected to Access. The public site stayed guided.
The first scheduled monitor check after activation passed. A signed-in
tester saved #122 and confirmed that the export bug (#123) moved to the
top. A fresh read-only link opened in a separate private window also
showed #123 first. One restactd process was running after the save.
Readiness still returned 204, with no launcher restarts or tunnel
request errors.

The tester then added the `unanswered` view from #114 through the
protected hostname. It returned `[114,116,110]`. Refreshing the original
`priority` reader link still showed #123 first. The two views kept
independent rules.

A local copy of the launch build received a real signed-out 302 from
Cloudflare Access on the readiness check. Chromium stayed on the guided
exercise for #122. Applying the preset put #123 first without another
API request. This covered the sign-in redirect. With Access enabled, a signed-out
browser can still see the login during a tunnel outage.

### Private tunnel rehearsal · December 28

The connector was offline for 37 seconds, from 02:00:39 to 02:01:16 UTC
on December 29. The public #122 page returned HTTP 200 during that interval.
The Acorn launcher kept the same process ID and passed its loopback checks
before, during and after the outage. Access still required sign-in after
reconnection. The next 12 scheduled checks passed.

A separate Chromium test blocked `demo.restact.org`. The public #122
preset put #123 first without requesting the demo or its API. In a local
copy of the deployed RC.2 package, the editor and reader went offline for
37 seconds. After reconnection, the same reader fetched a fresh response
with #123 first. This test did not exercise Cloudflare Access.

The live rehearsal left two browser checks unconfirmed. For a repeat,
use a disposable project in a planned maintenance window. Save #122
and open a read-only link in a second browser. Apply the public
preset while the connector is offline.
As soon as it reconnects, refresh the same reader. Confirm that both
show #123 first. The project expires
after five idle minutes or 20 minutes total.

For direct bookmarks, verify the redirect separately from the homepage.
Follow the
[bookmark instructions](https://github.com/restact/restact-site/blob/0d586e944d90c0c84f59d926be48ec309612ef4b/ops/acorn/README.md#bookmarks-on-the-demo-hostname)
for first visits directly to the demo hostname. Test the actual Cloudflare
rule with a fresh browser and the tunnel offline. A successful check cannot
guarantee that the server will stay up through the next page load.

### Rollout on a fresh host

Follow the [hosting guide and launch checklist](https://github.com/restact/restact-site/blob/0d586e944d90c0c84f59d926be48ec309612ef4b/ops/acorn/README.md).
Use `demo.restact.org` as the origin for the whole live tracker.
The tunnel points to the website launcher on loopback. The browser sends
its session requests and `/act/` calls to that same hostname. Leave the
static site and its guided exercise on `restact.org`.

For a [temporary test hostname](https://github.com/restact/restact-site/blob/0d586e944d90c0c84f59d926be48ec309612ef4b/ops/acorn/PRIVATE.md#optional-temporary-hostname),
reuse the VPS and accept only the trial origin. Keep the permanent website
links unchanged. During a private trial, have an operator sign in after a restart,
run the original once and end the project before inviting testers.
This checks real visitor verification and warms the shared engine.

1. Follow the [private deployment guide](https://github.com/restact/restact-site/blob/0d586e944d90c0c84f59d926be48ec309612ef4b/ops/acorn/PRIVATE.md).
   Protect the entire hostname with a tester allowlist and bypass shared
   caching before routing the tunnel. Check that signed-out visitors need
   to authenticate for both the page and the verb. Repeat the guided
   walkthrough after sign-in and test the edge limits.
2. Enable the live service with a separate systemd drop-in, pinned runner
   and Turnstile credential. Verify the complete #122 walkthrough and
   reader links, including a project revocation. Rehearse returning to
   guided mode and losing the entire demo host.
3. When opening the host to the public, update the monitor to expect
   public access and check the editor from a signed-out browser. Set
   `PUBLIC_ACORN_LIVE=1` on the static build only. Leave it unset on the VPS.
   Remove the setting and rebuild to send visitors back to the static
   exercise during a prolonged outage. Keep indexing a separate decision.

On December 28 the opt-in build of `b4af876` passed validation on all
27 pages. A browser fixture verified the handoff, timeouts, fallback,
privacy and retry links. The local RC.2 package passed all 13 admission
tests and the tracker suite, including independent readers, expiry and
recovery. The monitor passed 21 unit tests.

### Public demo route · December 28

After the Access change, a signed-out browser reached the live editor
without creating a project. The public probe checked the HTML, anonymous
verb response and cache headers. A readiness request from `restact.org`
returned 204 in 113 ms in one browser run. The new route matched the
expected public fingerprint for the existing tunnel.

In Chromium, the deployed homepage opened the public editor for #122.
Its readiness request returned 204 and sent neither cookies nor a referrer.
The explicit guided link put #123 first without contacting the demo.

Blocking the readiness request in a separate browser test kept the visitor
on the static site. Applying the preset put #123 first. After the block
was removed, **Try live again** opened the live editor in a new tab and
preserved the guided result.

After the Cloudflare bookmark rule was deployed, fresh visits to
`demo.restact.org/issues/` and the #114, #119 and #122 exercise URLs
each received one 302 to the static site. One readiness check then
opened the requested live exercise, defaulting to #122 for the bare URL.
The reader URL pattern, an explicit guided link and a browser with a
synthetic editor cookie skipped the redirect. The anonymous API probe
and public monitor also passed.

With readiness blocked only in Chromium, a direct #114 bookmark opened
the guided exercise. Applying the preset returned #114, #116 and #110.
After restoring connectivity, **Try live again** opened the live
`unanswered` exercise in a new tab and preserved the guided result.

The private monitor flagged only the planned route change. The check
when switching to public mode and the next scheduled check both passed.
The launcher stayed up and the tunnel reported four connections and
zero request errors.

Keep Cloudflare Web Analytics enabled for page visits and performance.
In a Chromium test of the editor and reader, intercepted beacon reports
included the page path. The test query, reader fragment and draft markers
were absent. Repeat the check after changes to the analytics configuration.
Page visits alone cannot tell us how many sessions reached a save.

### Production walkthrough · December 29 UTC

The [usage update](https://github.com/restact/restact-site/pull/86)
went live on both hosts. All 14 admission tests passed on the VPS.
The operator checked for zero sessions and private copies before the
restart, including while the dedicated tunnel was stopped. The first
scheduled monitor check passed after the upgrade. The tunnel reported
four ready connections. Both sites linked to the privacy page.

In the public editor, saving #122 moved #123 above #124. A read-only
link worked. In a separate guided check, #123 also moved to first place
without calling the live API. The next newcomer review should check
what the visitor thinks changed and whether the bot or reader helps
them explain who sees it.

The [operator report](https://github.com/restact/restact-site/blob/0d586e944d90c0c84f59d926be48ec309612ef4b/ops/acorn/README.md#optional-daily-usage-report)
registered saves, link creation and a successful reader request.
First-save conversion is the share of sessions with a successful write.
A person can start multiple sessions, and operator walkthroughs count too.
The counters group activity by session start day in UTC and keep 30 days
of totals. They omit individual histories, code, IDs and link tokens.
The [privacy page](https://restact.org/privacy/) explains the separate
roles of these counters, Cloudflare Web Analytics and Turnstile.

The shared launcher allows 320 sessions, 64 private copies, four
concurrent operations and 24 waiting. The service group has three CPUs,
3 GiB of RAM, 256 tasks and 512 MiB of temporary storage. The [VPS
measurements](#isolated-vps-rehearsal--december-26) bypassed the edge.
The local comparisons below used different limits. Neither establishes
sustained public throughput.

### Local capacity trial · December 24

**Use one shared restactd host for the private VPS trial.** Give the
original issue object and priority function public read and execution
permissions. Keep writes owner-only. Use distinct temporary subjects for
the visitors who run the original, so normal per-caller quotas still work.

On first save, seed an object with the original data and rule. Only that
project's editor may edit or inspect its code. Its reader may read the issue
data and execute a view. A token issued by the website selects one view.
The browser URL and existing reader links stay stable across the first save.
Deleting the object also removes the bound functions under strict binding.

Keep confined worker processes for visitor JavaScript. Shared hosting puts
several projects in the same store and failure domain. The first local
settings allow 64 private copies, 320 total sessions, four concurrent host
operations and 24 waiting. Vary the number of saved copies independently
of how many people are making requests. Measure queue time, the proportion
of rejected saves and the rate of idle expiry.

On the same four-CPU, 3 GiB local test setup as below, one shared host
held 128 saved projects. With eight clients repeatedly editing and reading,
the group peaked at 218 MiB. The 95th percentile was 1.07 seconds for
the first save and 972 ms for later saves, including the GET. After deleting
the projects the group still held 167 MiB at the half-second mark. The
machine was under heavy CPU pressure. Treat these as feasibility results.
Repeat the [128-copy trial](https://github.com/restact/restact-site/blob/d16cf0110a679d2b1a650b4ca8583f1da994e88a/TRACKER.md#shared-host-trial-december-24-2026)
on the VPS before raising the private copy limit beyond 64.

A [repeated expiry test](https://github.com/restact/restact-site/blob/d16cf0110a679d2b1a650b4ca8583f1da994e88a/TRACKER.md#repeated-arrivals-and-expiry)
kept four editors working through twelve waves of 16 abandoned projects.
All 192 expired editor sessions and their reader links returned 410.
Only the original and four active objects remained after each cleanup.
Resident memory after cleanup stayed between 74.1 and 74.7 MiB for
restactd. Most growth was in the Node process running both the website and
test clients. Run the load generator separately on the VPS. Extend the
three-minute test with realistic pauses and monitor disk usage over time.

### Earlier comparison with a separate runtime per project

[The website benchmark and measurements](https://github.com/restact/restact-site/blob/d16cf0110a679d2b1a650b4ca8583f1da994e88a/TRACKER.md#measure-a-local-hosting-trial)
cover 27 local runs with four CPUs, 3 GiB of RAM and swap disabled per run.
The cap covers the launcher, HTTP clients, runtimes and workers together.
Each visitor opens a separate project, edits the issue ranking, checks an
independent preview, adds an unanswered view and repeatedly calls the verb.
The figures below are medians of three runs with the launcher already warm.
Save time includes the PUT and the GET that shows the result.

| Eight active projects | restactd | restact-js |
|---|---:|---:|
| Median time to the first ranked list | 481 ms | 470 ms |
| 95th percentile save time | 181 ms | 72 ms |
| Reads per second in a burst | 64 | 552 |
| Active memory after the burst | 272 MiB | 364 MiB |
| Peak memory during the full run | 353 MiB | 390 MiB |
| Memory 500 ms after project deletion | 104 MiB | 293 MiB |

Node handled more requests and responded faster. Rust used less memory with
the projects active. At 16 projects their peak memory was nearly identical
and Rust's 95th percentile save time rose to 403 ms. On this workload the
first reason to limit simultaneous edits is the wait for a response. Under
heavy background CPU load, an exploratory run at eight projects took 507 ms
at the 95th percentile on Rust. Rerun on the rented machine before sizing it.
Loopback measurements omit Cloudflare, network latency and browser rendering.

The dedicated Rust launcher used a filesystem store per project, required Linux worker
confinement and a private compile cache shared by hosts in the same launcher.
One host prepares the pinned JavaScript runner. A cold burst of three visitors
took 1.34 seconds to see their first result. Once warm, three new projects
took 267 ms. Stores, signing keys and project code remain separate.

The TypeScript implementation is the embedding example. Its available Node
worker pool shares the app process. Revisit the public choice when the
[Linux process executor](https://github.com/restact/restact-js/issues/247)
and [tenant isolation tests](https://github.com/restact/restact-js/issues/249)
are ready. Matching cgroup limits let us compare the website adapters.
They do not make the two isolation models equivalent.

Use the same revision for the Rust host and its QuickJS component. The local
trial built both at `554f97602` in release mode. The Node run used restact-js
`61c0b4dd` with its own pinned component. A previous Rust build refused the
component from a different revision. Recheck the pairing after upgrades.

Each measured run checked the full-project response, guided fallback, a
looping function, recovery, deletion, a replacement project and shutdown.
Other projects returned correct answers during the overrun test. The suite
also checks that no child process or project directory survives shutdown.
The 27-page site check, browser walkthroughs and five runnable examples
passed on the tested builds.

A separate expiry check ran four waves of eight new projects per adapter
with a 1.8-second lifetime. After each wave, expired editor cookies and
preview tokens returned 410, temporary stores were gone and worker counts
returned to baseline. Four seconds after the last wave, the Rust group held
87 MiB and Node held 310 MiB. These short runs do not establish a steady
memory footprint.

### Future upgrades and capacity checks

Use the [launch checklist](https://github.com/restact/restact-site/blob/0d586e944d90c0c84f59d926be48ec309612ef4b/ops/acorn/README.md#launch-checklist).
For the next [website upgrade](https://github.com/restact/restact-site/blob/0d586e944d90c0c84f59d926be48ec309612ef4b/ops/acorn/RUNTIME.md#upgrade-an-active-live-trial),
pin the merged site revision and keep the tested engine and runner pair.
Check session and copy counts before rehearsal. Pause new arrivals
and confirm both counts are zero immediately before restarting. A restart
ends all temporary projects and reader links. Verify a fresh save,
a reader refresh and the monitor afterward.
Test any engine upgrade separately with its matching JavaScript runner.

Before raising the limits, measure sustained mixed traffic with normal
expiry, memory and storage pressure, and recovery after a crash. Test
the public path through Cloudflare separately. Keep the guided experience
independent. Record any runtime gaps in the implementation projects.

## How to judge the result

The goal is **faster navigation along with improved comprehension**.
Review as we go. Can a newcomer see why the change matters, predict
who it affects and imagine a feature they would add elsewhere? What
makes them want to try a second edit? People who already know REST:ACT can
help check the mechanics. Ask newcomers to judge the first visit.

Automate what we can verify. Exercise the real requests in two browser
sessions. Check that a reader can use the link but cannot save, an edit
preserves the method and policy, a new upload leaves the original intact,
and restoring code preserves later data changes. Test a failed save and
a stale edit where supported. For previews, try an invented ID, an ID
visible only to the editor, a direct request for raw output and a revoked
or expired link. Check the page on a phone and with a
keyboard. Finish with a runnable local example, a short way to try it
and a clear account of what still stands between it and public hosting.
