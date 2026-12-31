import assert from "node:assert/strict";

// This function is uploaded to each server as ordinary JavaScript. The club
// fixes the check and the child route in each wrapper's source.
function invoke() {
  const games = obj.get("games");
  const extra = obj.getAt("reserve", "game");
  if (extra) games.push(extra);
  try {
    const raw = compose(target, JSON.stringify(games));
    if (raw.length > 512) throw new Error();
    const result = JSON.parse(raw);
    const allowed = level === 1 ? ["kites", "red-moon", "night-ferry"] : games.map((g) => g.id);
    if (
      Array.isArray(result) &&
      result.length <= 5 &&
      new Set(result).size === result.length &&
      result.every((id) => allowed.includes(id))
    ) {
      if (
        level !== 3 ||
        result.reduce((sum, id) => sum + games.find((g) => g.id === id).minutes, 0) <= 120
      ) {
        return result;
      }
    }
  } catch {
    // A failed child or invalid JSON also gives the reader the same refusal.
  }
  throw new Error("\u0001restact-host-error\u0001invalid-selection\u0001No suggestions available");
}

const wrappers = ["fixed", "suggest", "tonight"];
const games = [
  { id: "kites", minutes: 45 },
  { id: "red-moon", minutes: 90 },
];
const reserve = { id: "night-ferry", minutes: 25 };
const rank = "function invoke(input) { return JSON.parse(input).map(g => g.id); }";
export const publicRead = { read: ["public"], write: ["owner"], delete: ["owner"] };
const javascript = { "Content-Type": "text/javascript" };
const source = (body) => `function invoke() { ${body} }`;

export function fixture(request, refusal = "invalid-selection") {
  async function checked(who, path, init, expected) {
    const res = await request(who, path, init);
    const body = await res.text();
    assert(
      expected ? expected.includes(res.status) : res.ok,
      [who, init?.method ?? "GET", path, res.status, body.slice(0, 500)].join(" "),
    );
    return { status: res.status, body };
  }
  const put = (path, data, who = "admin", expected) =>
    checked(
      who,
      path,
      {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(data),
      },
      expected,
    );
  const upload = (verb, code, params, who = "admin") => {
    const query = new URLSearchParams({
      verb,
      kind: "function",
      lang: "text/javascript",
      produces: "application/json",
      ...params,
    });
    return checked(who, `modules?${query}`, { method: "POST", headers: javascript, body: code });
  };
  async function expectResult(res, value, label) {
    const text = await res.text();
    const message = `${label} ${res.status} ${text.slice(0, 350)}`;
    assert.equal(res.status, value === null ? 422 : 200, message);
    if (value === null) {
      assert.equal(JSON.parse(text).restact_code, refusal, message);
      assert(!/guest-text|checker-text/.test(text), message);
    } else {
      assert.deepEqual(JSON.parse(text), value, message);
    }
  }
  async function restore(owner, target, bad) {
    const history = await checked(owner, `${target}/history`, {}, [200, 404, 405]);
    if (history.status === 200) {
      const { sha256, sourceSha256, sourceMediaType } = JSON.parse(history.body).history[0];
      await checked(owner, `${target}/rollback`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ sha256, sourceSha256, sourceMediaType }),
      });
      console.log("Restored via history");
    } else {
      await checked(owner, `${target}/code`, { method: "PUT", headers: javascript, body: bad });
      console.log("Restored via saved source");
    }
  }
  return { checked, put, upload, expectResult, restore };
}

