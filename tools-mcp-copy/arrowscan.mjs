// Varre o clique ao longo das setas da prateleira (esq/dir) para achar a faixa X aceita e comparar com onde a seta e desenhada (~x=100 e ~x=908, y~285 em tela 1000x750).
import { connect } from "./lib.mjs"; const g = await connect(); const L = (sx, sy) => [(sx / 1000 - 0.5) * 320, (0.5 - sy / 750) * 240];
await g.loadSave(); await g.call("warp_to_entrance", { entrance: 0xB7 }); await g.sleep(8000); await g.call("warp_to_entrance", { entrance: 0xC1 }); await g.sleep(8000);
const dlg = async () => (await g.call("get_menu_state")).dialog; const res = [];
async function talk() { await g.call("teleport_near_npc", { actorId: 0x3D, distance: 70 }); await g.sleep(1200); await g.call("press_game_button", { button: "A" }); await g.sleep(2500); let d = await dlg(); for (let i = 0; i < 4 && d.choiceNum !== 2; i++) { await g.click(0, 0); await g.sleep(2000); d = await dlg(); } return d; }
async function leave() { for (let i = 0; i < 3; i++) { await g.call("click_ocarina_mouse", { x: 20, y: g.H - 20, button: "right" }); await g.sleep(1800); if (!(await dlg()).active) break; } }
for (const [side, xs] of [["esq", [60, 80, 100, 120, 140]], ["dir", [860, 880, 895, 905, 915, 925, 945]]]) for (const sx of xs) {
  const d0 = await talk(); const [x, y] = L(sx, 285); await g.move(x, y); await g.sleep(500); await g.click(x, y); await g.sleep(2200); const d1 = await dlg();
  const hit = d0.textId === 131 && d1.textId !== 131; res.push({ side, sx, hit }); console.log(side, sx, hit ? "ACEITO" : "ignorado", d1.textId); await leave(); }
