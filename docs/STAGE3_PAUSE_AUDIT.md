# STAGE3_PAUSE_AUDIT — Grupo 2: Inventário e pausa (2026-11-21)

Estado: **análise e instrumentação prontas; mouse na pausa AINDA NÃO implementado.** Nada abaixo declara equivalência com o vanilla.

## 1. Instrumentação criada (testada)
- `press_game_button` (botão virtual do controle por um quadro, build de desenvolvimento): `START` abre e fecha a pausa de forma reproduzível (`pause.state` 0 → 6 → 0). Antes a tecla injetada pelo MCP não chegava ao jogo como Start.
- `get_menu_state` já lê a pausa (`state`, `mode`, `pageIndex`, `cursorPoint/Item/Slot`, `promptChoice`) e o diálogo (`msgMode`, `choiceIndex`).
- Lançador `launch-instance.ps1` (monitor secundário) e `explore.mjs` com `pad`.

## 2. O que o código mostra (`ovl_kaleido_scope`, ~10,6 mil linhas)
| Item | Fato lido do código |
|---|---|
| Páginas | 4 (Itens, Equipamento, Mapa, Status/Quest), desenhadas num "cubo" 3D que gira; entrada por `pauseCtx->stickRelX/Y` e botões `press` |
| Estado interativo | `pauseCtx->state == 6`, `unk_1E4 == 0`, página = `pageIndex` |
| Cursor de itens | `cursorX/Y[PAUSE_ITEM]`, `cursorPoint` (= X + 6*Y), `cursorItem`, `cursorSlot`; grade 6x4; o movimento é guiado por stick/D-pad **pulando slots vazios** e saltando para "setas de página" (`cursorSpecialPos`) |
| Setas de página | `PAUSE_CURSOR_PAGE_LEFT/RIGHT` (Z/R) via `KaleidoScope_MoveCursorToSpecialPos` |
| Geometria | vértices por página (`itemVtx` etc.), 28 unidades por slot e passo 32, em coordenadas da página; a conversão para tela lógica depende da projeção e da rotação da página → **precisa de calibração medida** |
| Atribuição a C | feita por botões C (`press`), não por A; mouse esq=A/dir=B/roda não cobre isso sozinho (teclado configurável 3.4 ou controle) |
| Prompt | Save/Continue (Yes/No) com `promptChoice`; Game Over tem tela própria |

## 3. Lacunas e riscos para implementar
1. **Save de teste sem itens** (inventário vazio): precisa de método de ponte de desenvolvimento para preencher inventário/equipamento antes de medir hover/clique.
2. **Calibração**: mapear slot → posição lógica por medição (capturas + `cursorSlot`), página por página; as páginas giram, então só vale quando `mode`/rotação estão parados.
3. **Acoplamento do cursor**: o cursor original atualiza `cursorX/Y/Point/Item/Slot`, `nameDisplayTimer`, sons e "item cycling"; escrever esses campos direto pelo mouse arrisca estado inconsistente. Preferir um ponto único de "mover cursor para o slot s" que reproduza o que o ramo de stick faz.
4. **Escopo por página:** Itens → Equipamento (A equipa) → Status → Mapa (cursor próprio por andar/sala) → prompt Save/Continue → Game Over.
5. Prioridade (3.11): a pausa já é contexto `InGameMenu` com cursor visível na política de cursor; falta o hit testing dentro dela.

## 4. Plano proposto
(a) método de ponte `game.fill_inventory` (debug) → (b) calibração da página de itens (hover → `cursorSlot`) → (c) registrar elementos no `MouseMod` e mover o cursor por um ponto único → (d) clique=A, direito=B, roda=trocar página (L/R) → (e) repetir para Equipamento, Status, Mapa e prompt → (f) testes dos 23 itens para o grupo.

## 5. Implementado e medido na S2 (640x480, 2026-11-21) — página de Itens, botões e prompt de salvar
Código: `z_kaleido_scope_PAL.c` (`KaleidoScope_MouseFrame`, uma leitura de mouse por quadro), `z_kaleido_item.c` (hover), `Mouse.cpp/.h` (`Mouse_QueueButton`: botão virtual aplicado no próximo `Play_Update`).
| Teste | Resultado medido |
|---|---|
| Hover slot 8 (-16,12), 23 (80,-52), 0 (-80,44) | `cursorSlot` 8, 23, 0 — a geometria lógica = coordenadas de página (centro = -80+32c, 44-32r) |
| Clique em **Save** (15,90) | `state` 6 → 7 (prompt "Would you like to save?") = B |
| Hover Yes (-66,-27) / No (34,-27) no prompt | `promptChoice` 0 / 4 |
| Botão direito no prompt | pausa fecha (B no prompt fecha no vanilla) |
| Clique nas áreas das setas (±135,0) | `pageIndex` 0→1→0 |
| Roda (-1,-1,+1,+1,+1) | páginas 1,2,1,0,3 (circular) |
| Clique em **Return** (-16,91) | `state` 6 → 0 (START) |
Defeito de ferramenta corrigido: a roda de teste era zerada a cada quadro de render e se perdia; agora usa trava de consumo como os cliques.
Limites: o primeiro START de teste logo após fechar a pausa é perdido (reenviar); só a página de Itens tem hover — Equipamento, Status, Mapa, Game Over e a atribuição a C (botões C / teclado 3.4) continuam pendentes; clique no "Decide" envia A (sem efeito na página de itens). Sem conferência visual do cursor/sons (assistido).

