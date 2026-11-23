// utilidades comuns dos testes da Etapa 3
import path from "node:path";
export async function connect() {
  const base = process.env.MCP_ROOT.split("\\").join("/");
  const { createApp } = await import(`file:///${base}/src/core/app.mjs`);
  const { loadProfile } = await import(`file:///${base}/src/core/profiles.mjs`);
  const app = await createApp(loadProfile(process.env.PROFILE, process.env.PROFILES_DIR));
  const call = async (n, a = {}) => { const r = await app.callTool(n, a); if (r.isError) throw new Error(n + ": " + JSON.stringify(r.content).slice(0, 200)); return r.structuredContent; };
  const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
  const w = await call("inspect_ocarina_game"); const W = w.width, H = w.height;
  const vw = W / H > 4 / 3 ? H * 4 / 3 : W, vh = W / H > 4 / 3 ? H : W * 3 / 4, ox = (W - vw) / 2, oy = (H - vh) / 2;
  const px = (lx, ly) => [Math.round(ox + (lx / 320 + .5) * vw), Math.round(oy + (.5 - ly / 240) * vh)];
  const click = async (lx, ly, button = "left") => { const [x, y] = px(lx, ly); return call("click_ocarina_mouse", { x, y, button }); };
  const move = async (lx, ly) => { const [x, y] = px(lx, ly); return call("move_ocarina_mouse", { x, y }); };
  const kind = async () => (await call("get_menu_state")).kind;
  // title -> File Select -> File 1 -> Yes -> gameplay
  const loadSave = async () => {
    for (let i = 0; i < 6 && (await kind()) !== "file_select"; i++) { await click(0, 0); await sleep(3500); }
    await click(-80, 38.5); await sleep(2500); await click(-80, -44); await sleep(10000);
    return kind();
  };
  return { app, call, sleep, W, H, px, click, move, kind, loadSave };
}
