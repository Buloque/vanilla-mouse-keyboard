// Vovo da pocao (En_Ds, mahouya): com o cogumelo trocado (ItemGetInf 0x30) ela oferece a pocao azul com escolha Sim/Nao.
import fs from "node:fs"; import { connect } from "./lib.mjs";
const g = await connect(); const tag = process.env.PROFILE; const L = (sx, sy) => [(sx / 1000 - 0.5) * 320, (0.5 - sy / 750) * 240];
const dlg = async () => (await g.call("get_menu_state")).dialog; const out = { profile: tag, steps: [] };
const shot = async (n) => { const r = await g.app.callTool("capture_ocarina_game", {}); const im = r.content?.find((c) => c.type === "image"); if (im) fs.writeFileSync(`docs/evidence/stage3/shops/${tag}_granny_${n}.png`, Buffer.from(im.data, "base64")); };
const step = (n, ok, info) => { out.steps.push({ n, ok, info }); console.log(`${ok ? "PASS" : "FAIL"} ${n} ${info ?? ""}`); };
await g.loadSave(); await g.call("fill_test_inventory", {}).catch(() => {});
await g.call("warp_to_entrance", { entrance: 0xB7 }); await g.sleep(8000);
await g.call("set_item_get_flag", { flag: 0x30 }); await g.sleep(600); await g.call("set_rupees", { rupees: 99 }); await g.sleep(600);
await g.call("warp_to_entrance", { entrance: 0x72 }); await g.sleep(8000);
let d = { active: false };
for (const dist of [70, 40, 100, 20]) { await g.call("teleport_near_npc", { actorId: 0x149, distance: dist }); await g.sleep(1500); await g.call("press_game_button", { button: "A" }); await g.sleep(3000); d = await dlg(); if (d.active) break; }
step("falar com a Vovo (A)", d.active, JSON.stringify(d)); await shot("1_falar");
let n = 0; while (d.active && d.choiceNum !== 2 && n < 8) { await g.click(0, 0); await g.sleep(2200); d = await dlg(); n++; }
step("avancar por clique ate a escolha Sim/Nao", d.choiceNum === 2, `cliques=${n} ${JSON.stringify(d)}`); await shot("2_escolha");
if (d.choiceNum === 2) {
  const t0 = d.textId; let [x, y] = L(450, 598); await g.move(x, y); await g.sleep(500); await g.click(x, y); await g.sleep(3000); d = await dlg(); step("clique em Nao/recusar", d.choiceNum !== 2 || d.textId !== t0, JSON.stringify(d)); await shot("3_nao");
  if (d.active) { for (let i = 0; i < 6 && d.active; i++) { await g.click(0, 0); await g.sleep(2000); d = await dlg(); } }
  await g.call("teleport_near_npc", { actorId: 0x149, distance: 70 }); await g.sleep(1500); await g.call("press_game_button", { button: "A" }); await g.sleep(3000); d = await dlg(); n = 0; while (d.active && d.choiceNum !== 2 && n < 8) { await g.click(0, 0); await g.sleep(2200); d = await dlg(); n++; }
  if (d.choiceNum === 2) { const t1 = d.textId; [x, y] = L(450, 560); await g.move(x, y); await g.sleep(500); await g.click(x, y); await g.sleep(3000); d = await dlg(); step("clique em Sim (comprar/aceitar)", d.textId !== t1 || d.choiceNum !== 2, JSON.stringify(d)); await shot("4_sim"); }
}
fs.writeFileSync(`docs/evidence/stage3/shops/${tag}_granny_result.json`, JSON.stringify(out, null, 1));
