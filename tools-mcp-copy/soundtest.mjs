// Teste 7 (sons): mede o pico de audio do processo durante cada acao (musica zerada, SFX 100). uso: soundtest.mjs <pid>
import { spawn } from "node:child_process";
import path from "node:path";
const pid = process.argv[2]; const root = process.env.MCP_ROOT;
const base = root.split("\\").join("/");
const { createApp } = await import(`file:///${base}/src/core/app.mjs`);
const { loadProfile } = await import(`file:///${base}/src/core/profiles.mjs`);
const app = await createApp(loadProfile(process.env.PROFILE, process.env.PROFILES_DIR));
const call = async (n, a = {}) => (await app.callTool(n, a)).structuredContent;
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const w = await call("inspect_ocarina_game"); const W = w.width, H = w.height;
const vw = W / H > 4 / 3 ? H * 4 / 3 : W, vh = W / H > 4 / 3 ? H : W * 3 / 4, ox = (W - vw) / 2, oy = (H - vh) / 2;
const px = (lx, ly) => [Math.round(ox + (lx / 320 + .5) * vw), Math.round(oy + (.5 - ly / 240) * vh)];
const measure = (secs) => new Promise((res) => { let out = ""; const p = spawn("powershell", ["-NoProfile", "-ExecutionPolicy", "Bypass", "-File", path.resolve(root, "scripts/live/stage3/audio-peak.ps1"), "-ProcessId", pid, "-Seconds", String(secs)]); p.stdout.on("data", (d) => (out += d)); p.on("close", () => { try { res(JSON.parse(out.trim().split("\n").pop())); } catch { res({ error: out }); } }); });
const state = async () => { const s = await call("get_menu_state"); return s.kind + (s.fileSelect ? "/" + s.fileSelect.configName : ""); };
const results = [];
async function act(name, fn, secs = 4) { const m = measure(secs); await sleep(1800); const t = Date.now(); await fn(); const r = await m; results.push({ name, peak: r.max, found: r.found, state: await state() }); console.log(JSON.stringify(results.at(-1))); await sleep(500); }
await act("silencio (linha de base)", async () => {});
await act("mover ponteiro no File Select", async () => { const [x, y] = px(-80, 21.6); await call("move_ocarina_mouse", { x, y }); });
await act("mover ponteiro de novo (outro botao)", async () => { const [x, y] = px(-80, -36.4); await call("move_ocarina_mouse", { x, y }); });
await act("clique em Options (confirmar)", async () => { const [x, y] = px(-80, -61.4); await call("click_ocarina_mouse", { x, y, button: "left" }); });
await act("botao direito (cancelar/voltar)", async () => { await call("click_ocarina_mouse", { x: 20, y: H - 20, button: "right" }); });
await act("controle: seta pra baixo (cursor)", async () => { await call("press_ocarina_key", { key: "ArrowDown" }); });
await act("controle: A (confirmar) em Options", async () => { await call("press_game_button", { button: "A" }); });
await act("controle: B (cancelar)", async () => { await call("press_game_button", { button: "B" }); });
console.log("RESULT " + JSON.stringify(results));
