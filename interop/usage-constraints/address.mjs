import assert from "node:assert/strict";
import { fixture, publicRead } from "./experiment.mjs";

// Both applications register these routes before the first upload.
const pick = "club/rules:pick";
const echo = "function invoke(input) { return JSON.parse(input).ids; }";
const bad = 'function invoke() { return ["guest-text"]; }';
const good = 'function invoke() { return ["kites"]; }';
const hidden = ["night-ferry"];

export async function addressChecks(request, native, gate) {
  const { checked, put, upload, expectResult, restore } = fixture(request, "result-refused");
  const deploy = (route, code, params) =>
    upload(route, code, { exec: "public", object: "deny", compose: "deny", ...params }, "member");
  const edit = (code) =>
    checked("member", `${pick}/code`, {
      method: "PUT",
      headers: { "Content-Type": "text/javascript" },
      body: code,
    });
  const call = (route, ids, who = "reader", headers) =>
    request(who, `${route}?input=${encodeURIComponent(JSON.stringify({ ids }))}`, { headers });

  async function mcp(ids, allowed, route = pick, expected = ids) {
    const res = await request("reader", "/mcp", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        Accept: "application/json, text/event-stream",
      },
      body: JSON.stringify({
        jsonrpc: "2.0",
        id: 1,
        method: "tools/call",
        params: { name: "call_function", arguments: { route, input: { ids } } },
      }),
    });
    const body = await res.text();
    assert.equal(res.status, 200, body);
    const payload = body.startsWith("{")
      ? body
      : body
          .split("\n")
          .find((line) => line.startsWith("data:"))
          ?.slice(5);
    assert(payload, body);
    const { result } = JSON.parse(payload);
    assert(result, body);
    assert.equal(result.isError === true, !allowed, body);
    if (allowed) assert.deepEqual(JSON.parse(result.content[0].text), expected);
    else {
      assert.match(body, /result-refused/);
      assert(!body.includes("guest-text"), body);
    }
  }

  await put("club", { $policy: publicRead, marker: true }, "member");
  await put("club/rules", { $policy: publicRead, marker: true }, "member");
  await deploy("club:pick", bad);
  await expectResult(await call(pick), null, "inherited code, exact address");
  await expectResult(await call("club:pick"), ["guest-text"], "same code at parent");
  for (const name of ["pick", "fixed", "tonight", "missing", "failed", "other"]) {
    await deploy(`club/rules:${name}`, echo);
  }
  await upload(
    "shelf:catch",
    `function invoke(input) {
    try { return compose("${pick}", input); }
    catch { return ["caught"]; }
  }`,
    { calls: pick, exec: "public" },
  );

  const both = ["red-moon", "kites"];
  for (const [ids, expected] of [
    [[], [[], [], []]],
    [both, [both, both, null]],
    [hidden, [hidden, null, null]],
    [["guest-text"], [null, null, null]],
    [
      ["kites", "kites"],
      [null, null, null],
    ],
    [[1], [null, null, null]],
    [{ id: "kites" }, [null, null, null]],
    ["guest-text", [null, null, null]],
    ["[]".padStart(512), [[], [], []]],
    ["[]".padStart(513), [null, null, null]],
  ]) {
    for (const [index, name] of ["fixed", "pick", "tonight"].entries()) {
      await expectResult(await call(`club/rules:${name}`, ids), expected[index], name);
    }
    await expectResult(await call("shelf:catch", ids), expected[1] ?? ["caught"], "parent");
  }
  await expectResult(await call("club/rules:other", ["guest-text"]), ["guest-text"], "sibling");
  await checked("reader", "club/rules/unstored", {}, [404]);
  await expectResult(await call("club/rules/unstored:pick", hidden), null, "inherited child");
  await put("club/rules/local", { $policy: publicRead, marker: true }, "member");
  await deploy("club/rules/local:pick", bad);
  await expectResult(await call("club/rules/local:pick"), null, "overridden child");
  await expectResult(await call("club/rules:missing", ["kites"]), null, "missing rule");
  const failure = await call("club/rules:failed", ["kites"]);
  const error = await failure.text();
  assert.equal(failure.status, 500, error);
  assert.equal(JSON.parse(error).restact_code, "internal", error);
  assert(!/checker-text|kites/.test(error), error);
  for (const name of ["fixed", "tonight"]) {
    await expectResult(await call(`club/rules:${name}`, hidden, "member"), hidden, name);
  }
  const member = await call(pick, hidden, "member");
  await expectResult(member, hidden, "authorized caller");
  await expectResult(await call("shelf:catch", hidden, "member"), hidden, "authorized parent");
  if (native) {
    await expectResult(await call("probe:allowed", hidden, "member"), true, "native member");
    await expectResult(await call("probe:allowed", hidden), false, "native reader");
  }
  const tag = member.headers.get("etag");
  assert(tag, "expected an output ETag");
  assert.match(member.headers.get("cache-control"), /private|no-store/i);
  const unchanged = await call(pick, hidden, "member", { "If-None-Match": tag });
  assert.equal(unchanged.status, 304, "accepted conditional GET");
  const refused = await call(pick, hidden, "reader", { "If-None-Match": tag });
  assert.equal(refused.headers.get("etag"), null, "no ETag for a refused answer");
  await expectResult(refused, null, "conditional");
  await mcp(["kites"], true);
  await mcp(["guest-text"], false);

  await put(`${pick}/policy`, { execute: "owner" }, "member");
  await checked("reader", pick, {}, [403]);
  await put(`${pick}/policy`, { execute: "public" }, "member");
  await edit(bad);
  await expectResult(await call(pick), null, "edited");
  await edit(good);
  await expectResult(await call(pick), ["kites"], "repaired");
  await restore("member", pick, bad);
  await expectResult(await call(pick), null, "restored");
  await deploy(pick, good, { produces: "text/plain" });
  await expectResult(await call(pick), null, "incompatible media");
  await deploy(pick, good, { kind: "action" });
  await expectResult(
    await request("reader", pick, { method: "POST" }),
    null,
    "incompatible action",
  );
  await deploy(pick, bad, { object: "allow" });
  await expectResult(await call(pick), null, "redeployed");
  await checked("member", `${pick}/code`, { method: "DELETE" });
  await expectResult(await call(pick), null, "inherited after deletion");
  await deploy(pick, bad);
  await expectResult(await call(pick), null, "recreated");
  await edit(good);
  await expectResult(await call(pick), ["kites"], "repaired again");
  console.log("Exact route, parent, conditional GET, MCP, replacement and sibling checks passed");
  await liveChecks(request, deploy, call, mcp, native ? gate : undefined);
}

