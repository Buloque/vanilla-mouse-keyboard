// Compra de verdade com mouse: confere rupees (HUD) antes/depois e o dialogo. uso: buy.mjs <loja> [slotx] [sloty]
import fs from "node:fs"; import { connect } from "./lib.mjs";
const g = await connect(); const shopArg = process.argv[2] ?? "kokiri"; const tag = process.env.PROFILE;
const ENT = { kokiri: 0xC1, bazaar: 0xB7, zora: 0x380, goron: 0x37C };
const L = (sx, sy) => [(sx / 1000 - 0.5) * 320, (0.5 - sy / 750) * 240];
const shot = async (n) => { const r = await g.app.callTool("capture_ocarina_game", {}); const im = r.content?.find((c) => c.type === "image"); if (im) fs.writeFileSync(`docs/evidence/stage3/shops/${tag}_buy_${shopArg}_${n}.png`, Buffer.from(im.data, "base64")); };
const dlg = async () => (await g.call("get_menu_state")).dialog;
await g.loadSave(); await g.call("set_rupees", { rupees: 300 });
await g.call("warp_to_entrance", { entrance: 0xB7 }); await g.sleep(8000); await g.call("warp_to_entrance", { entrance: ENT[shopArg] }); await g.sleep(8000);
await g.call("set_rupees", { rupees: 300 }); await g.sleep(500);
await g.call("teleport_near_npc", { actorId: 0x3D, distance: 70 }); await g.sleep(1500); await g.call("press_game_button", { button: "A" }); await g.sleep(3000);
let d = await dlg(); for (let i = 0; i < 4 && d.choiceNum !== 2; i++) { await g.click(0, 0); await g.sleep(2200); d = await dlg(); }
await shot("0_antes");
let [x, y] = L(100, 285); await g.move(x, y); await g.sleep(400); await g.click(x, y); await g.sleep(2500);
[x, y] = L(Number(process.argv[3] ?? 230), Number(process.argv[4] ?? 210)); await g.move(x, y); await g.sleep(800); await g.click(x, y); await g.sleep(2500); d = await dlg(); console.log("pedido", JSON.stringify(d)); await shot("1_pedido");
[x, y] = L(450, 560); await g.move(x, y); await g.sleep(500); await g.click(x, y); await g.sleep(3500); d = await dlg(); console.log("apos Sim", JSON.stringify(d)); await shot("2_apos_sim");
for (let k = 0; k < 10; k++) { await g.sleep(1800); d = await dlg(); console.log("t" + k, JSON.stringify(d)); if (d.active) await g.click(0, 0); }
await shot("3_final");
