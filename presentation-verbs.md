# Give an existing action a form

The pantry already has an action for updating stock. Volunteers at the
shelf need a way to enter a count on a phone. You can give them a form
without changing the action.

A **presentation verb** is a function that describes a screen. A compatible
client reads that description and draws the form. If you open the URL
directly in a browser, you’ll see JSON.

Here’s how the [local pantry](README.md#try-it) might look.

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

**Save count** calls the same action a script can use. The screen
and the action can change independently.

## Add a view

First [add `recount`](concepts.md#record-a-delivery) and leave the beans at their target count.
In the terminal where you set `BASE`, check that `service.features`
includes `presentation-verbs`.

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

Seeing the form gives no extra permissions. The server still checks
whether the caller can run `recount` and write the inventory. On sites
with [write scope](interop/write-scope.md), the client can limit writes
on the request that submits the form.

## Which program would you edit?

People keep entering the number of cans that just arrived. Change
**New total** to **Cans on the shelf now** in the view. The field
still sends `count`, so the action works as before.

| What you want to change | Where to [read and save the code](README.md#change-the-rule-keep-the-link) | Who sees the change |
|---|---|---|
| How the form asks for a count | `/act/pantry:stockView/code` | People using this screen |
| Which counts the pantry accepts | `/act/pantry:recount/code` | Everyone using the action, including scripts |

The form’s `min: 0` helps people enter a valid count. The action must
still check the input because anyone with permission can call it directly.

## What if someone else has the page open?

A second phone can show the new count before the next timed refresh.

In [the view’s code](#which-program-would-you-edit), add one line
just after `refresh: 60,` and save the program.

```js
subscribe: ["pantry"],
```

On a server that advertises `event-subscriptions` and publishes stock
changes, a compatible client can [listen for changes](draft-byrd-restact-events-00.md#introduction-events-introduction).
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
