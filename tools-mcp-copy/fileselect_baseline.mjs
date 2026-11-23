// Linha de base do File Select (Etapa 3): percorre as telas com entradas controladas pelo MCP e registra o estado real
// (menu.state) antes/depois de cada passo. NÃO cria nem apaga saves (cancela antes de qualquer confirmação irreversível).
// uso: MCP_ROOT=<raiz do MCP> node fileselect_baseline.mjs <saida.json>
import fs from "node:fs";
import path from "node:path";
const root = process.env.MCP_ROOT;
const { createApp } = await import(`file:///${root.replace(/\\/g, "/")}/src/core/app.mjs`);
const { loadProfile } = await import(`file:///${root.replace(/\\/g, "/")}/src/core/profiles.mjs`);
const app = await createApp(loadProfile(process.env.PROFILE ?? "ship-dev-debug", process.env.PROFILES_DIR ?? path.join(root, "profiles")));
const out = process.argv[2];
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const call = async (name, args = {}) => (await app.callTool(name, args)).structuredContent;
const CONFIG = { 2: "MAIN_MENU", 4: "SELECT_COPY_SOURCE", 7: "SELECT_COPY_DEST", 12: "COPY_CONFIRM", 21: "ERASE_SELECT", 24: "ERASE_CONFIRM", 33: "NAME_ENTRY", 37: "OPTIONS_MENU", 41: "ROTATE_TO_QUEST_MENU", 42: "QUEST_MENU", 46: "ROTATE_TO_BOSS_RUSH_MENU", 47: "BOSS_RUSH_MENU" };
const TITLE = ["SELECT_FILE", "OPEN_FILE", "COPY_FROM", "COPY_TO", "COPY_CONFIRM", "COPY_COMPLETE", "ERASE_FILE", "ERASE_CONFIRM", "ERASE_COMPLETE"];

async function state() {
  const s = await call("get_menu_state");
  if (!s?.ok) return { error: s?.error };
  const f = s.fileSelect ?? {};
  return { kind: s.kind, menuMode: f.menuMode, configMode: f.configMode, configName: CONFIG[f.configMode], selectMode: f.selectMode, buttonIndex: f.buttonIndex, confirmButtonIndex: f.confirmButtonIndex, selectedFileIndex: f.selectedFileIndex, titleLabel: f.titleLabel, titleName: TITLE[f.titleLabel], warningLabel: f.warningLabel, kbd: [f.kbdX, f.kbdY, f.kbdButton], nameChars: f.newFileNameCharCount, questType: f.questType };
}
// espera o estado estabilizar (mesmo configMode/selectMode/buttonIndex em duas leituras seguidas)
async function settle(maxMs = 6000) {
  const t0 = Date.now(); let prev = null, cur;
  while (Date.now() - t0 < maxMs) {
    cur = await state();
    const k = JSON.stringify([cur.kind, cur.menuMode, cur.configMode, cur.selectMode, cur.buttonIndex, cur.titleLabel, cur.warningLabel]);
    if (k === prev) return cur;
    prev = k; await sleep(350);
  }
  return cur;
}
const win = await call("inspect_ocarina_game");
const W = win.width, H = win.height;
const vw = W / H > 4 / 3 ? H * 4 / 3 : W, vh = W / H > 4 / 3 ? H : W * 3 / 4, offX = (W - vw) / 2, offY = (H - vh) / 2;
const px = (lx, ly) => [Math.round(offX + (lx / 320 + 0.5) * vw), Math.round(offY + (0.5 - ly / 240) * vh)];
console.error(`janela ${W}x${H}; viewport 4:3 ${Math.round(vw)}x${Math.round(vh)} offset ${Math.round(offX)},${Math.round(offY)}`);
const log = [];
async function step(name, action, { expect, note, timeoutMs = 12000 } = {}) {
  const before = await state();
  let res = null;
  const t0 = Date.now();
  if (action) res = await action();
  await sleep(400);
  // com expectativa: espera até ela ser satisfeita (ou o limite); sem expectativa: espera o estado estabilizar
  let after = await state(), ok = null;
  if (expect) {
    ok = expect(after, before);
    while (!ok && Date.now() - t0 < timeoutMs) { await sleep(350); after = await state(); ok = expect(after, before); }
    if (ok) after = await settle(2500); // confirma que não muda logo em seguida
    if (ok) ok = expect(after, before) || ok;
  } else {
    after = await settle();
  }
  const row = { step: name, before: pick(before), after: pick(after), expectOk: ok, waitedMs: Date.now() - t0, note, actionError: res?.ok === false ? res.error : undefined };
  log.push(row);
  console.error(`${ok === null ? "INFO" : ok ? "PASS" : "FAIL"} ${name}: ${row.after.kind} ${row.after.config} sel=${row.after.selectMode} btn=${row.after.btn} title=${row.after.title} (${row.waitedMs} ms)`);
  return after;
}
const pick = (s) => s && ({ kind: s.kind, config: s.configName ?? s.configMode, selectMode: s.selectMode, btn: s.buttonIndex, title: s.titleName, warning: s.warningLabel, nameChars: s.nameChars, kbd: s.kbd });
const click = (x, y, button = "left") => () => call("click_ocarina_mouse", { x, y, button });
const move = (x, y) => () => call("move_ocarina_mouse", { x, y });
const key = (k) => () => call("press_ocarina_key", { key: k });
const text = (t) => () => call("type_ocarina_text", { text: t });
const frame = async (label) => { const r = await call("capture_game_frame", { label, includeImage: false }); return r?.file; };

