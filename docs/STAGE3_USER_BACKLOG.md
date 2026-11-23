> **Documento histórico (pedidos do usuário e andamento, 2026-11-21).** Linhas marcadas como pendentes/ausentes podem estar superadas; o estado atual de cada item está em [`STAGE3_TEST_MATRIX.md`](STAGE3_TEST_MATRIX.md) e o que ainda depende de pessoas em [`STAGE3_USER_CHECKLIST.md`](STAGE3_USER_CHECKLIST.md).

# Backlog pedido pelo usuário (2026-11-21) — Etapa 3, a executar depois do grupo 2 (pausa)

Capturas de referência (Buttons, Ocarina Controls, Aiming/First-Person) enviadas pelo usuário na conversa.

1. **Mapeamento padrão (Buttons) ao ativar o mod** — A: teclado X, controle A, Ctrl; B: C, B; Start: controle ≡, E; L: LB, Q; R: R, RT; Z: LT, Space; C↑: Right Stick ↑, N; C↓: Right Stick ↓, 2; C←: Right Stick ←, 1; C→: Right Stick →, 3. Aplicar como padrão do jogo — **decidido pelo usuário: NÃO sobrescrever; aplicar só a quem nunca personalizou** (detectar ausência de mapeamento personalizado).
2. **Ocarina** — ao ativar o mod, ligar "Customize Ocarina Controls" com notas: A(D4)=Q, ↓(F4)=S, →(A4)=D, ←(B4)=A, ↑(D5)=W. Novo: **pitch por mouse** (arrastar para cima aumenta, para baixo diminui).
3. **Câmera em gameplay com Enable Mouse Controls** — relato: o mouse é capturado mas a câmera não se move como antes. NÃO descartar: nunca foi testado com mouse real (as amostras de log `deltaX=0` vêm de testes injetados). Investigar `Mouse_HandleThirdPerson/FirstPerson`, captura e Free Look; verificação assistida com o usuário.
4. **Primeira pessoa** — desligar todas as inversões de mira (Aiming X/Y, Shield X/Y, Z-Weapon Y) e ligar "Disable Auto-Centering in First-Person View" ao ativar o mouse.
5. **Mira/Z-target** — ao mirar, arrastar o mouse em direção ao inimigo mais próximo troca o alvo.
6. **Intros e título** — clique pula as intros; no "Press Start", clique avança.
7. **Ícones/prompts dinâmicos (último)** — ícones de mouse/teclado no lugar do controle, trocando conforme o último dispositivo usado; personalizável (texture pack); textos como "A - Decide • B - Cancel" devem fazer sentido no teclado/mouse e parecer vanilla.

## Estado (2026-11-21)
- 1 Botões padrão: FEITO e verificado em perfil novo (S2 sem `gSettings.Controllers`): A=X+Ctrl, B=C, Start=E, L=Q, R=R, Z=Espaço, C↑=N, C↓=2, C←=1, C→=3 (D-pad T/G/F/H mantido; controle já era o padrão). Código: `libultraship/.../ControllerDefaultMappings.cpp`. Só vale para perfis SEM mapeamento salvo; perfis que já rodaram o jogo guardam os padrões antigos e NÃO são migrados (decisão: não sobrescrever).
- 2 Ocarina: "Customize Ocarina Controls" ligado na primeira execução + notas Q/S/D/A/W (verificado nos mapeamentos). Pitch por arrasto (`Mouse_UpdateGameplayGestures`, bits via `Mouse_GetOcarinaPitchButtons` em `Audio_GetOcaInput`): COMPILADO, NÃO TESTADO em jogo.
- 3 Câmera: pendente (teste assistido do usuário na S4).
- 4 Primeira pessoa: FEITO e verificado no config (inversões = 0, DisableFirstPersonAutoCenterView = 1), aplicado uma vez (`gSettings.MouseMod.FirstRunDefaultsApplied`).
- 5 Troca de alvo por arrasto (80 px, ator mais próximo na direção, só inimigos/chefes): COMPILADO, NÃO TESTADO (precisa de inimigos; direção da tela e MirroredWorld a conferir).
- 6 Clique em intro/logo/Press Start: já existia (CustomLogoTitle.cpp, z_en_mag.c, z_demo.c); verificado: clique na demo/título leva ao File Select.
- 7 Ícones dinâmicos: por último.

