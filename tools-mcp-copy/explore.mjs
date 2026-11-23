// Explorador de comandos para um perfil/instância: executa uma lista de passos e imprime o estado do File Select após cada um.
// uso: PROFILE=inst-s1 PROFILES_DIR=... node explore.mjs '[["click",-80,38],["right"],["key","Enter"],["text","AB"],["move",-80,0],["wheel",2],["cap","label"],["wait",1000]]'
import path from "node:path";
const root = process.env.MCP_ROOT;
const { createApp } = await import(`file:///${root.replaceAll(String.fromCharCode(92), "/")}/src/core/app.mjs`);
const { loadProfile } = await import(`file:///${root.replaceAll(String.fromCharCode(92), "/")}/src/core/profiles.mjs`);
const app = await createApp(loadProfile(process.env.PROFILE, process.env.PROFILES_DIR ?? path.join(root, "profiles")));
const call = async (n, a = {}) => (await app.callTool(n, a)).structuredContent;
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const win = await call("inspect_ocarina_game");
const W = win.width, H = win.height;
const vw = W / H > 4 / 3 ? H * 4 / 3 : W, vh = W / H > 4 / 3 ? H : W * 3 / 4, offX = (W - vw) / 2, offY = (H - vh) / 2;
const px = (lx, ly) => [Math.round(offX + (lx / 320 + 0.5) * vw), Math.round(offY + (0.5 - ly / 240) * vh)];
const CFG = { 2: "MAIN", 4: "COPY_SRC", 7: "COPY_DST", 12: "COPY_CONFIRM", 21: "ERASE_SEL", 24: "ERASE_CONFIRM", 33: "NAME_ENTRY", 37: "OPTIONS" };
async function st() {
  const s = await call("get_menu_state"); const f = s.fileSelect ?? {};
  if (s.kind === "play" && s.pause) return { kind: s.kind, pause: s.pause, dialog: s.dialog?.active ? s.dialog : undefined };
  return { kind: s.kind, cfg: CFG[f.configMode] ?? f.configMode, menu: f.menuMode, sel: f.selectMode, btn: f.buttonIndex, confirmBtn: f.confirmButtonIndex, file: f.selectedFileIndex, title: f.titleLabel, warn: f.warningLabel, kbd: [f.kbdX, f.kbdY, f.kbdButton], chars: f.newFileNameCharCount, quest: f.questType, msg: f.msgMode };
}
const OUT = [20, H - 20];
for (const c of JSON.parse(process.argv[2])) {
  const [op, a, b] = c;
  if (op === "click") { const [x, y] = px(a, b); await call("click_ocarina_mouse", { x, y, button: "left" }); }
  else if (op === "right") await call("click_ocarina_mouse", { x: OUT[0], y: OUT[1], button: "right" });
  else if (op === "move") { const [x, y] = px(a, b); await call("move_ocarina_mouse", { x, y }); }
  else if (op === "key") await call("press_ocarina_key", { key: a });
  else if (op === "text") await call("type_ocarina_text", { text: a });
  else if (op === "pad") await call("press_game_button", { button: a });
  else if (op === "tool") console.log("  tool:", JSON.stringify(await call(a, b ?? {})).slice(0, 160));
  else if (op === "wheel") await call("scroll_ocarina_mouse", { ticks: a });
  else if (op === "cap") { const r = await call("capture_game_frame", { label: a, includeImage: false }); console.log("  frame:", r?.file); }
  else if (op === "wait") await sleep(a);
  if (op !== "cap" && op !== "wait") await sleep(1500);
  console.log(JSON.stringify(c), "=>", JSON.stringify(await st()));
}
