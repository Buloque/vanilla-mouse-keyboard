// Som: cliques/teclas rapidos no File Select nao devem estourar (pico >= 0.99 = clipping). uso: soundrapid.mjs <pid>
import { spawn } from "node:child_process"; import path from "node:path"; import { connect } from "./lib.mjs";
const pid = process.argv[2]; const g = await connect();
const measure = (secs) => new Promise((res) => { let out = ""; const p = spawn("powershell", ["-NoProfile", "-ExecutionPolicy", "Bypass", "-File", path.resolve(process.env.MCP_ROOT, "scripts/live/stage3/audio-peak.ps1"), "-ProcessId", pid, "-Seconds", String(secs)]); p.stdout.on("data", (d) => (out += d)); p.on("close", () => res(JSON.parse(out.trim().split("\n").pop()))); });
for (let i = 0; i < 6 && (await g.kind()) !== "file_select"; i++) { await g.click(0, 0); await g.sleep(3500); }
const one = async (name, fn) => { const m = measure(7); await g.sleep(1500); await fn(); const r = await m; console.log(name, "pico", r.max, "found", r.found); return r.max; };
const a = await one("1 clique unico", async () => { await g.click(-80, 38.5); await g.sleep(1500); await g.click(-150, -100, "right"); });
await g.sleep(2000);
const b = await one("30 cliques/teclas rapidos", async () => { for (let i = 0; i < 30; i++) { if (i % 3 === 0) await g.call("press_ocarina_key", { key: "ArrowDown" }); else await g.click(-80, 38.5 - (i % 4) * 30, i % 2 ? "left" : "right"); await g.sleep(60); } });
console.log(JSON.stringify({ single: a, rapid: b, clipping: b >= 0.99, ratio: b && a ? +(b / a).toFixed(2) : null }));
