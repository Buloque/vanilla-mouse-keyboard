// Controle: mesma morte forcada do Dodongo num save NORMAL (sem Boss Rush), para ver se a cutscene tambem trava (artefato do forcar) ou nao.
import fs from "node:fs"; import { connect } from "./lib.mjs"; const g = await connect();
const shot = async (n) => { const r = await g.app.callTool("capture_ocarina_game", {}); const im = r.content?.find((c) => c.type === "image"); if (im) fs.writeFileSync(`docs/evidence/stage3/run6/dv_${n}.png`, Buffer.from(im.data, "base64")); };
console.log("load", await g.loadSave());
await g.call("warp_to_entrance", { entrance: 0x00DB }).catch(() => {}); await g.sleep(8000);
await g.call("warp_to_entrance", { entrance: 0x40B }); await g.sleep(10000);
await g.call("set_god_mode", { on: 1 }); for (let i = 0; i < 6; i++) { await g.call("press_game_button", { button: "A" }).catch(() => {}); await g.sleep(1500); } await shot("0");
await g.call("kill_king_dodongo");
for (let i = 1; i <= 14; i++) { await g.sleep(4000); await g.call("press_game_button", { button: "A" }).catch(() => {}); if (i % 2 === 0) { await shot(String(i).padStart(2, "0")); console.log(i, (await g.call("get_menu_state")).kind); } }
