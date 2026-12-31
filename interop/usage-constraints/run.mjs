// Run against fresh, disposable servers only. No existing server URL is accepted.
import assert from "node:assert/strict";
import { spawn } from "node:child_process";
import { createHash, randomBytes } from "node:crypto";
import { once } from "node:events";
import { mkdtemp, readFile, rm } from "node:fs/promises";
import { createRequire } from "node:module";
import { tmpdir } from "node:os";
import { join, resolve } from "node:path";
import { pathToFileURL } from "node:url";
import { test } from "node:test";
import { addressChecks } from "./address.mjs";
import { siteChecks } from "./club.mjs";
import { experiment } from "./experiment.mjs";

const [jsRoot, rustBin, ...targets] = process.argv.slice(2);
const js = resolve(jsRoot ?? "../restact-js");
const bin = resolve(rustBin ?? "../restactd/target/debug");
const packages = pathToFileURL(`${join(js, "packages")}/`);
const { SignJWT } = createRequire(new URL("core/package.json", packages))("jose");
const issuer = "experiment";
const audience = "club";
const component = new URL("runner/vendor/js_runner.wasm", packages);
const { sha256 } = JSON.parse(await readFile(new URL("runner/vendor/js_runner.json", packages)));
assert.equal(
  createHash("sha256")
    .update(await readFile(component))
    .digest("hex"),
  sha256,
);
console.log("QuickJS component", sha256);

async function startJS(t, key, binding, testAddress, gate) {
  const generated = await import(new URL("runner/gen/integrity.js", packages));
  assert.equal(generated.component, sha256, "Regenerate the pinned runner before testing");
  const { createCore, memoryStore } = await import(new URL("core/src/index.ts", packages));
  const { bearerProvider } = await import(new URL("core/src/bearer.ts", packages));
  const { createPool } = await import(new URL("runner/src/node/index.ts", packages));
  const runner = createPool({ size: 2 });
  t.after(() => runner.close());
  const target = binding === "strict" ? "rules:rank" : "shelf:rank";
  const core = createCore({
    ...(testAddress && { siteChecks }),
    nativeVerbs: [
      {
        route: "probe:pause",
        owner: "admin",
        kind: "function",
        policy: { execute: "public" },
        async handler() {
          await gate.pause();
          return new TextEncoder().encode("true");
        },
      },
      {
        route: "probe:allowed",
        owner: "admin",
        kind: "function",
        policy: { execute: "public" },
        calls: [
          { route: target, kind: "function" },
          { route: "club/rules:pick", kind: "function" },
        ],
        async handler(ctx) {
          try {
            if (ctx.input.length) await ctx.compose("club/rules:pick", ctx.input);
            else await ctx.compose(target, new TextEncoder().encode("[]"));
            return new TextEncoder().encode("true");
          } catch (error) {
            const expected = ctx.input.length ? "result-refused" : "forbidden";
            if (error.code !== expected) throw error;
            return new TextEncoder().encode("false");
          }
        },
      },
    ],
    basePath: "/restact",
    mcp: testAddress,
    objectBinding: binding,
    ...memoryStore(),
    runner,
    principal: bearerProvider({ key, algorithms: ["HS256"], issuer, audience }),
    etagKey: randomBytes(32),
  });
  return (path, init) => {
    const target = `/restact${path}`;
    return core.fetch(new Request(`http://localhost${target}`, init), {}, target);
  };
}

async function startRust(t, secret, target, binding, testAddress, gate) {
  const dir = await mkdtemp(join(tmpdir(), "usage-constraints-"));
  const binary = join(bin, testAddress || target === "native" ? "usage" : "restactd");
  const args = target === "native" ? [testAddress ? "native" : "ordinary-native"] : [];
  const child = spawn(binary, args, {
    cwd: dir,
    env: {
      PATH: process.env.PATH,
      HOME: dir,
      RESTACT_MCP: testAddress ? "1" : "0",
      RESTACT_BIND: "127.0.0.1:0",
      RESTACT_JWT_SECRET: secret,
      RESTACT_OBJECT_BINDING: binding,
      RESTACT_JS_RUNNER_WASM: join(js, "packages/runner/vendor/js_runner.wasm"),
      RESTACT_JS_RUNNER_SHA: sha256,
      RESTACT_COMPILE_CACHE_DIR: join(dir, "cache"),
      ...(target === "isolated" && {
        RESTACT_ISOLATION: "process",
        RESTACT_DATA_DIR: join(dir, "data"),
      }),
    },
    stdio: [target === "native" && testAddress ? "pipe" : "ignore", "pipe", "pipe"],
  });
  let log = "";
  let startup = "";
  t.after(async () => {
    if (child.pid && child.exitCode === null && child.signalCode === null) {
      const stopped = once(child, "exit");
      child.kill();
      await stopped;
    }
    await rm(dir, { force: true, recursive: true });
  });
  const url = await new Promise((ok, fail) => {
    const timeout = setTimeout(() => fail(Error(`Boot timeout\n${log}`)), 90000);
    child.on("error", (e) => {
      clearTimeout(timeout);
      fail(e);
    });
    child.on("exit", () => {
      clearTimeout(timeout);
      fail(Error(`Host exited\n${log}`));
    });
    for (const pipe of [child.stdout, child.stderr]) {
      pipe.on("data", (chunk) => {
        log = (log + chunk).slice(-5000);
        if (gate.pause && log.includes("usage:ranking-ready")) {
          const pause = gate.pause;
          delete gate.pause;
          pause().then(() => child.stdin.end("continue\n"));
        }
        if (pipe !== child.stdout) return;
        startup = (startup + chunk).slice(-16000);
        const match = startup.match(/REST:ACT host on (http:\/\/127\.0\.0\.1:\d+)\r?\n/);
        if (match) {
          clearTimeout(timeout);
          ok(match[1]);
        }
      });
    }
  });
  assert(startup.includes(`object binding: ${binding}`), startup);
  assert.equal(startup.includes("isolation: per-request worker process"), target === "isolated");
  assert.equal(startup.includes("mcp facet: on at /mcp"), testAddress);
  return (path, init) =>
    fetch(url + path, { ...init, redirect: "error", signal: AbortSignal.timeout(15000) });
}

for (const mode of targets.length ? targets : ["js", "rust"]) {
  const testAddress = mode.endsWith("-checked");
  const target = mode.replace(/-checked$/, "");
  assert(["js", "rust", "isolated", "native"].includes(target), "Use js, rust, isolated or native");
  for (const binding of ["strict", "implicit"]) {
    await test(`${mode} ${binding}`, async (t) => {
      const secret = randomBytes(32).toString("hex");
      const key = new TextEncoder().encode(secret);
      const gate = {};
      const send =
        target === "js"
          ? await startJS(t, key, binding, testAddress, gate)
          : await startRust(t, secret, target, binding, testAddress, gate);
      const tokens = new Map();
      for (const name of ["admin", "member", "reader"]) {
        const jwt = new SignJWT({ sub: name })
          .setProtectedHeader({ alg: "HS256" })
          .setExpirationTime("10m");
        if (target === "js") jwt.setIssuer(issuer).setAudience(audience);
        tokens.set(name, await jwt.sign(key));
      }
      const request = async (name, path, init = {}) => {
        assert(tokens.has(name));
        const headers = new Headers(init.headers);
        headers.set("Authorization", `Bearer ${tokens.get(name)}`);
        return send(path === "/mcp" ? path : `/act/${path}`, { ...init, headers });
      };
      const native = target === "js" || target === "native";
      await experiment(request, binding, native);
      if (testAddress) await addressChecks(request, native, gate);
    });
  }
}
