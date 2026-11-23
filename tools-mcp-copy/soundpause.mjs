// Sons na loja/pausa (musica zerada, SFX 100): mede o pico de audio do processo em cada acao. uso: soundshop.mjs <pid>
import { spawn } from "node:child_process"; import path from "node:path"; import fs from "node:fs"; import { connect } from "./lib.mjs";
const pid = process.argv[2]; const root = process.env.MCP_ROOT; const g = await connect();
const L = (sx, sy) => [(sx / 1000 - 0.5) * 320, (0.5 - sy / 750) * 240];
const measure = (secs) => new Promise((res) => { let out = ""; const p = spawn("powershell", ["-NoProfile", "-ExecutionPolicy", "Bypass", "-File", path.resolve(root, "scripts/live/stage3/audio-peak.ps1"), "-ProcessId", pid, "-Seconds", String(secs)]); p.stdout.on("data", (d) => (out += d)); p.on("close", () => { try { res(JSON.parse(out.trim().split("\n").pop())); } catch { res({}); } }); });
const dlg = async () => (await g.call("get_menu_state")).dialog;
const results = [];
async function act(name, fn, secs = 7) { const m = measure(secs); await g.sleep(3500); const t0 = Date.now() % 1000000000; await fn(); const r = await m; const ser = r.series ?? []; const pre = ser.filter((p) => p[0] < t0).map((p) => p[1]).sort((a, b) => a - b); const post = ser.filter((p) => p[0] >= t0 && p[0] < t0 + 2500).map((p) => p[1]); const med = pre.length ? pre[Math.floor(pre.length / 2)] : 0; const pk = post.length ? Math.max(...post) : 0; const row = { name, preMedian: med, postPeak: pk, sound: pk > med * 1.5 + 0.03, dialog: (await dlg()).textId }; results.push(row); console.log(JSON.stringify(row)); await g.sleep(400); }
await g.loadSave(); await g.call("fill_test_inventory", {}).catch(() => {});
await g.call("warp_to_entrance", { entrance: 0xB7 }); await g.sleep(8000); await g.call("warp_to_entrance", { entrance: 0xB7 }); await g.sleep(9000);
await act("silencio no gameplay (linha de base)", async () => {});
await act("controle: START abre a pausa", async () => g.call("press_game_button", { button: "START" }));
await g.sleep(2500);
for (const [name, lx, ly] of [["hover item A", -80, 40], ["hover item B", -40, 40], ["hover item C", 0, 10], ["hover item D", 40, 10]]) await act(`mouse: ${name} (cursor)`, async () => g.move(lx, ly), 6);
await act("mouse: clique em item (selecionar/equipar)", async () => g.click(0, 10), 6);
await act("mouse: roda do mouse (trocar pagina)", async () => g.call("scroll_ocarina_mouse", { ticks: 1 }), 6);
await act("mouse: botao direito (fechar/voltar)", async () => g.call("click_ocarina_mouse", { x: 20, y: g.H - 20, button: "right" }), 6);
await act("controle: START fecha a pausa", async () => g.call("press_game_button", { button: "START" }), 6);
fs.writeFileSync("docs/evidence/stage3/run5/sound_pause_S5.json", JSON.stringify(results, null, 1)); console.log("DONE");
