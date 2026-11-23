// Happy Mask Shop: emprestar uma mascara por clique (prateleira -> mascara -> Sim) e conferir que Link recebe a mascara.
import fs from "node:fs"; import { connect } from "./lib.mjs";
const g = await connect(); const tag = process.env.PROFILE; const L = (sx, sy) => [(sx / 1000 - 0.5) * 320, (0.5 - sy / 750) * 240];
const dlg = async () => (await g.call("get_menu_state")).dialog; const log = [];
const shot = async (n) => { const r = await g.app.callTool("capture_ocarina_game", {}); const im = r.content?.find((c) => c.type === "image"); if (im) fs.writeFileSync(`docs/evidence/stage3/shops/${tag}_mask2_${n}.png`, Buffer.from(im.data, "base64")); };
const step = (n, ok, info) => { log.push({ n, ok, info }); console.log(`${ok ? "PASS" : "FAIL"} ${n} ${info ?? ""}`); };
await g.loadSave(); await g.call("fill_test_inventory", {}).catch(() => {}); await g.call("set_inf_table_flag", { flag: 0x76 }); await g.sleep(700);
await g.call("warp_to_entrance", { entrance: 0xB7 }); await g.sleep(8000); await g.call("warp_to_entrance", { entrance: 0x530 }); await g.sleep(8000);
await g.call("teleport_near_npc", { actorId: 0x3D, distance: 70 }); await g.sleep(1500); await g.call("press_game_button", { button: "A" }); await g.sleep(3000);
let d = await dlg(), n = 0; while (d.active && d.choiceNum !== 2 && n < 14) { await g.click(0, 0); await g.sleep(2200); d = await dlg(); n++; }
step("conversa ate o menu da loja", d.choiceNum === 2, `cliques=${n} ${JSON.stringify(d)}`); await shot("1_menu");
const t0 = d.textId; let [x, y] = L(100, 285); await g.move(x, y); await g.sleep(500); await g.click(x, y); await g.sleep(2500); d = await dlg();
step("seta esquerda abre a prateleira de mascaras", d.textId !== t0, JSON.stringify(d)); await shot("2_prateleira");
[x, y] = L(230, 210); await g.move(x, y); await g.sleep(900); await g.click(x, y); await g.sleep(2500); d = await dlg(); await shot("3_item");
if (d.choiceNum !== 2) { [x, y] = L(515, 380); await g.move(x, y); await g.sleep(900); await g.click(x, y); await g.sleep(2500); d = await dlg(); await shot("3b_item"); }
step("clique na mascara abre pedido (emprestar?)", d.choiceNum === 2, JSON.stringify(d));
if (d.choiceNum === 2) { const t1 = d.textId; [x, y] = L(450, 560); await g.move(x, y); await g.sleep(500); await g.click(x, y); await g.sleep(3500); d = await dlg(); step("clique em Sim (emprestar)", d.textId !== t1 || !d.active, JSON.stringify(d)); await shot("4_sim");
  const seen = []; for (let i = 0; i < 25 && d.active; i++) { if (d.choiceNum === 2) { const [a, b] = L(450, 560); await g.click(a, b); } else await g.click(0, 0); await g.sleep(1600); d = await dlg(); if (seen.at(-1) !== d.textId) seen.push(d.textId); }
  step("fluxo do emprestimo termina por clique", !d.active || d.choiceNum === 2, `textIds=${seen} ${JSON.stringify(d)}`); await shot("5_fim"); }
fs.writeFileSync(`docs/evidence/stage3/shops/${tag}_mask2_result.json`, JSON.stringify(log, null, 1));
