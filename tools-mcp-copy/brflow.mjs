// Boss Rush: File Select -> quest Boss Rush -> START -> warp para cada sala de chefe + kill_bosses; registra cena/estado.
import fs from "node:fs"; import { connect } from "./lib.mjs"; const g = await connect();
const L = (sx, sy) => [(sx / 1000 - 0.5) * 320, (0.5 - sy / 750) * 240];
const st = async () => { const s = await g.call("get_menu_state"); const f = s.fileSelect; return { kind: s.kind, cm: f?.configMode, q: f?.questType }; };
const shot = async (n) => { const r = await g.app.callTool("capture_ocarina_game", {}); const im = r.content?.find((c) => c.type === "image"); if (im) fs.writeFileSync(`docs/evidence/stage3/run6/brf_${n}.png`, Buffer.from(im.data, "base64")); };
for (let i = 0; i < 6 && (await st()).kind !== "file_select"; i++) { await g.click(0, 0); await g.sleep(3500); }
let pos = [[-80, 3], [-80, -30]]; // tentativas de File 2
for (const [x, y] of pos) { await g.click(x, y); await g.sleep(2500); const s = await st(); console.log("file click", x, y, JSON.stringify(s)); if (s.cm === 42) break; }
for (let k = 0; k < 2; k++) { const [x, y] = L(810, 420); await g.move(x, y); await g.sleep(400); await g.click(x, y); await g.sleep(2200); }
console.log("quest", JSON.stringify(await st()));
let [x, y] = L(500, 400); await g.click(x, y); await g.sleep(3500); console.log("settings", JSON.stringify(await st()));
[x, y] = L(690, 607); await g.click(x, y); await g.sleep(9000); console.log("jogo", JSON.stringify(await st())); await shot("0_hub");
