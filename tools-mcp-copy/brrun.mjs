// Boss Rush completo pelos handlers do proprio mod: portal da camara -> sala do chefe -> chefe derrotado -> portal azul -> camara; 3 chefes crianca + adulto.
import fs from "node:fs"; import { connect } from "./lib.mjs"; const g = await connect();
const shot = async (n) => { const r = await g.app.callTool("capture_ocarina_game", {}); const im = r.content?.find((c) => c.type === "image"); if (im) fs.writeFileSync(`docs/evidence/stage3/run6/brr_${n}.png`, Buffer.from(im.data, "base64")); };
const mash = async (n) => { for (let i = 0; i < n; i++) { await g.call("press_game_button", { button: "A" }).catch(() => {}); await g.sleep(900); } };
const seq = [["gohma", -100, -170], ["dodongo", 100, -170], ["barinade", 199, 0], ["phantom", -100, -170], ["volvagia", 100, -170], ["morpha", 199, 0], ["twinrova", 100, 170], ["bongo", -100, 170], ["ganondorf", -199, 0]];
await g.call("set_god_mode", { on: 1 });
for (const [name, x, z] of seq) {
  await g.call("enter_blue_warp", { x, z }); await g.sleep(9000); await mash(6); await shot(name + "_a_room"); const k1 = (await g.call("get_menu_state")).kind;
  await g.call("simulate_boss_defeat"); await g.sleep(1500);
  await g.call("enter_blue_warp", { x: 0, z: 0 }); await g.sleep(9000); await mash(4); await shot(name + "_b_chamber"); const k2 = (await g.call("get_menu_state")).kind;
  console.log(name, "sala:", k1, "camara:", k2);
}