## Teste assistido S4 (2026-11-21) — resultados do usuário e correções
- Relato: troca de alvo não funcionou; "desde o mod, não consigo mexer na câmera, só nos menus"; ocarina por teclado não funcionou com as teclas novas (funcionou após mudar keybinds); pediu indicador de pitch (linha reta com marca no meio; mais alto = pitch maior).
- Causa da câmera (item 3 CONFIRMADO): `gSettings.FreeLook.Enabled=0` salvo na S4; a câmera só recebe o mouse com Free Look ligado, e o callback de "Enable Mouse Controls" (que ligava) nunca roda porque a opção já nasce ligada. Correção: `Mouse_RegisterDefaultControls` liga Free Look (e zera inversões) uma vez (`gSettings.MouseMod.FreeLookDefaultApplied`). Pendente: confirmar na S4 (câmera mexe?).
- Ocarina por teclado: perfis que já tinham `gSettings.Controllers` salvo não recebem os padrões novos (Q/S/D/A/W). Pendente decidir migração (adicionar só se o botão de nota estiver sem mapeamento).
- Troca de alvo: sem causa confirmada; adicionados logs (`Lock-on active`, `Target switch by drag: candidates=..`). Pode ser a mesma causa da câmera (sem deltas de mouse aplicados) — reteste necessário.
- Pitch: indicador desenhado em `Interface_Draw` (z_parameter.c): linha branca em x≈299, y 92–168, marca do meio y≈129, marcador vermelho; aparece enquanto a ocarina toca com Customize Ocarina ligado (verificado em captura na S2, marcador em repouso). Movimento por arrasto: NÃO verificado (S2 sem foco real).
- Atenção: Debug Mode ligado (do usuário) desvia o título para a tela Scene Selection; na S2 foi desligado só no config dela.
- (2º reteste S4) "não consigo capturar o mouse; F2 leva ao meio da tela e pisca". Causas: (a) ocarina tocando = Player_InCsMode => contexto `cutscene` => política soltava a captura; agora msgMode==OCARINA_PLAYING + flag OCARINA_PLAYING contam como Gameplay. (b) F2 inverte a captura no libultraship mas `Mouse_UpdateCapturePolicy` desfazia no mesmo quadro; agora a diferença entre captura real e a deixada pela política vira override manual (`sManualCapture`: F2 força capturar em jogo/cutscene ou soltar até o próximo F2; menus/título/Ship UI voltam ao automático). Compilado, NÃO verificado com mouse real.
- CÂMERA (item 3) — CAUSA ENCONTRADA (contadores no log da S4, 15:09): `Mouse_UpdateAll` roda 2x por tick de lógica (242 updates vs 121 chamadas de câmera em ~6 s); a 1ª leitura de `GetMouseDelta` traz o movimento e a 2ª zera `mouseCoordRel` antes de a câmera/mira/escudo consumirem (calls=121 withDelta=0). Correção: `Mouse_UpdatePosRel` acumula as leituras do mesmo tick (`gPlayState->state.frames`). Compilado; verificar na S4 (esperado: withDelta > 0 e câmera gira). Pode também ter afetado primeira pessoa/escudo/troca de alvo.
- Observação: Hyrule Field entrado pelo debug ficou com CAM_SET_TURN_AROUND + inCs=1 (estado de cutscene); em outro teste a câmera era normal (camSetting=2).

## Estado final do dia (2026-11-21, noite)
- 3 Câmera: RESOLVIDO e confirmado pelo usuário na S4 (acumulação do delta por tick em `Mouse_UpdatePosRel`).
- 2 Ocarina: notas por teclado e pitch por arrasto com barra indicadora confirmados pelo usuário ("a ocarina funcionou"; bug da barra ao sair corrigido).
- F2: override manual de captura (`sManualCapture`) — usuário confirmou que a captura funciona.
- Pendente de teste do usuário: troca de alvo por arrasto (item 5) e primeira pessoa (C-cima, inversões desligadas). Pendente de decisão: migração dos mapeamentos de perfis antigos (ocarina Q/S/D/A/W).
- Pendente de limpeza: remover/reduzir logs de diagnóstico (`Free-look path reached`, `Mouse moved but camera did not take it`) antes de fechar a etapa; logs de nível Info nas instâncias S2/S4.
- Próximo: item 7 (ícones/prompts dinâmicos), grupos 3–7 da Etapa 3, baseline em 7 resoluções, 23 testes obrigatórios. Nada commitado desde a Etapa 1.
- 5 Troca de alvo: CONFIRMADA pelo usuário (pedras do tutorial de mira). Causa da falha anterior: busca só em ENEMY/BOSS (pedras são outra categoria) + filtro de leash curto + disparo duplo. Agora: todas as categorias com ATTENTION_ENABLED, alcance 1500, delta bruto, bloqueio de 10 ticks após trocar, e opção `gSettings.MouseMod.TargetSwitchSensitivity` (slider 10–300%, padrão 50% (escolhido pelo usuário); limiar = 80 px / sensibilidade) em Settings > Controls > Aiming/First-Person Camera.
- 1ª pessoa: CONFIRMADA pelo usuário.

