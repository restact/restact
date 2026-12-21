# Give the pantry a page

Priya finds four cans of tomatoes on the back shelf. That makes ten,
but the [donation list](README.md#try-it) still asks for four. She wants
to check the shelf counts on her phone and correct them on the spot.

After the [bean delivery](README.md#change-the-count-keep-the-rule), she selects
Tomatoes and enters the new total. Here’s how her screen might look.

> **Cans on the shelf**
>
> - Tomatoes (6 of 10)
> - Corn (12 of 8)
> - Beans (10 of 10)
>
> **Item**  Tomatoes ▾
>
> **New total**  10
>
> **Save count**

When Priya taps **Save count**, the form calls the pantry’s `recount`
action. The next donor opens the usual link and sees
`All stocked up`.

On a site that supports **presentation verbs**, a volunteer can add
this screen by uploading a function. It reads the inventory and returns
a description of the list and form. The site’s app draws them. Opening
the link directly in a browser gives you the description as JSON.

## Add a view

Continue on the [local pantry](README.md#try-it) after you’ve
[added the `recount` action](concepts.md#record-a-delivery). If you also recorded
[Bob’s pickup](concepts.md#what-can-we-spare), the corn count will be
“Corn (8 of 8)”. In the terminal where you set `BASE`, check that
`service.features` includes `presentation-verbs`.

```sh
curl -sS "$BASE/.well-known/restact"
```

Upload `stockView` alongside the donation list. In the response type
`application/vnd.restact.ui+json`, write the plus sign as `%2B` in the
query string. On a shared site, first check [who can see the new view
and whether the name is available](interop/README.md#before-uploading-javascript).

```sh
curl -sS "$BASE/act/modules?verb=pantry:stockView&kind=function&lang=text/javascript&produces=application/vnd.restact.ui%2Bjson" \
  -H 'Content-Type: text/javascript' \
  --data 'function invoke() {
    const stock = obj.get("stock")
    const items = stock.map(item => ({
      type: "text",
      value: item.name + " (" + item.have + " of " + item.target + ")"
    }))
    const form = {
      type: "form",
      fields: [
        { name: "name", label: "Item", type: "select",
          options: stock.map(item => item.name), required: true },
        { name: "count", label: "New total", type: "number",
          min: 0, step: 1, required: true }
      ],
      submit: { label: "Save count", verb: "pantry:recount" }
    }
    return {
      type: "page",
      title: "Cans on the shelf",
      refresh: 60,
      blocks: [{ type: "list", style: "bullet", items }, form]
    }
  }'
curl -sS "$BASE/act/pantry:stockView"
```

In the JSON, look for `submit.verb` to see what **Save count** will call.
Opening the view alone leaves the inventory untouched.

## Save a count

You can try the form’s request with curl. Each field supplies one value.
Even a [number field](registries/ui-catalog-nodes.md#form) sends text,
so the count is `"10"`. The action accepts both that and the number `10`.

```sh
curl -sS "$BASE/act/pantry:recount" -H 'Content-Type: application/json' \
  --data '{"name":"Tomatoes","count":"10"}'
curl -sS "$BASE/act/pantry:needed"
```

The action returns `{"name":"Tomatoes","have":10,"target":10}`. The list
now says `All stocked up`. The next time the client fetches the view it
shows “Tomatoes (10 of 10)”. Here `refresh: 60` asks it to check once a
minute while the page is visible.

**Could Bob save a count too?** In the [shared pantry](concepts.md#whose-permissions-count),
Bob can read stock but can’t change it. Even if he sees the form, the
server still checks his permission to run `recount` and write the inventory.

**What if the form is for one branch?** For north’s stock, the view
reads `pantry/north` and sets `submit.verb` to `pantry/north:recount`.
Priya can update both branches. On a server that supports write scope,
her client can [limit that save to north](interop/write-scope.md#send-the-narrowest-scope-you-need)
with a header on the HTTP request.

## Which program would you edit?

Volunteers keep entering the number of cans that just arrived. Priya
can edit the view, so she changes the label from **New total** to
**Cans on the shelf now**. The field still sends `count`, so the action
works as before.

| What you want to change | Where to [read and save the code](README.md#change-the-rule-keep-the-link) | Who sees the change |
|---|---|---|
| How the form asks for a count | `/act/pantry:stockView/code` | People using this screen |
| Which counts the pantry accepts | `/act/pantry:recount/code` | Everyone using the action, including scripts |

The form’s `min: 0` helps people enter a valid count. The action must
still check the input because anyone with permission can call it directly.

## What if someone else has the page open?

Another volunteer is counting corn across the room. Can their phone
show Priya’s new tomato count before the next minute is up?

In [the view’s code](#which-program-would-you-edit), add one line
just after `refresh: 60,` and save the program.

```js
subscribe: ["pantry"],
```

On a server that advertises `event-subscriptions` and publishes stock
changes, a compatible client can [listen for changes to the pantry](draft-byrd-restact-events-00.md#introduction-events-introduction).
When it hears about one, it fetches the view again with that volunteer’s
permissions. The minute timer still works. If the server lacks the
feature, the client ignores `subscribe`.

## How a site finds the view

Look up `pantry:stockView` in [discovery](concepts.md#what-does-this-server-support).
The server marks it with `role: "view"`. A client that understands views
can add it to navigation without knowing anything about food pantries.
The program runs on the server with the caller’s permissions by default.

The [UI catalog](registries/ui-catalog-nodes.md#node-contracts) defines each
control, including [page](registries/ui-catalog-nodes.md#page),
[list](registries/ui-catalog-nodes.md#list), [text](registries/ui-catalog-nodes.md#text)
and [form](registries/ui-catalog-nodes.md#form).
There’s no control for raw HTML or scripts. Clients show an inert placeholder
for a control they don’t recognize. The
[Presentation Verbs draft](draft-byrd-restact-presentation-00.md) defines
the media type, discovery rules and security requirements.