// The guest sees a copy of a site-owned list, with just the two selected fields.
const rank = `function invoke(input) {
  const games = JSON.parse(input);
  if (games.some(g => Object.keys(g).sort().join() !== "id,minutes")) return ["guest-text"];
  return games.sort((a,b) => a.minutes - b.minutes).slice(0,5).map(g => g.id);
}`;

async function liveChecks(request, deploy, call, mcp, gate) {
  const { checked, put, upload, expectResult } = fixture(request, "result-refused");
  const live = "club/rules:live";
  const plan = "club/rules:plan";
  const kites = { id: "kites", minutes: 45, notes: "not part of the ranking input" };
  const moon = { id: "red-moon", minutes: 75 };
  const both = ["kites", "red-moon"];
  const lineup = (games, reader = true) =>
    put("lineup", {
      games,
      $policy: {
        read: reader ? ["owner", "sub:member", "sub:reader"] : ["owner", "sub:member"],
        write: ["owner"],
        delete: ["owner"],
      },
    });
  const run = (route = live, headers) => call(route, ["guest-text"], "reader", headers);
  await deploy(live, rank);
  await deploy(plan, rank);
  await upload(
    "shelf:today",
    `function invoke(input) {
    try { return compose("${live}", input); }
    catch { return ["caught"]; }
  }`,
    { calls: live, exec: "public" },
  );

  await expectResult(await run(), null, "missing catalog");
  await put("lineup", { $policy: publicRead, games: [kites] }, "member");
  await checked("reader", "lineup");
  await expectResult(await run(), null, "wrong catalog owner");
  await checked("member", "lineup", { method: "DELETE" });

  await lineup([moon, kites], false);
  await checked("reader", "lineup", {}, [404]);
  await expectResult(await run(), null, "read denied");
  await expectResult(await run("shelf:today"), ["caught"], "denied through parent");
  await expectResult(await call(live, [], "member"), both, "member access");
  await put("lineup", { games: [] }, "member", [403]);

  await lineup([moon, kites]);
  const allowed = await run();
  await expectResult(allowed, both, "authorized ranking ignores caller input");
  const tag = allowed.headers.get("etag");
  assert(tag);
  await expectResult(await run("shelf:today"), both, "allowed through parent");
  await expectResult(await run(plan), both, "exactly two hours");
  await expectResult(await call(plan, [], "member"), both, "member at two hours");
  await mcp(["guest-text"], true, live, both);

  if (gate) {
    // The probe makes the catalog change deterministic. A failed invocation
    // also unblocks the test, so a missing probe cannot pass silently.
    const ready = Promise.withResolvers();
    const resume = Promise.withResolvers();
    gate.pause = () => {
      ready.resolve();
      return resume.promise;
    };
    await deploy(
      live,
      `function invoke(input) {
      const ids = JSON.parse(input).sort((a,b) => a.minutes - b.minutes).map(g => g.id);
      compose("probe:pause", "");
      return ids;
    }`,
      { compose: "allow", calls: "probe:pause" },
    );
    const pending = run();
    try {
      const early = await Promise.race([ready.promise, pending]);
      if (early) assert.fail(`Ranking did not pause: ${early.status} ${await early.text()}`);
      await lineup([kites], false);
      await checked("reader", "lineup", {}, [404]);
    } finally {
      resume.resolve();
      delete gate.pause;
    }
    await expectResult(await pending, both, "in-flight call uses its captured games");
    console.log("Access revoked while ranking was paused");
  } else {
    await lineup([kites], false);
  }
  await expectResult(await run(live, { "If-None-Match": tag }), null, "revocation with old ETag");
  await expectResult(await run("shelf:today"), ["caught"], "revocation through parent");
  await mcp(["guest-text"], false, live);
  if (gate) await deploy(live, rank);
  await expectResult(await call(live, [], "member"), ["kites"], "member sees new catalog");

  await lineup([kites, { ...moon, minutes: 76 }]);
  await expectResult(await run(), both, "membership after grant");
  await expectResult(await run(plan), null, "one minute over");
  await expectResult(await call(plan, [], "member"), null, "member one minute over");
  await deploy(
    plan,
    `function invoke(input) {
    const games = JSON.parse(input);
    games[1].minutes = 1;
    return games.map(g => g.id);
  }`,
  );
  await expectResult(await run(plan), null, "changing the copy cannot shorten a game");
  await deploy(live, `function invoke(input) {
    const games = JSON.parse(input);
    games.push({ id: "guest-text", minutes: 1 });
    return games.map(g => g.id);
  }`);
  await expectResult(await run(), null, "changing the copy cannot add a game");
  await deploy(live, 'function invoke() { return ["red-moon"]; }');
  await lineup([kites]);
  await expectResult(await run(), null, "removed game");
  await deploy(live, rank);
  await lineup([]);
  await expectResult(await run(), [], "authorized empty list");
  const full = Array.from({ length: 32 }, (_, i) => ({ id: String(i), minutes: i + 1 }));
  await lineup(full);
  await expectResult(await run(), ["0", "1", "2", "3", "4"], "five from a full catalog");
  for (const invalid of [
    [kites, kites],
    [{ ...moon, minutes: 0 }],
    [{ ...moon, id: "bad id" }],
    [...full, kites],
  ]) {
    await lineup(invalid);
    await expectResult(await run(), null, "invalid catalog");
  }
  await lineup([{ id: "new-game", minutes: 10 }, kites]);
  await expectResult(await run(), ["new-game", "kites"], "catalog repair");
  console.log("Live catalog, permission changes, input copy and duration checks passed");
}
