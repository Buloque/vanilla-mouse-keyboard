// Boss Rush: luta real do King Dodongo com morte pelo codigo do jogo (vida propria zerada) -> cutscene -> portal azul real -> camara.
import fs from "node:fs"; import { connect } from "./lib.mjs"; const g = await connect();
const shot = async (n) => { const r = await g.app.callTool("capture_ocarina_game", {}); const im = r.content?.find((c) => c.type === "image"); if (im) fs.writeFileSync(`docs/evidence/stage3/run6/brdd_${n}.png`, Buffer.from(im.data, "base64")); };
await g.call("set_god_mode", { on: 1 });
await g.call("hold_virtual_stick", { x: 0, y: 70, frames: 100 }); await g.sleep(12000);
for (let i = 0; i < 6; i++) { await g.call("press_game_button", { button: "A" }).catch(() => {}); await g.sleep(1500); } await shot("0_arena");
await g.call("kill_king_dodongo"); console.log("kill enviado");
for (let i = 1; i <= 20; i++) { await g.sleep(3000); await g.call("press_game_button", { button: "A" }).catch(() => {}); if (i % 2 === 0) { await shot(String(i).padStart(2, "0")); console.log(i, (await g.call("get_menu_state")).kind); } }