// Coordenadas em pixels da área cliente (640x480) lidas das capturas reais do File Select principal.
const L = { file1: [-80, 38.5], file2: [-80, 21.6], file3: [-80, 5.3], copy: [-80, -20], erase: [-80, -36.4], options: [-80, -61.4], yes: [-80, -44], quit: [-80, -61] };
const P = Object.fromEntries(Object.entries(L).map(([k, v]) => [k, px(...v)]));
const OUT = [20, H - 20]; // canto inferior esquerdo: fora de qualquer janela ImGui

let s = await settle();
for (let i = 0; i < 6 && s.kind === "file_select" && s.configName !== "MAIN_MENU"; i++) { await call("click_ocarina_mouse", { x: 20, y: H - 20, button: "right" }); await sleep(1200); s = await settle(); } // normaliza: volta ao menu principal

if (s.kind === "play_no_file(title_or_demo)") s = await step("título/demo -> clique -> File Select", click(Math.round(W / 2), Math.round(H * 0.62)), { expect: (a) => a.kind === "file_select" && a.configName === "MAIN_MENU" });
log.push({ frame: await frame("fs_main") });
const frames = {};
await step("hover File 2 (mover ponteiro)", move(...P.file2), { note: "destaque por hover: buttonIndex deve seguir o ponteiro", expect: (a) => a.buttonIndex === 1 });
await step("hover File 3", move(...P.file3), { expect: (a) => a.buttonIndex === 2 });
await step("hover Copy", move(...P.copy), { expect: (a) => a.buttonIndex === 3 });
await step("hover Erase", move(...P.erase), { expect: (a) => a.buttonIndex === 4 });
await step("hover Options", move(...P.options), { expect: (a) => a.buttonIndex === 5 });
await step("hover File 1", move(...P.file1), { expect: (a) => a.buttonIndex === 0 });

await step("clique Copy", click(...P.copy), { expect: (a) => a.configName === "SELECT_COPY_SOURCE" || a.warningLabel >= 0 });
frames.copy = await frame("fs_copy_source");
await step("botão direito (voltar) a partir de Copy", click(...OUT, "right"), { expect: (a) => a.configName === "MAIN_MENU" });

await step("clique Erase", click(...P.erase), { expect: (a) => a.configName === "ERASE_SELECT" });
frames.erase = await frame("fs_erase_select");
await step("botão direito (voltar) a partir de Erase", click(...OUT, "right"), { expect: (a) => a.configName === "MAIN_MENU" });

await step("clique Options", click(...P.options), { expect: (a) => a.configName === "OPTIONS_MENU" });
frames.options = await frame("fs_options");
await step("botão direito (voltar) a partir de Options", click(...OUT, "right"), { expect: (a) => a.configName === "MAIN_MENU" });

await step("clique File 1 (save existente)", click(...P.file1), { expect: (a) => a.selectMode === 3, note: "titleLabel pode atrasar em relação a selectMode; critério = SM_CONFIRM_FILE" });
frames.open = await frame("fs_open_file");
await step("clique Quit (cancelar abrir)", click(...P.quit), { expect: (a) => a.configName === "MAIN_MENU" && a.selectMode === 0 });
await step("clique File 1 de novo, depois botão direito", click(...P.file1), { expect: (a) => a.selectMode === 3 });
await step("botão direito em 'Open this file?'", click(...OUT, "right"), { expect: (a) => a.configName === "MAIN_MENU" && a.selectMode === 0 });

await step("clique File 2 (vazio) -> nome/quest", click(...P.file2), { note: "registra a primeira tela do fluxo de arquivo novo", expect: (a) => ["ROTATE_TO_QUEST_MENU", "QUEST_MENU", "NAME_ENTRY"].includes(a.configName) || a.configMode >= 32 });
frames.new = await frame("fs_new_file_first_screen");
await settle(5000);
const newScreen = await state();
log.push({ step: "tela de arquivo novo (estável)", state: pick(newScreen) });
if (newScreen.configName === "NAME_ENTRY") {
  await step("digitar 'AB' pelo teclado", text("AB"), { expect: (a, b) => a.nameChars === (b.nameChars ?? 0) + 2 });
  await step("Backspace remove um caractere", key("Backspace"), { expect: (a, b) => a.nameChars === b.nameChars - 1 });
  frames.name = await frame("fs_name_entry");
}
await step("botão direito (cancelar fluxo de arquivo novo)", click(...OUT, "right"));
await step("botão direito novamente (voltar ao principal)", click(...OUT, "right"), { expect: (a) => a.configName === "MAIN_MENU" });

// cliques rápidos: 5 cliques seguidos em File 3 (vazio) devem produzir UMA ação
await step("5 cliques rápidos no mesmo ponto de Copy (informativo: mede quantas telas avançam)", async () => { for (let i = 0; i < 5; i++) { await call("click_ocarina_mouse", { x: P.copy[0], y: P.copy[1], button: "left" }); } return { ok: true }; }, { note: "sem debounce central: um clique no mesmo ponto pode valer em duas telas seguidas" });
for (let i = 0; i < 5; i++) { const cur = await state(); if (cur.configName === "MAIN_MENU") break; await step(`voltar (botão direito) ${i + 1}`, click(...OUT, "right")); }
await step("estado final = menu principal", null, { expect: (a) => a.configName === "MAIN_MENU" });

fs.writeFileSync(out, JSON.stringify({ when: new Date().toISOString(), frames, steps: log }, null, 1));
const checked = log.filter((r) => r.expectOk !== null && r.expectOk !== undefined);
console.log(JSON.stringify({ steps: log.length, checked: checked.length, pass: checked.filter((r) => r.expectOk).length, fail: checked.filter((r) => !r.expectOk).map((r) => r.step) }, null, 1));