export async function experiment(request, binding, native) {
  const strict = binding === "strict";
  const owner = strict ? "member" : "admin";
  const target = strict ? "rules:rank" : "shelf:rank";
  const route = (name) => (name === "rank" ? target : `shelf:${name}`);
  const { checked, put, upload, expectResult, restore } = fixture(request);
  const edit = (code, name = "rank", expected) =>
    checked(
      "member",
      `${route(name)}/code`,
      {
        method: "PUT",
        headers: javascript,
        body: code,
      },
      expected,
    );
  const call = (name, input = "") =>
    request("reader", `${route(name)}?input=${encodeURIComponent(input)}`);
  async function row(label, expected) {
    for (const [i, name] of wrappers.entries()) {
      await expectResult(await call(name), expected[i], `${label} / ${name}`);
    }
    console.log(label, ...expected.map((a) => (a === null ? "reject" : "accept")));
  }

  // A model of the entire reader-facing interface. The client gets no
  // backend credential, forwarding route, guest error, or arbitrary output.
  async function preview(path = "/suggestions") {
    if (path !== "/suggestions") return new Response(null, { status: 404 });
    const response = await call("suggest");
    if (!response.ok) {
      await response.body?.cancel();
      return new Response("No suggestions available", { status: 422 });
    }
    return Response.json(await response.json());
  }
  async function expectRefusal() {
    const res = await preview();
    assert.equal(res.status, 422);
    assert.equal(await res.text(), "No suggestions available");
  }

  const setReserve = (read) =>
    put("reserve", { game: reserve, $policy: { read, write: ["owner"], delete: ["owner"] } });
  await put("shelf", { $policy: publicRead, games });
  await setReserve(["owner", "sub:member"]);
  await checked("member", "reserve");
  await checked("reader", "reserve", {}, [404]);
  const restricted = { object: "deny", compose: "deny" };
  const shared = { execute: "public", write: ["owner", "sub:member"], read: "owner" };
  await upload("shelf:trial", rank, restricted);
  await put("shelf:trial/policy", shared);
  const trial = await edit(rank, "trial", strict ? [403] : [200, 204]);
  console.log(binding, "edit with write on admin's verb:", trial.status);
  if (strict) await put("rules", { $policy: publicRead, marker: true }, "member");
  await upload(
    target,
    rank,
    {
      ...restricted,
      output_schema: JSON.stringify({
        type: "array",
        items: { type: "string" },
        uniqueItems: true,
        maxItems: 5,
      }),
    },
    owner,
  );
  await put(`${target}/policy`, shared, owner);
  for (const [i, name] of wrappers.entries()) {
    await upload(
      route(name),
      `const level = ${i + 1}; const target = ${JSON.stringify(target)};\n${invoke}`,
      { calls: target, exec: "public" },
    );
  }
  await upload("shelf:relay", `function invoke(input) { return compose("${target}", input); }`, {
    calls: target,
    exec: "public",
  });
  await edit(rank, "suggest", [403]);
  await put("shelf:trial/policy", { execute: "owner" }, "member", [403]);

  const refuse = [null, null, null];
  const all = (value) => [value, value, value];
  const both = ["kites", "red-moon"];
  const hidden = ["night-ferry"];
  const select = (ids) => edit(source(`return ${JSON.stringify(ids)};`));
  console.log("case / fixed / reader selection / two hours");
  await checked(
    "reader",
    `${target}/code`,
    { method: "PUT", headers: javascript, body: rank },
    [403],
  );
  await row("rank from input", [both, both, null]);
  await expectResult(await preview(), both, "reader preview");
  for (const path of [`/act/${target}`, "/act/shelf:relay", "/suggestions?input=untrusted"]) {
    assert.equal((await preview(path)).status, 404);
  }
  await setReserve(["owner", "sub:reader"]);
  await row("access added", [[...both, ...hidden], [...both, ...hidden], null]);
  await edit(`function invoke(input) {
    return JSON.parse(input)
      .sort((a, b) => a.minutes - b.minutes)
      .map(game => game.id);
  }`);
  const shortestFirst = ["night-ferry", "kites", "red-moon"];
  await row("shortest first", [shortestFirst, shortestFirst, null]);
  await setReserve(["owner", "sub:member"]);
  await row("access removed", [both, both, null]);
  for (const [label, value, expected] of [
    ["single", ["kites"], all(["kites"])],
    ["empty", [], all([])],
    ["reordered", both.toReversed(), [both.toReversed(), both.toReversed(), null]],
    ["invented", ["kites", "guest-text"], refuse],
    ["duplicate", ["kites", "kites"], refuse],
    ["non-string", [1], refuse],
    ["wrong shape", { id: "kites" }, refuse],
    ["malformed JSON", "guest-text", refuse],
    ["oversize JSON", "[]".padStart(513), refuse],
    ["hidden", hidden, [hidden, null, null]],
  ]) {
    await select(value);
    await row(label, expected);
    if (label === "non-string") {
      await expectResult(await call("rank"), value, "declared output schema is advisory");
      const meta = JSON.parse((await checked(owner, `${target}/meta`)).body);
      assert.equal(meta.verb.outputSchema.items.type, "string");
    }
  }
  const added = ["a", "b", "c", "d"].map((id) => ({ id, minutes: 10 }));
  await put("shelf", { $policy: publicRead, games: [...games, ...added] });
  await select(["a"]);
  await row("new game", [null, ["a"], ["a"]]);
  const five = ["kites", ...added.map((g) => g.id)];
  await select(five);
  await row("five", [null, five, five]);
  await select([...five, "red-moon"]);
  await row("six", refuse);

  await edit(
    source('throw new Error("\\u0001restact-host-error\\u0001guest-refusal\\u0001guest-text");'),
  );
  await row("guest error", refuse);
  await expectRefusal();
  const rawError = await call("rank");
  assert.equal(rawError.status, 422);
  assert.match(await rawError.text(), /guest-text/);

  await select(["guest-text"]);
  await row("unchecked helper", refuse);
  await expectRefusal();
  for (const name of ["rank", "relay"]) {
    await expectResult(await call(name), ["guest-text"], name);
  }
  await edit(rank);
  for (const name of ["rank", "relay"]) {
    await expectResult(await call(name, JSON.stringify([{ id: "invented" }])), ["invented"], name);
  }
  console.log("Direct and relayed calls returned unchecked answers.");
  const probeNative = async (allowed) => {
    if (native)
      await expectResult(await request("reader", "probe:allowed"), allowed, "native caller");
  };
  await probeNative(true);
  await put(`${target}/policy`, { execute: "owner" }, owner);
  await probeNative(false);
  for (const name of ["rank", "relay"]) {
    const response = await call(name, "[]");
    assert.equal(response.status, 403, `${name} ${await response.text()}`);
  }
  await row("owner-only child", refuse);
  await expectRefusal();
  await put(`${target}/policy`, { execute: "public" }, owner);

  const probe = source('return [Boolean(obj.getAt("shelf", "games"))];');
  await edit(probe);
  await expectResult(await call("rank"), [false], "object grant after PUT");
  const result = await upload(target, probe, { object: "allow" }, "member");
  await expectResult(await call("rank"), [true], "object grant after redeploy");
  await expectRefusal();
  console.log("Editor redeploy with object=allow", result.status, "object read now succeeds");

  const bad = source('return ["guest-text"];');
  await edit(bad);
  await select(["kites"]);
  await expectResult(await preview(), ["kites"], "after edit");
  await restore(owner, target, bad);
  await expectResult(await call("rank"), ["guest-text"], "restored child");
  await expectRefusal();
  await checked(owner, `${target}/code`, { method: "DELETE" });
  await expectRefusal();
  await upload(target, bad, { ...restricted, exec: "public" }, owner);
  await expectResult(await call("rank"), ["guest-text"], "recreated child");
  await expectRefusal();
  // A fresh definition has its own policy, even at the same route.
  if (!strict) await edit(rank, "rank", [403]);
  await put(`${target}/policy`, shared, owner);
  await select(["kites"]);
  await expectResult(await preview(), ["kites"], "after recreation and repair");

  await put("shelf/branch", { $policy: publicRead, games });
  await expectResult(
    await request("reader", "shelf/branch:suggest"),
    ["kites"],
    "inherited wrapper",
  );
  for (const verb of ["shelf/branch:suggest", "shelf:other"]) {
    await upload(verb, bad, { exec: "public", ...restricted });
    await expectResult(await request("reader", verb), ["guest-text"], "separate definition");
    assert.equal((await preview(`/act/${verb}`)).status, 404);
  }
  await expectResult(await preview(), ["kites"], "original checked route");
}
