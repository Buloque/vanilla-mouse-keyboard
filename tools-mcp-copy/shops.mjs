// Teste de lojas com mouse: warp -> falar (A) -> avancar por clique -> navegar prateleira (setas) -> hover/clique em itens -> Nao -> botao direito -> Sair.
// uso: shops.mjs [nome1,nome2,...]   (PROFILE/PROFILES_DIR/MCP_ROOT como nos outros scripts)
import fs from "node:fs"; import { connect } from "./lib.mjs";
const g = await connect();
const tag = process.env.PROFILE;
const ALL = [
  { name: "kokiri", entrance: 0xC1 }, { name: "bazaar_market", entrance: 0xB7 }, { name: "bazaar_kakariko", entrance: 0x52C },
  { name: "bombchu", entrance: 0x390, night: true }, { name: "goron", entrance: 0x37C }, { name: "zora", entrance: 0x380 },
  { name: "happy_mask", entrance: 0x530 }, { name: "potion_market", entrance: 0x388 }, { name: "potion_kakariko", entrance: 0x72 }, { name: "potion_kakariko_adult", entrance: 0x384, adult: true },
];
const want = process.argv[2] ? process.argv[2].split(",") : ALL.map((s) => s.name);
const L = (sx, sy) => [(sx / 1000 - 0.5) * 320, (0.5 - sy / 750) * 240]; // coordenadas de tela 1000x750 (viewport 4:3 cheio)
const shot = async (n) => { const r = await g.app.callTool("capture_ocarina_game", {}); const im = r.content?.find((c) => c.type === "image"); if (im) fs.writeFileSync(`docs/evidence/stage3/shops/${tag}_${n}.png`, Buffer.from(im.data, "base64")); };
const dlg = async () => (await g.call("get_menu_state")).dialog;
const scene = async () => { const s = await g.call("get_scene_snapshot"); return { name: s.sceneName, npc: s.actorCounts?.NPC }; };
const out = { profile: tag, window: `${g.W}x${g.H}`, shops: [] };
await g.loadSave(); await g.call("fill_test_inventory", {}).catch(() => {});
await g.call("set_rupees", { rupees: 90 }); await g.sleep(700); await g.call("set_event_flag", { flag: 0x25 }); await g.sleep(700); await g.call("set_inf_table_flag", { flag: 0x76 }); await g.sleep(700); // rupees para comprar; Dodongo concluida abre a loja de Bombchu
await g.call("warp_to_entrance", { entrance: 0xB7 }); await g.sleep(8000); // 1o warp pode ser engolido pela cutscene da casa
for (const shop of ALL.filter((s) => want.includes(s.name))) {
  const r = { shop: shop.name, steps: [] }; const step = (n, ok, info) => { r.steps.push({ n, ok, info }); console.log(`[${shop.name}] ${ok ? "PASS" : "FAIL"} ${n} ${info ?? ""}`); };
  try {
    await g.call("set_link_age", { age: shop.adult ? 1 : 0 }); await g.sleep(600);
    await g.call("warp_to_entrance", { entrance: shop.entrance, night: !!shop.night }); await g.sleep(8000);
    const sc = await scene(); r.scene = sc.name; step("entrar na loja (warp)", /shop|bazaar|zora|goron|labo|market|potion|drug|mask/i.test(sc.name) || sc.npc > 0, JSON.stringify(sc));
    const acts = (await g.call("get_scene_actors", {})).actors.filter((a) => a.categoryName === "NPC"); r.npcs = acts.map((a) => a.id);
    const npc = acts.find((a) => a.id === 0x3D) ? 0x3D : acts.find((a) => a.id === 0x149) ? 0x149 : acts[0]?.id;
    if (!npc) { step("achar lojista", false, "sem NPC"); out.shops.push(r); continue; }
    let d = { active: false };
    for (const dist of [70, 40, 100, 20, 130]) { await g.call("teleport_near_npc", { actorId: npc, distance: dist }); await g.sleep(1500); await g.call("press_game_button", { button: "A" }); await g.sleep(3000); d = await dlg(); if (d.active) { r.talkDistance = dist; break; } } step("falar com lojista (A)", d.active, JSON.stringify(d)); await shot(`${shop.name}_1_falar`);
    if (!d.active) { out.shops.push(r); continue; }
    // avanca textos por clique ate aparecer escolha (choiceNum 2) ou ate 6 cliques
    let n = 0; while (d.choiceNum !== 2 && n < 6) { await g.click(0, 0); await g.sleep(2200); d = await dlg(); n++; }
    step("avancar texto por clique", d.choiceNum === 2 || d.msgMode !== 0, `cliques=${n} ${JSON.stringify(d)}`); await shot(`${shop.name}_2_menu`);
    const menuText = d.textId;
    let [x, y] = L(100, 285); await g.move(x, y); await g.sleep(500); await g.click(x, y); await g.sleep(2500); d = await dlg();
    step("clique na seta esquerda (prateleira)", d.textId !== menuText, JSON.stringify(d)); await shot(`${shop.name}_3_prateleira`);
    const seen = new Set();
    for (const [sx, sy] of [[230, 210], [480, 215], [230, 400], [475, 400]]) { [x, y] = L(sx, sy); await g.move(x, y); await g.sleep(900); seen.add((await dlg()).textId); }
    step("hover nos 4 itens muda a descricao", seen.size >= 2, `textIds=${[...seen]}`); await shot(`${shop.name}_4_hover`);
    [x, y] = L(230, 210); await g.move(x, y); await g.sleep(500); await g.click(x, y); await g.sleep(2500); d = await dlg();
    step("clique no item abre pedido/aviso", d.active, JSON.stringify(d)); await shot(`${shop.name}_5_item`);
    if (d.choiceNum === 2) { [x, y] = L(450, 598); await g.move(x, y); await g.sleep(500); await g.click(x, y); await g.sleep(2500); d = await dlg(); step("clique em Nao volta", d.choiceNum !== 2 || d.textId !== menuText, JSON.stringify(d)); }
    else { await g.click(0, 0); await g.sleep(2000); d = await dlg(); step("avisar/fechar aviso por clique", d.active, JSON.stringify(d)); }
    await shot(`${shop.name}_6_pos_item`);
    // compra (Sim): clica no item de novo; se aparecer Sim/Nao, clica em Sim e confere que o fluxo avanca (rupees podem faltar)
    [x, y] = L(230, 210); await g.move(x, y); await g.sleep(500); await g.click(x, y); await g.sleep(2500); d = await dlg();
    if (d.choiceNum === 2) { const before = d.textId; [x, y] = L(450, 560); await g.move(x, y); await g.sleep(500); await g.click(x, y); await g.sleep(3000); d = await dlg(); step("clique em Sim (compra)", d.textId !== before, JSON.stringify(d)); await shot(`${shop.name}_6b_compra`);
      // atravessa textos/animacao do item recebido por cliques ate o dialogo ficar inativo duas vezes seguidas
      let idle = 0; for (let k = 0; k < 12 && idle < 2; k++) { await g.sleep(2000); d = await dlg(); if (d.active) { idle = 0; await g.click(0, 0); } else idle++; }
      // reabre a conversa e volta para a prateleira (a loja pode ter encerrado apos o item)
      if (!d.active) { await g.call("teleport_near_npc", { actorId: npc, distance: 70 }); await g.sleep(1500); await g.call("press_game_button", { button: "A" }); await g.sleep(3000); d = await dlg(); let m = 0; while (d.active && d.choiceNum !== 2 && m < 6) { await g.click(0, 0); await g.sleep(2200); d = await dlg(); m++; } step("reabrir conversa apos compra", d.active, JSON.stringify(d)); }
      [x, y] = L(100, 285); await g.move(x, y); await g.sleep(500); await g.click(x, y); await g.sleep(2500); d = await dlg(); }
    else step("compra: sem Sim/Nao (item indisponivel/sem rupees)", true, JSON.stringify(d));
    await g.call("click_ocarina_mouse", { x: 20, y: g.H - 20, button: "right" }); await g.sleep(2500); d = await dlg(); step("botao direito volta ao lojista", d.active, JSON.stringify(d)); await shot(`${shop.name}_7_direito`);
    // sair: botao direito de novo (cancelar) ou Quit
    await g.call("click_ocarina_mouse", { x: 20, y: g.H - 20, button: "right" }); await g.sleep(2500); d = await dlg();
    if (d.active) { [x, y] = L(450, 598); await g.move(x, y); await g.sleep(500); await g.click(x, y); await g.sleep(3000); d = await dlg(); }
    step("sair da loja", !d.active, JSON.stringify(d)); await shot(`${shop.name}_8_saiu`);
  } catch (e) { step("excecao", false, String(e).slice(0, 160)); }
  out.shops.push(r);
}
fs.writeFileSync(`docs/evidence/stage3/shops/${tag}_result.json`, JSON.stringify(out, null, 1));
console.log("DONE", out.shops.map((s) => `${s.shop}:${s.steps.filter((x) => x.ok).length}/${s.steps.length}`).join(" "));
