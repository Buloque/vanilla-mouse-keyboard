// 5 cliques rapidos no mesmo ponto; reporta quantas telas avancaram. uso: rapid.mjs <lx> <ly> [n]
import path from "node:path";
const root = process.env.MCP_ROOT;
const sep = String.fromCharCode(92);
const base = root.split(sep).join("/");
const { createApp } = await import(`file:///${base}/src/core/app.mjs`);
const { loadProfile } = await import(`file:///${base}/src/core/profiles.mjs`);
const app = await createApp(loadProfile(process.env.PROFILE, process.env.PROFILES_DIR));
const call = async (n, a = {}) => (await app.callTool(n, a)).structuredContent;
const win = await call("inspect_ocarina_game"); const W = win.width, H = win.height;
const vw = W / H > 4 / 3 ? H * 4 / 3 : W, vh = W / H > 4 / 3 ? H : W * 3 / 4, ox = (W - vw) / 2, oy = (H - vh) / 2;
const px = (lx, ly) => [Math.round(ox + (lx / 320 + 0.5) * vw), Math.round(oy + (0.5 - ly / 240) * vh)];
const [x, y] = px(Number(process.argv[2]), Number(process.argv[3])); const n = Number(process.argv[4] ?? 5);
const t0 = Date.now(); for (let i = 0; i < n; i++) await call("click_ocarina_mouse", { x, y, button: "left" });
const dt = Date.now() - t0; await new Promise((r) => setTimeout(r, 4000));
const s = (await call("get_menu_state")).fileSelect ?? {};
console.log(JSON.stringify({ clicks: n, sendMs: dt, configMode: s.configMode, buttonIndex: s.buttonIndex, selectMode: s.selectMode }));