## Limpeza e migração (2026-11-21, noite)
- Logs de diagnóstico removidos de `Mouse.cpp` (câmera "did not take it", "Free-look path reached", lock-on e contadores de updates); logs da troca de alvo viraram `SPDLOG_DEBUG`. Permanece o log original `Third-person camera received mouse delta` (com cooldown).
- Migração (`Mouse_MigrateOcarinaKeyDefaults`, 1x por perfil, flag `gSettings.MouseMod.OcarinaKeysMigrated`): adiciona Q/S/D/A/W só nos botões de nota da ocarina SEM nenhum mapeamento; não altera o que o usuário configurou. Verificado na S2 com perfil antigo simulado (5 mapeamentos adicionados, 16/31/32/30/17). No perfil do usuário (S4), que já tem teclas nas notas, adiciona 0.
- Itens 1–6 do backlog concluídos; falta o item 7 (ícones dinâmicos) e os grupos 3–7 da Etapa 3.

## Item 7 CONCLUÍDO (2026-11-21)
Ícones/textos por dispositivo (mouse+teclado = mouse; controle = vanilla): File Select (rodapé), pausa (símbolo A), mensagens (glifos A/B), título ("CLICK TO START"). Detalhes e nomes de assets para tradutores em STAGE3_ICONS_PLAN.md. Backlog 1–7 todo concluído e aprovado.

## Extra (2026-11-21): nome com teclado nativo
Z_file_nameset_NES.c: com o ultimo dispositivo = teclado, a grade de letras nao e desenhada (nem o destaque amarelo); ficam nome, apagar e END; digitar/Backspace/Enter ja funcionavam via Mouse_GetTypedCharacter. Mouse/controle: grade normal. Pendente: variante PAL (z_file_nameset_PAL.c) nao tem digitacao nem esse ajuste (ROM do usuario e NTSC).

Ajuste 2 (nome com teclado): (a) bug de digitacao perdida: Mouse_UpdateAll roda 2x/tick e o caractere era sobrescrito -> agora fica pendente ate ser consumido (8 chamadas); (b) em NAME_ENTRY com teclado os botoes de pad (C=B voltar, X=A, E=Start) sao zerados; so texto/Enter/Backspace valem; (c) layout compacto: 'Name?' e barra centralizados (+8) e apagar/END abaixo da barra; (d) CVar de teste gSettings.MouseMod.ForceInputDevice (0 teclado,1 mouse,2 controle,-1 auto). Verificado na S2 com dispositivo forcado.
Ajuste 3 (nome com teclado): modo compacto TRAVADO (`FileChoose_NameEntryCompact`): mexer o mouse não traz a grade de volta; só clique esquerdo do mouse ou uso do controle. "Name?"+barra no centro vertical (dy -52) e apagar/END logo abaixo (y -12..-28). Verificado na S2 com dispositivo forçado.

Ajuste 4 (nome com teclado): em modo compacto apagar/END sao clicaveis (hit boxes deslocadas; clique fora deles volta a grade). Verificado na S2 (dispositivo forcado=teclado): digitar Zelda, 2 cliques em apagar -> 3 chars, clique em END -> salva e volta ao menu. Controle (forcado=2): grade + rodape vanilla voltam; entrada de pad via harness nao funciona na tela de nome (limitacao do harness) -> teste real com controle pendente.

Ajuste 5 (nome): a grade de letras so aparece com o ultimo dispositivo = controle; mouse e teclado usam o modo compacto (sem trava/latch). Destaque (hover) nos botoes apagar/END deslocados via nameEntryVtx[40..43] + quad 4,6,7,5; sai do botao -> destaque some. Verificado na S2 (mouse).

## Grupo 4 - Conversas/escolhas (2026-11-21)
Message_MouseFrame (z_message_PAL.c, chamada em Play_Update apos Mouse_ApplyVirtualInput): hover/clique nas linhas de escolha (ids 3000+, geometria dos regs R_TEXT_CHOICE_*), clique esquerdo avanca texto/acelera digitacao, direito = B (em escolhas so vendedores, onde B cancela). Injeta BTN_A/BTN_B em input[0]. Compilado; teste em jogo pendente (S4).

## Grupo 3 - Vendedores (2026-11-21)
EnOssan_MouseUpdate (z_en_ossan.c, antes do sStateFunc): hover move cursorIndex (replica hook/texto/som), clique esq = A no item, dir = B; no balcao, clique nas bordas (x<-118 / x>132) entra na prateleira (stickAccumX). Leitura do mouse vem de Message_GetMouseSnapshot (uma leitura por quadro em Message_MouseFrame; eventos EVENT de vendedor nao avancam por clique-em-qualquer-lugar). Sim/Nao via Message_MouseFrame. Compilado; teste em jogo pendente.

