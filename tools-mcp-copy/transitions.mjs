// Itens 9/10: animacoes e transicoes. Captura quadros em intervalos e compara hashes (quadros distintos = animacao/transicao ocorreu) durante abrir/fechar pausa e troca de pagina por clique.
import fs from "node:fs"; import crypto from "node:crypto"; import { connect } from "./lib.mjs"; const g = await connect();
const out = "docs/evidence/stage3/run6"; const res = [];
const frame = async (n) => { const r = await g.app.callTool("capture_ocarina_game", {}); const im = r.content?.find((c) => c.type === "image"); const b = Buffer.from(im.data, "base64"); fs.writeFileSync(`${out}/tr_${n}.png`, b); return crypto.createHash("md5").update(b).digest("hex").slice(0, 8); };
const kind = async () => JSON.stringify((await g.call("get_menu_state")).kind);
const seq = async (label, ms, n) => { const hs = []; for (let i = 0; i < n; i++) { hs.push(await frame(`${label}${i}`)); await g.sleep(ms); } return hs; };
const rec = (name, ok, d) => { res.push({ name, ok, d }); console.log(ok ? "PASS" : "FAIL", name, d); };
let hs = await seq("idle", 250, 3); rec("gameplay: quadros animados (idle)", new Set(hs).size > 1, hs.join(","));
await g.call("press_game_button", { button: "START" }); hs = await seq("open", 150, 5); const k1 = await kind(); rec("transicao: START abre a pausa (quadros mudam, estado)", new Set(hs).size > 2, `${hs.join(",")} ${k1}`);
const h2 = await seq("pause", 400, 3); rec("pausa: animacao do cursor/menu", new Set(h2).size > 1, h2.join(","));
await g.call("press_game_button", { button: "R" }); hs = await seq("page", 150, 4); rec("transicao: troca de pagina (R)", new Set(hs).size > 1, hs.join(","));
await g.call("press_game_button", { button: "START" }); hs = await seq("close", 200, 6); const k2 = await kind(); rec("transicao: START fecha a pausa", new Set(hs).size > 2, `${hs.join(",")} ${k2}`);
fs.writeFileSync(`${out}/inst-s7_transitions.json`, JSON.stringify(res, null, 1));
