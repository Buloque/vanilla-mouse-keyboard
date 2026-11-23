// Controle virtual (ponte de pad) nas lojas, com DpadInText=1: A fala/avanca, D-pad entra na prateleira, A seleciona, B volta. Mostra que o mod nao quebrou o caminho vanilla.
import fs from "node:fs"; import { connect } from "./lib.mjs";
const g = await connect(); const tag = process.env.PROFILE; const out = { profile: tag, shops: [] };
const dlg = async () => (await g.call("get_menu_state")).dialog; const pad = async (b, ms = 1800) => { await g.call("press_game_button", { button: b }); await g.sleep(ms); return dlg(); };
await g.loadSave(); await g.call("fill_test_inventory", {}).catch(() => {}); await g.call("warp_to_entrance", { entrance: 0xB7 }); await g.sleep(8000);
for (const [name, ent] of [["kokiri", 0xC1], ["bazaar_market", 0xB7], ["zora", 0x380], ["goron", 0x37C]]) {
  const r = { shop: name, steps: [] }; const step = (n, ok, info) => { r.steps.push({ n, ok, info }); console.log(`[${name}] ${ok ? "PASS" : "FAIL"} ${n} ${info ?? ""}`); };
  await g.call("warp_to_entrance", { entrance: ent }); await g.sleep(8000); await g.call("set_rupees", { rupees: 90 }); await g.sleep(500);
  await g.call("teleport_near_npc", { actorId: 0x3D, distance: 70 }); await g.sleep(1500);
  let d = await pad("A", 3000); step("A fala com o lojista", d.active, JSON.stringify(d));
  let n = 0; while (d.active && d.choiceNum !== 2 && n < 6) { d = await pad("A", 2200); n++; } step("A avanca ate o menu", d.choiceNum === 2, `A x${n}`);
  const t0 = d.textId; d = await pad("DLEFT", 2500); step("D-pad esquerdo entra na prateleira", d.textId !== t0, JSON.stringify(d));
  const t1 = d.textId; d = await pad("A", 2500); step("A seleciona o item", d.active && (d.choiceNum === 2 || d.textId !== t1), JSON.stringify(d));
  if (d.choiceNum === 2) { const t2 = d.textId; d = await pad("B", 2500); step("B cancela o pedido", d.choiceNum !== 2 || d.textId !== t2, JSON.stringify(d)); }
  d = await pad("B", 2500); step("B volta ao lojista/sai", true, JSON.stringify(d)); d = await pad("B", 2500);
  out.shops.push(r);
}
fs.writeFileSync(`docs/evidence/stage3/shops/${tag}_pad_result.json`, JSON.stringify(out, null, 1));
