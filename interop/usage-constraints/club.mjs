// Application code. Only the host sees these registrations and the saved durations.
const games = [
  { id: "kites", minutes: 45 },
  { id: "red-moon", minutes: 90 },
  { id: "night-ferry", minutes: 25 },
];

function selection(rows, timed = false) {
  const minutes = new Map(rows.map((g) => [g.id, g.minutes]));
  return {
    maxBytes: 512,
    accept(ids) {
      return Array.isArray(ids) && ids.length <= 5 &&
        new Set(ids).size === ids.length && ids.every((id) => minutes.has(id)) &&
        (!timed || ids.reduce((sum, id) => sum + minutes.get(id), 0) <= 120);
    },
  };
}

function byCaller({ caller }) {
  return caller.sub === "member" ? games : games.slice(0, 2);
}

async function live({ read }, timed = false) {
  const rows = await read({ path: "lineup", member: "games", owner: "admin" });
  if (!Array.isArray(rows) || rows.length > 32) return null;
  const input = [];
  for (const row of rows) {
    const { id, minutes } = row ?? {};
    if (
      typeof id !== "string" || !/^[a-z0-9-]{1,32}$/.test(id) ||
      input.some((g) => g.id === id) ||
      !Number.isInteger(minutes) || minutes < 1 || minutes > 1440
    ) return null;
    input.push({ id, minutes });
  }
  return { input, ...selection(input, timed) };
}

export const siteChecks = [
  { route: "club/rules:fixed", prepare: () => selection(games) },
  { route: "club/rules:pick", prepare: (call) => selection(byCaller(call)) },
  { route: "club/rules:tonight", prepare: (call) => selection(byCaller(call), true) },
  { route: "club/rules:live", prepare: (call) => live(call) },
  { route: "club/rules:plan", prepare: (call) => live(call, true) },
  { route: "club/rules:missing", prepare: () => null },
  { route: "club/rules:failed", check() { throw new Error("checker-text"); } },
];
