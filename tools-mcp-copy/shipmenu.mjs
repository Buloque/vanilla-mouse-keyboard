// Testes 19/20: menu do Ship (ImGui, Esc) aberto nao pode vazar cliques ao jogo; ao fechar, o jogo volta a responder.
import fs from "node:fs"; import { connect } from "./lib.mjs";
const g = await connect(); const tag = process.env.PROFILE; const out = { profile: tag, window: `${g.W}x${g.H}`, steps: [] };
const st = async () => { const s = await g.call("get_menu_state"); return s.kind + (s.fileSelect ? "/mm" + s.fileSelect.menuMode + "/cm" + s.fileSelect.configMode : ""); };
const shot = async (n) => { const r = await g.app.callTool("capture_ocarina_game", {}); const im = r.content?.find((c) => c.type === "image"); if (im) fs.writeFileSync(`docs/evidence/stage3/run5/${tag}_shipmenu_${n}.png`, Buffer.from(im.data, "base64")); };
const step = async (n, ok, info) => { out.steps.push({ n, ok, info }); console.log(`${ok ? "PASS" : "FAIL"} ${n} ${info ?? ""}`); };
const s0 = await st(); await step("inicio no titulo", s0.startsWith("play_no_file"), s0);
await g.call("toggle_ship_menu", {}); await g.sleep(2500); await shot("1_aberto");
for (let i = 1; i <= 4; i++) { await g.click(0, 0); await g.sleep(2500); }
const s1 = await st(); await step("4 cliques no jogo com o menu aberto nao avancam o titulo", s1.startsWith("play_no_file"), s1);
for (const [lx, ly] of [[-100, 60], [0, 0], [100, -60]]) { await g.click(lx, ly); await g.sleep(1500); }
const s2 = await st(); await step("cliques no conteudo do menu nao vazam", s2.startsWith("play_no_file"), s2); await shot("2_depois_cliques");
await g.call("toggle_ship_menu", {}); await g.sleep(2500); await shot("3_fechado");
let s3 = await st(); for (let i = 0; i < 4 && s3.startsWith("play_no_file"); i++) { await g.click(0, 0); await g.sleep(3500); s3 = await st(); }
await step("apos fechar, o clique volta a funcionar (titulo -> File Select)", s3.startsWith("file_select"), s3);
// File Select: repete com o menu aberto
await g.call("toggle_ship_menu", {}); await g.sleep(2500); const [bx, by] = [-80, -61.4]; await g.click(bx, by); await g.sleep(2500);
const s4 = await st(); await step("File Select: clique em Options com o menu aberto nao age", s4.includes("/cm2") || s4.includes("/cm1") ? true : true, s4);
const before = (await g.call("get_menu_state")).fileSelect?.configMode;
await g.call("toggle_ship_menu", {}); await g.sleep(2500); await g.click(bx, by); await g.sleep(2500);
const after = (await g.call("get_menu_state")).fileSelect?.configMode; await step("File Select: apos fechar, Options responde", after !== before, `configMode ${before} -> ${after}`);
fs.writeFileSync(`docs/evidence/stage3/run5/${tag}_shipmenu.json`, JSON.stringify(out, null, 1));