## Lote 2026-11-21 (noite): feedback das lojas/titulo/pausa
- Lojas: bordas da tela tambem dentro da prateleira (volta ao balcao e entra no outro lado); clique avanca dialogos do vendedor (EnOssan_MouseUpdate nao-browse = A).
- Titulo/intros: Message_MouseFrame so le o mouse com dialogo ativo (antes consumia o clique de Mouse_GetLeftClick).
- Pausa: Z/R com destaque no hover (cursorSpecialPos); layout mouse/teclado: Decide some, Return no slot do A (Interface_PauseMouseLayout em z_parameter.c); caixas 1000/1001 ajustadas.
- Planejamento (pedido do usuario): F = interagir/falar com NPC/objetos; botoes do mouse mais para menus e ataque. Arrastar item para botoes C: desenho pronto no mapeamento (workflow wf_7a74f24d), ainda nao implementado.

## Lote 2026-11-21 (fim da noite) — CONCLUÍDO e aprovado pelo usuário
- Clique no título/intros: causa = `Mouse_UpdateAll` roda 2x por tick e apagava a borda do clique; agora fica retida até ser lida (Mouse.cpp).
- Título: 1º clique revela "Click to start", 2º abre o File Select (z_en_mag.c). Espaço (= Start) durante o logo só pula o logo; a "demo" era a cena de Link a cavalo + ciclo de atração.
- Pausa: Return/Save com hitbox dinâmica (gPauseHudRects), Z/R com resposta visual, lojas OK.
- Pendentes: arrastar item para botões C; F = interagir (mouse para menus/ataque); grupos 5, 6, 7; baseline 7 resoluções; 23 testes; commit.

## Arrastar item para botões C (implementado 2026-11-22, aguardando teste do usuário)
- Pausa > Itens, só mouse/teclado: clicar e segurar num item equipável (idade/SOLD_OUT validados), arrastar >6 px (ícone acompanha o ponteiro, desenhado por cima do HUD) e soltar sobre C-Left/Down/Right → enfileira o botão C correspondente (mesmo caminho/validação do vanilla, inclusive swap). Soltar fora ou botão direito cancela. D-pad ainda não.
- Código: Mouse_IsLeftHeld (Mouse.cpp), gPauseCRects (z_parameter.c, posições reais dos botões C), estado em KaleidoScope_MouseFrame, trava de hover em z_kaleido_item.c.

## Grupos 5–7 (implementados 2026-11-22, aguardando teste)
- G5 Boss Rush: botão "START" clicável (hover destaca; clique = A) abaixo da lista; o hover só move a seleção quando o ponteiro se mexe (BossRush.cpp). Créditos: clique não pula (decisão: sem mudança).
- G6 Visibilidade: o cursor/captura é liberado durante escolhas de diálogo em gameplay (Mouse.cpp, wantCapture=false com Mouse_IsDialogChoiceActive). Opção "Auto Mouse Visibility" já existia.
- G7 Pacote "Vanilla Mouse Button Prompts": `pack/VanillaMouseButtonPrompts.o2r` (copiar para `<app>/mods`; manifest + alt/textures/... dos 4 ícones de mouse, mesmos recursos do soh.o2r). Carregado e verificado no log da S4 ("Adding Archive"). Tradutores: pack carregado depois com os mesmos caminhos alt/textures sobrescreve. O ZAPD deste repo não suporta `botr --customAssetsPath`, por isso o pack foi montado copiando os recursos já convertidos do soh.o2r.

## F = interagir + botões do mouse em gameplay (implementado 2026-11-22, aguardando teste)
- Teclado: F passa a ser A (falar com NPC, abrir, ler); o direcional-esquerdo que usava F foi para V. Padrão novo em `ControllerDefaultMappings.cpp`; perfis antigos migram uma vez (`gSettings.MouseMod.InteractKeyMigrated`, Mouse.cpp). X/Ctrl continuam como A.
- Mouse em gameplay (capturado, sem pausa/diálogo/ocarina): botão esquerdo = B (ataque), direito = R (defender; voltar nos menus continua igual); menus/diálogos mantêm o tratamento próprio. Desligar: `gSettings.MouseMod.GameplayButtons = 0`.

## Atualização 2026-11-22 (Chat, botão direito, fallback do pack, harness)
- **Chat**: nova opção na aba Buttons (após A), padrão F; migração `InteractKeyMigrated3`; A volta a ser só X/Ctrl. Sem confirmação do usuário em NPC ainda.
- **Botão direito** em gameplay = defender (R); em menus continua "voltar".
- **Crash corrigido**: sem o pack de ícones o File Select caía em `ImportTextureIA8`. `Mouse_TexAvailable()` agora cai para os ícones vanilla.
- **Harness (dev)**: `warp_to_entrance`, `teleport_near_npc`, `scripts/live/stage3/{shops,repeat,soundtest,soundshop,audio-peak}`; instâncias abrem mudas.
- Ver `STAGE3_TEST_MATRIX.md` e `STAGE3_USER_CHECKLIST.md`.