## 6. Estado ao pausar (2026-11-21, noite) — Equipamento, Status, Mapa: CODIFICADO, COMPILADO, NÃO TESTADO
Código (também espelhado no mod): `z_kaleido_scope_PAL.c` (`KaleidoScope_MouseFrame` reescrito: leitura por quadro em todos os estados de pausa, `moved` só com posição anterior válida, `gKaleidoMouseClicked`, prompts Yes/No incl. game over 0xE/0x10, "Game saved" 7/4, estado 0xF, Status com unk_1E4 5/8, elementos 1100+ equipamento e 2000+ status), `z_kaleido_equipment.c`/`z_kaleido_collect.c`/`z_kaleido_map_PAL.c` (hover), `z_kaleido_item.c` (hover ignora ciclo de item e respeita PauseAnyCursor), `Mouse.cpp` (fila de botões só vale em pausa 6/7/0xE-0x10).
Build Debug OK (x64\Debug\soh.exe 03:24). A análise e a revisão vieram do workflow `wf_e4556612-b6c` (journal em `.claude\projects\...\subagents\workflows\`).
**Próximos passos:** relançar S2 (`launch-instance.ps1 -Name S2`; ao carregar, File 1 fica em (-80,38) e Yes em (-90,-44); build de teste via `cmake --build D:\Dev\ShipBuild-dev --config Debug --target soh` no PowerShell), `fill_test_inventory`, e medir: equipar item (clique = A), hover nos medalhões/músicas/skulltula, andares da masmorra, ponto do mapa-mundi, prompt Yes/No, regressão dos testes de Itens/Return/Save/roda. Conferir o nome no painel do Status (cursorItem calculado à mão) e a escala das páginas Status/Mapa (assumida igual à de Itens).

## 7. Medições na S2 (2026-11-21, 640x480, monitor secundário) — Equipamento, Status, Mapa-mundi, Yes/No
- Equipamento: hover cai nos slots 0/5/10/7 conforme (x,y) lógicos; clique equipou o Hylian Shield (visível nas costas do Link). OK.
- Status: hover no medalhão mostra "Light Medallion"; na música mostra "A to Play Melody" + notas. Nome do painel calculado à mão bateu. OK.
- Mapa-mundi: hover leva cursorPoint a 0/4/11/3 conforme os pontos. OK.
- Prompt Save: No (34,-14) -> promptChoice 4. A caixa do Yes estava deslocada (-90..-42); corrigida para -60..-12 (Yes real em x≈-36). Após rebuild: Yes 0 / No 4 alternando. OK. Yes NÃO foi clicado (preserva o save do usuário).
- Menu do Ship aberto bloqueia o mouse do jogo (prioridade correta) — o primeiro teste do Equipamento falhou por isso.
- PENDENTE: mapa de masmorra (andares/ícones; exige estar numa masmorra), Game Over (0xE/0x10), regressão completa de Itens/roda após o rebuild.

## 8. Mapa de masmorra (Deku Tree, S2, itens/andares liberados pelo usuário no Save Editor)
- Andares 3F/2F/1F/B1/B2 (px x=160, y=237/263/295/323/350) -> cursorPoint[1] = 6/7/8/9/10. OK.
- Ícones chave de chefe/bússola/mapa (px x=487) -> cursorPoint[1] = 0/1/2. OK.
- Fora de qualquer alvo o cursor não muda. OK.
- Limite: Deku Tree tem 5 andares (código aceita 8); masmorra com mais andares NÃO testada. press_game_button só envia 1 botão por quadro (sem L+R+Z), então o warp de debug precisa do usuário ou de keybind de botão único.
- Sem itens/flags da masmorra o mapa não tem alvos (primeiro teste na Deku Tree sem itens não provou nada).

## 9. Arrastar para C, Game Over e mapas (2026-11-27, S6, 640x480, entrada de teste da ponte)
- Arrastar (Itens): bomba -> C-esquerdo, estilingue -> C-baixo, ocarina -> C-direito equiparam; ícone acompanha o ponteiro; soltar fora e botão direito cancelam sem alterar os botões. OK (script `drag_items.mjs`).
- Game Over (vida zerada pela ponte): "Save?" e "Continue playing?" com hover em Yes/No (promptChoice 0/4) e clique; Continue=Yes volta ao jogo, Continue=No vai ao título. Save=Yes não foi clicado. OK (`gameover.mjs`).
- O hover só muda a escolha quando o ponteiro se move: um ponteiro parado sobre "No" ao abrir o 2º prompt mantém o destaque em "Yes" até mover.
- Mapas (regressão limitada): Dodongo's Cavern sem itens mostra só 1F e o hover não escolhe alvo inexistente; mapa-múndi de save novo só tem a área atual. Medições com vários alvos continuam as das seções 7 e 8.
