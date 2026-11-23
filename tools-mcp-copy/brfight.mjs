// Boss Rush com god mode: anda, trava alvo (Z), ataca (B) em rajada, mata chefes (vida 0) e captura a cada rodada.
import fs from "node:fs"; import { connect } from "./lib.mjs"; const g = await connect(); const rounds = Number(process.argv[2] || 20);
const shot = async (n) => { const r = await g.app.callTool("capture_ocarina_game", {}); const im = r.content?.find((c) => c.type === "image"); if (im) fs.writeFileSync(`docs/evidence/stage3/run6/brfight_${n}.png`, Buffer.from(im.data, "base64")); };
await g.call("set_god_mode", { on: 1 });
for (let i = 0; i < rounds; i++) {
  await g.call("hold_virtual_stick", { x: 0, y: 75, frames: 60 });
  for (let k = 0; k < 8; k++) { await g.call("press_game_button", { button: k % 3 === 0 ? "Z" : "B" }).catch(() => {}); await g.sleep(450); }
  await g.call("kill_bosses_and_enemies").catch(() => {}); await g.call("press_game_button", { button: "A" }).catch(() => {}); await g.sleep(800);
  if (i % 2 === 1) { await shot(String(i).padStart(2, "0")); console.log(i, (await g.call("get_menu_state")).kind); }
}
