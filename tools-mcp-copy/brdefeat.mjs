// Boss Rush sem lutar: entra no 1o portal, dispara o handler de 'chefe derrotado' do proprio mod e captura a sequencia.
import fs from "node:fs"; import { connect } from "./lib.mjs"; const g = await connect();
const shot = async (n) => { const r = await g.app.callTool("capture_ocarina_game", {}); const im = r.content?.find((c) => c.type === "image"); if (im) fs.writeFileSync(`docs/evidence/stage3/run6/brd_${n}.png`, Buffer.from(im.data, "base64")); };
await g.call("hold_virtual_stick", { x: 0, y: 70, frames: 120 }); await g.sleep(14000); await shot("0_boss_scene");
await g.call("set_god_mode", { on: 1 });
await g.call("simulate_boss_defeat"); for (let i = 1; i <= 8; i++) { await g.sleep(4000); await g.call("press_game_button", { button: "A" }).catch(() => {}); await shot(i + "_after_defeat"); console.log(i, (await g.call("get_menu_state")).kind); }
