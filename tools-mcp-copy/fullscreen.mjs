// Itens 12/13/21: tela cheia (no monitor secundario), volta ao modo janela e perda/retorno de foco (minimizar/restaurar sem roubar foco).
import fs from "node:fs"; import { connect } from "./lib.mjs";
const tag = process.env.PROFILE; const out = { profile: tag, steps: [] }; const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const step = (n, ok, info) => { out.steps.push({ n, ok, info }); console.log(`${ok ? "PASS" : "FAIL"} ${n} ${info ?? ""}`); };
let g = await connect(); const bi = async () => (await g.call("get_menu_state")).fileSelect?.buttonIndex; const cm = async () => (await g.call("get_menu_state")).fileSelect?.configMode;
const shot = async (n) => { const r = await g.app.callTool("capture_ocarina_game", {}); const im = r.content?.find((c) => c.type === "image"); if (im) fs.writeFileSync(`docs/evidence/stage3/run6/${tag}_fs_${n}.png`, Buffer.from(im.data, "base64")); };
for (let i = 0; i < 6 && (await g.kind()) !== "file_select"; i++) { await g.click(0, 0); await sleep(3500); }
step("no File Select (janela)", (await g.kind()) === "file_select", `${g.W}x${g.H}`);
async function probe(label) { // recalcula a geometria e confere hover + clique + voltar
  g = await connect(); const w = `${g.W}x${g.H}`;
  await g.move(-80, 21.6); await sleep(900); const b2 = await bi(); await g.move(-80, 5.3); await sleep(900); const b3 = await bi();
  step(`${label}: hover File 2 e File 3 (${w})`, b2 === 1 && b3 === 2, `btn ${b2},${b3}`);
  const c0 = await cm(); await g.click(-80, -20); await sleep(2500); const c1 = await cm(); step(`${label}: clique em Copy`, c1 !== c0, `cm ${c0}->${c1}`);
  await g.call("click_ocarina_mouse", { x: 20, y: g.H - 20, button: "right" }); await sleep(2500); const c2 = await cm(); step(`${label}: botao direito volta`, c2 === c0, `cm ${c2}`); await shot(label.replace(/\W/g, "_"));
}
await probe("janela");
await g.call("toggle_fullscreen", {}); await sleep(4000); await probe("tela cheia");
await g.call("simulate_focus_loss", { ms: 4000 }); await sleep(3500); await probe("apos minimizar/restaurar (tela cheia)");
await g.call("toggle_fullscreen", {}); await sleep(4000); await probe("janela de novo");
await g.call("simulate_focus_loss", { ms: 3000 }); await sleep(3000); await probe("apos minimizar/restaurar (janela)");
fs.writeFileSync(`docs/evidence/stage3/run6/${tag}_fullscreen.json`, JSON.stringify(out, null, 1));
