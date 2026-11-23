// Happy Mask Shop (aberta pela flag InfTable 0x76): conversa, escolha Sim/Nao e emprestimo da mascara por clique.
import fs from "node:fs"; import { connect } from "./lib.mjs";
const g = await connect(); const tag = process.env.PROFILE; const L = (sx, sy) => [(sx / 1000 - 0.5) * 320, (0.5 - sy / 750) * 240];
const dlg = async () => (await g.call("get_menu_state")).dialog;
const shot = async (n) => { const r = await g.app.callTool("capture_ocarina_game", {}); const im = r.content?.find((c) => c.type === "image"); if (im) fs.writeFileSync(`docs/evidence/stage3/shops/${tag}_mask_${n}.png`, Buffer.from(im.data, "base64")); };
const log = []; const step = (n, ok, info) => { log.push({ n, ok, info }); console.log(`${ok ? "PASS" : "FAIL"} ${n} ${info ?? ""}`); };
await g.loadSave(); await g.call("fill_test_inventory", {}).catch(() => {}); await g.call("set_rupees", { rupees: 90 }); await g.sleep(700); await g.call("set_inf_table_flag", { flag: 0x76 }); await g.sleep(700);
await g.call("warp_to_entrance", { entrance: 0xB7 }); await g.sleep(8000); await g.call("warp_to_entrance", { entrance: 0x530 }); await g.sleep(8000);
const npcs = (await g.call("get_scene_actors", {})).actors.filter((a) => a.categoryName === "NPC").map((a) => a.id); console.log("NPCs", npcs);
const id = npcs.includes(0x3D) ? 0x3D : npcs[0];
await g.call("teleport_near_npc", { actorId: id, distance: 70 }); await g.sleep(1500); await g.call("press_game_button", { button: "A" }); await g.sleep(3000);
let d = await dlg(); step("falar (A)", d.active, JSON.stringify(d)); await shot("1_falar");
let n = 0; const seen = []; while (d.active && d.choiceNum !== 2 && n < 12) { await g.click(0, 0); await g.sleep(2200); d = await dlg(); seen.push(d.textId); n++; }
step("avancar textos por clique ate a escolha", d.choiceNum === 2, `cliques=${n} textIds=${seen}`); await shot("2_escolha");
if (d.choiceNum === 2) { const t0 = d.textId; const [x, y] = L(450, 560); await g.move(x, y); await g.sleep(500); await g.click(x, y); await g.sleep(3500); d = await dlg(); step("clique na 1a opcao (Sim)", d.textId !== t0 || d.choiceNum !== 2, JSON.stringify(d)); await shot("3_sim");
  for (let i = 0; i < 8 && d.active; i++) { if (d.choiceNum === 2) { const [x2, y2] = L(450, 560); await g.click(x2, y2); } else await g.click(0, 0); await g.sleep(2200); d = await dlg(); }
  step("fluxo termina por clique (dialogo fecha)", !d.active, JSON.stringify(d)); await shot("4_fim"); }
fs.writeFileSync(`docs/evidence/stage3/shops/${tag}_mask_result.json`, JSON.stringify(log, null, 1));
