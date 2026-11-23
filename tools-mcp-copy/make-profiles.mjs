// Gera perfis de teste por instância (processId fixo, sem executablePath) a partir de ship-dev-debug.
import fs from "node:fs"; import path from "node:path";
const root = process.env.MCP_ROOT; const out = path.join(root, "scripts/live/stage3/profiles-gen");
fs.mkdirSync(out, { recursive: true });
const base = JSON.parse(fs.readFileSync(path.join(root, "profiles/ship-dev-debug.json"), "utf8"));
const arg = process.argv[2] ?? path.join(root, "scripts/live/stage3/instances.json");
const map = JSON.parse(arg.trim().startsWith("{") ? arg : fs.readFileSync(arg, "utf8")); // { "S1": pid, ... } ou caminho do arquivo
for (const [name, pid] of Object.entries(map)) {
  const p = structuredClone(base); p.id = `inst-${name.toLowerCase()}`; p.exportDir = `exports/inst-${name.toLowerCase()}`;
  delete p.settings.executablePath; p.settings.logPath = `D:\\Dev\\ShipTestRun-${name}\\logs\\Ship of Harkinian.log`; p.settings.processId = pid;
  fs.writeFileSync(path.join(out, `inst-${name.toLowerCase()}.json`), JSON.stringify(p, null, 2));
}
console.log("perfis:", Object.keys(map).join(","));
