# Give the pantry a page

The [pantry’s donation list](README.md#try-it) works as a plain link.
A volunteer keeping track of stock on a phone might prefer a page with
a heading and a short list that refreshes while they work.

On a site that supports **presentation verbs**, the volunteer can add that
view without changing the page other people use. A presentation verb is a
function that describes what to display. The site’s client draws the page
using controls it knows, such as lists, buttons and forms.

## Add a view

Use the local server from the [pantry example](README.md#try-it) and the
terminal where you set `BASE`. Check that `service.features` includes
`presentation-verbs` in discovery.

```sh
curl -sS "$BASE/.well-known/restact"
```

Add a function called `stockView`. The response type is
`application/vnd.restact.ui+json`. In a query string the plus sign is
written as `%2B`.

```sh
curl -sS "$BASE/act/modules?verb=pantry:stockView&kind=function&lang=text/javascript&produces=application/vnd.restact.ui%2Bjson" \
  -H 'Content-Type: text/javascript' \
  --data 'function invoke() {
    const items = obj.get("stock").map(item => ({
      type: "text",
      value: item.name + " (" + item.have + " of " + item.target + ")"
    }))
    return {
      type: "page",
      title: "Cans on the shelf",
      refresh: 60,
      blocks: [{ type: "list", style: "bullet", items }]
    }
  }'
curl -sS "$BASE/act/pantry:stockView"
```

Curl shows the JSON a client receives. With the original stock counts,
a client that renders this view would show the following list.

> **Cans on the shelf**
>
> - Tomatoes (6 of 10)
> - Corn (12 of 8)
> - Beans (8 of 10)

If you’ve [recorded the delivery](concepts.md#record-a-delivery), the last
line already reads “Beans (10 of 10)”. A compatible client refreshes this
view every minute while it’s visible. The donor’s `pantry:needed` link
still gives the short shopping list.

## How a site finds the view

The server marks the verb with `role: "view"` in discovery. A client can
offer it in navigation and fetch the view when someone selects it. Opening
the URL in a browser by itself returns JSON. The client supplies the layout
and controls. The volunteer’s code runs on the server.

The view is read-only and uses the caller’s permissions by default. A form
can point to a separate action, such as `pantry:recount`. The server checks
the caller’s permission to run that action when they submit the form.

The [UI catalog](registries/ui-catalog-nodes.md#node-contracts) defines each
control, including [page](registries/ui-catalog-nodes.md#page),
[list](registries/ui-catalog-nodes.md#list) and [text](registries/ui-catalog-nodes.md#text).
There’s no control for raw HTML or scripts. Clients show an inert placeholder
for a control they don’t recognize. The
[Presentation Verbs draft](draft-byrd-restact-presentation-00.md) defines
the media type, discovery rules and security requirements.
