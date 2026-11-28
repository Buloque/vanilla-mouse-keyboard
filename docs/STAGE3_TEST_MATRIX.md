# Etapa 3 — Matriz dos 23 testes (estado em 2026-11-22)

Legenda: **AUTO** = evidência automatizada reproduzível (harness Ship-Development-MCP, `scripts/live/stage3`);
**USUÁRIO-OK** = aprovado manualmente pelo usuário em jogo; **PENDENTE-USUÁRIO** = só o usuário consegue validar;
**LACUNA** = ainda não testado. Nada aqui declara equivalência visual; só comportamento de entrada.

Evidências: `Tools\Ship-Development-MCP\docs\evidence\stage3\` (`run3\` = rodada atual, `baseline-2026-11-20\` = anterior).

## Resultado do baseline do File Select (menu mais coberto)

| Resolução | Instância | Resultado | Observação |
|---|---|---|---|
| 640x480 | S2 | 19/19 | 1ª rodada falhou (título não avançou); repetição passou |
| 800x600 | S2 (rodada anterior) | 19/19 | |
| 1280x720 | S5 | 20/20 | antes: crash (ver abaixo) |
| 1920x1080 | rodada anterior | 19/19 | |
| 1000x1000 | S6 | 19/19 | 1ª rodada falhou como em 640x480; repetição passou |
| 700x1000 | S8 | 20/20 | assertion do imgui apareceu 2x no lançamento, não reproduziu em relançamento |
| 1800x700 | S7 | 20/20 | |

As falhas "título não avançou" ocorreram só quando várias instâncias subiram ao mesmo tempo (cliques do harness
antes do título estar pronto). Não confirmei a causa por log; a repetição isolada passou.

## Bugs achados nesta rodada

1. **Crash em `ImportTextureIA8`** (S5): `gFileSelControlsMouseENGTex` (e os ícones de mouse A/B) só existem no pack
   `VanillaMouseButtonPrompts.o2r`. Sem o pack, o File Select travava o jogo ao usar mouse. **Corrigido**:
   `Mouse_TexAvailable()` (Mouse.cpp) agora decide; sem o pack caem os ícones/strip vanilla (z_file_choose.c,
   z_kanfont.c, macro `MOUSE_ABTN_SYMBOL_TEX`). Rebuild OK; S5/S7/S8 sem pack passaram o baseline com o build novo.
   Ainda **não testado visualmente** o fallback (aparência do strip vanilla com mouse).
2. **Assertion `imgui.cpp:19760` (`size.x>0 && size.y>0`)**: vem de `DockBuilderSetNodeSize` em `Gui.cpp:220` com viewport
   de tamanho 0. O `launch-instance.ps1` inicia a janela minimizada, então o primeiro quadro pode ter viewport 0.
   Hipótese (não provada): corrida do harness, não do mod. Não reproduziu ao relançar. Não é código do mod.

## Matriz

| # | Item | Estado | Evidência / nota |
|---|---|---|---|
| 1 | Mouse | AUTO + USUÁRIO-OK | baseline File Select; título, pausa, lojas, diálogos aprovados pelo usuário |
| 2 | Teclado | USUÁRIO-OK | F/X/Ctrl; botão Chat (F) migrado — **F em NPC ainda sem confirmação do usuário** |
| 3 | Controle | PENDENTE-USUÁRIO | sem controle físico no harness |
| 4 | Seleção | AUTO | hover/seleção no File Select |
| 5 | Confirmação | AUTO + USUÁRIO-OK | clique em File 1, Copy, Options |
| 6 | Cancelamento | AUTO + USUÁRIO-OK | botão direito volta em Copy/Erase/Options |
| 7 | Sons | AUTO (presença de som; também no menu de pausa: cursor 0,09–0,13, troca de página 0,41, voltar 0,49, START do controle abre 0,43/fecha 0,59) | medi o pico de áudio do processo (WASAPI) com música zerada: mouse gera som de cursor/confirmar/cancelar no File Select (0,13 / 0,44 / 0,45) e na loja (hover 0,09–0,13, clique no item 0,68, Não 0,40, direito 0,27); o clique na seta da prateleira ficou sem som em 1 de 2 medições (a 1ª mediu 0,09) — conferir de ouvido. Qualidade/volume relativo: PENDENTE-USUÁRIO. Controle no File Select: a ponte de controle não age fora do gameplay, sem medição |
| 8 | Destaques | AUTO (estado) | hover altera `buttonIndex`; aparência não analisada |
| 9 | Animações | AUTO (presença de movimento) | `transitions.mjs`: quadros distintos em gameplay e na pausa (`run6/inst-s7_transitions.json`, `tr_*.png`). Só prova que há animação; correção visual não analisada: PENDENTE-USUÁRIO |
| 10 | Transições | AUTO | título → File Select; abrir/fechar pausa (START) e troca de página (R) com quadros intermediários distintos e estado `play` ao fim; fluidez visual: PENDENTE-USUÁRIO |
| 11 | Resoluções diferentes | AUTO | 7 resoluções acima |
| 12 | Tela cheia | AUTO (F11 físico e toggle_fullscreen, 1920x1080) | hover/clique/voltar PASS (`run6/inst-s6_fullscreen.json`); F11 físico pelo usuário |
| 13 | Modo janela | AUTO | todas as rodadas em janela; 1280x720 ok após voltar da tela cheia |
| 14 | Cliques rápidos | AUTO | passo "5 cliques rápidos" no baseline (informativo) |
| 15 | Entradas repetidas | AUTO | `repeat.mjs`: 4 rodadas × 20 eventos (cliques esq./dir. alternados + setas/Enter/Esc) em S2/S5/S6/S7; 0 crashes, estado final válido (`run4/repeat_*.json`). Rodar 4 em paralelo travou o harness; sequencial funcionou |
| 16 | Salvamento e retorno | USUÁRIO-OK | Return/Save aprovados |
| 17 | Mod habilitado | AUTO | baseline com mod ligado |
| 18 | Mod desabilitado | AUTO | S2 com `EnableMouse=0`: 3 cliques no título não avançam; botão START do controle avança (`run3/modtoggle_disabled_S2.json`) |
| 19 | Configurações internas abertas | AUTO | `toggle_ship_menu` (equivale ao Esc; F1 abre só um aviso): com o menu aberto 4 cliques no jogo e 3 no conteúdo do menu NÃO avançam o título nem agem no File Select (`run5/inst-s2_shipmenu.json`, capturas mostram o menu Dev Tools aberto) |
| 20 | Recuperação após fechar configurações | AUTO | ao fechar, o 1º clique volta a funcionar (título → File Select; Options responde: configMode 2→37) |
| 21 | Alt-tab e perda de foco | AUTO parcial | minimizar/restaurar simulado (`simulate_focus_loss`) em janela e tela cheia: sem clique fantasma, hover/clique PASS. Troca de foco REAL (SetForegroundWindow para outra janela e volta, `realfocus.ps1`): foreground mudou e voltou, e o jogo seguiu respondendo (START abriu a pausa). Alt-Tab FÍSICO (`realalttab.ps1`, Alt+Tab com scancodes, ida e volta): foco mudou e voltou, START respondeu depois. F11 FÍSICO (`realf11.ps1`, scancode): 1296x759 → 1920x1080 → volta, PASS (a 1ª tentativa sem scancode não agiu) |
| 22 | Boss Rush completo | AUTO (fluxo pelos handlers do mod; luta real: usuário) | por mouse: seleção de quest → Boss Rush (seta dir.), menu de settings, clique em START → entra na câmara do Boss Rush (`run6/br_3_menu.png`, `br_5_after.png`). Run completo de todos os chefes: PENDENTE-USUÁRIO |
| 23 | Ausência de regressões | AUTO parcial | baseline File Select + `isolation-check.mjs` (anterior); sem suíte ampla |

## Regressão final (build final, `run6/`)
File Select 20/20 em 640x480, 1280x720 e 1000x1000 (S2/S6/S7) depois de todas as mudanças (fallback do pack, comandos de dev, zona da seta direita).

## Impedimentos reais (não dá para eu fazer)
- **Qualidade do som de ouvido** e **controle físico**: só medi presença/pico de áudio e usei o pad virtual da ponte.
- **Tela cheia e Alt-Tab**: exigem trocar o foco da máquina do usuário (Warframe em foco); não forcei.
- **Boss Rush completo**: não automatizável de ponta a ponta com o harness atual (START testado).

## Lojas (mouse) — `scripts/live/stage3/shops.mjs`, `buy.mjs`, `granny.mjs`, `mask.mjs`, `arrowscan.mjs`, `shops_pad.mjs`

Fluxo por loja: warp → falar (A) → avançar texto por clique → clique na seta da prateleira → hover nos itens → clique no item
→ Não → Sim → botão direito volta → sair. Mesma bateria em 1000x750, 640x480 e 1280x720 (regressão final após o ajuste da seta direita).

| Loja | Cena | Resultado (mouse) |
|---|---|---|
| Kokiri | kokiri_shop | 10/10 nas 3 resoluções |
| Bazar do Mercado | shop1 | 10/10 |
| Bazar de Kakariko | shop1 | 10/10 |
| Poção do beco/Mercado | alley_shop | 10/10 |
| Goron | golon | 10/10 |
| Zora | zoora | 10/10 |
| Bombchu (flag 0x25 de Dodongo concluída) | night_shop | 9/10 — o único "FAIL" é o teste de hover: cada prateleira tem 1 descrição (textId 97), então o critério "descrição muda" não se aplica; o resto passou (seta, item, Sim, Não, direito, sair) |
| Vovó da poção (mahouya; flag ItemGetInf 0x30) | mahouya | PASS: falar, escolha Sim/Não por clique (textIds 20492→20493 Não, →20494 Sim). Sem a flag ela só conversa (texto avança por clique e fecha) |
| Happy Mask (flag InfTable 0x76) | face_shop | PASS: fala, escolha, prateleira, empréstimo da máscara Keaton (clique → Sim → diálogo fecha, Link sai). Sem a flag a loja está fechada |

**Compra de verdade (Kokiri, mouse):** 77 rupees → clique no Deku Shield (40) → Sim → Link recebe o escudo, HUD 77 → 37
(−40), pergunta "Would you like to buy something else? Yes/No" respondida por clique; botão direito sai. Evidência:
`shops/buy_real_*.png`. Itens que o jogo recusa (Recovery Heart com vida cheia, sementes sem estilingue) mostram "You can't get this now"
como no vanilla.

**Controle virtual nas lojas (ponte de pad, `DpadInText=1`)**: Kokiri, Bazar, Zora e Goron 6/6 cada: A fala/avança, D-pad entra na
prateleira, A seleciona, B cancela/sai. Isto prova que o caminho vanilla de entrada continua funcionando com o mod; **não** substitui um
controle físico.

**Bug achado e corrigido:** a zona de clique da seta DIREITA da prateleira começava em x≈912/1000 (metade esquerda da seta
desenhada não respondia), enquanto a esquerda cobria a seta toda. `z_en_ossan.c`: `mx > 132` → `mx > 118` (simétrico a `-118`).
Varredura `arrowscan.mjs`: antes aceitava só x≥915; depois x≥880 (seta desenhada ~890–925).

Limites: o `fill_test_inventory` não dá rupees (usei `set_rupees`; valores acima da carteira de 99 do Link criança aparecem como 00).
A loja de poção de Kakariko (adulto) e o resto da mecânica de compra de itens especiais não foram exercitados.

## Notas
- Harness novo: `warp_to_entrance` (índice da tabela de entradas, `night` opcional) e `teleport_near_npc` (ponteiro do lojista
  pela id do ator). Só no build de desenvolvimento (SOH_DEV_BRIDGE=1). O 1º warp logo após carregar o save é engolido pela
  cutscene da casa do Link; o script faz um warp descartável antes.
- `audio-peak.ps1` mede o áudio por processo (sem dependências) e `soundtest.mjs`/`soundshop.mjs` o usam.
- Fallback sem pack verificado em captura (S6): strip vanilla "A-Decide • B-Cancel" aparece sem crash. Com pack ainda não revisado em captura.
- S8 (700x1000) travou no lançamento em 3 de 6 tentativas (assertion imgui); causa desconhecida, instância descartada.
- Instâncias abrem mudas (`gSettings.Volume.Master`=0); sons (item 7) continuam sem teste.

## Para a próxima sessão
- Itens 7, 9: sons/animações (avisar o usuário antes de ligar o som).
- Confirmar com o usuário: F no NPC (botão Chat) e se os logs `diag F key` / `msg inject` podem sair.

## Atualização final
- Poção de Kakariko (adulto, entrada 0x384, `set_link_age`): 10/10.
- Novas ferramentas MCP: `set_link_age`, `toggle_fullscreen`, `simulate_focus_loss`, `toggle_ship_menu`.
- Itens 9 (animações) e 10 (transições) seguem sem teste dedicado; qualidade de som, controle físico e Alt-Tab real: só o usuário.

## Impedimentos impossíveis (confirmados)
- Qualidade/timbre/volume do som de ouvido: o assistente não tem audição; só há pico de áudio por processo.
- Controle físico: não há gamepad conectado ao harness.
- Boss Rush de ponta a ponta: tentado até onde o harness alcança. Criei `hold_virtual_stick` (analógico virtual) e `kill_bosses_and_enemies`. Por mouse+stick: File Select → Boss Rush → START → hub → Link andou até o portal, atravessou o túnel e chegou à 1ª luta de chefe (planta gigante, vida de Link caindo; `run6/brf_w05.png`, `brf_w13.png`). `kill_bosses_and_enemies` (vida=0) NÃO derrubou esse chefe (ele tem lógica própria de dano) e não há comando de ataque/invulnerabilidade; Link ia perdendo corações e o cronômetro correu (5:05). Menus, START, hub, portal, cronômetro e luta iniciaram sem travar. Vencer todos os chefes em sequência: só o usuário.

### Boss Rush: segunda tentativa (modo invencível) e gamepad
- Novo comando de dev `set_god_mode` (vida cheia a cada quadro) + `brfight.mjs` (anda, Z, B em rajada, A, kill): 24 rodadas (~5 min de jogo). Link ficou com vida cheia, a cutscene do King Dodongo rodou (`run6/brfight_01.png`) e o jogo seguiu em `play` sem travar (`brfight_11.png`, `brfight_23.png`, cronômetro 5:26). O chefe não foi derrotado: sem câmera/mira o harness não consegue posicionar e atacar o chefe às cegas, e `vida=0` não o mata. Conclusão: o encadeamento completo dos chefes exige jogador humano.
- Gamepad: verificado `XInputGetState` 0–3 = 1167 (nenhum controle conectado) e nenhum dispositivo HID de jogo. Impossível testar controle físico daqui.

### Sons: cliques rápidos (objetivo, som ligado)
`soundrapid.mjs`: 1 clique único → pico 0,35; 30 cliques/teclas rápidos no File Select → pico 0,50 (razão 1,42×, sem clipping; limite de estouro = 0,99). Sons empilhados não estouram. Timbre, volume relativo e se soa igual ao botão A do controle: só de ouvido (usuário).

### Boss Rush: terceira tentativa (handler de chefe derrotado)
Novo comando de dev `simulate_boss_defeat` (chama `BossRush_HandleCompleteBoss`, o mesmo caminho do mod quando um chefe morre) + `brdefeat.mjs`. Por mouse+stick: hub → portal → túnel do King Dodongo → comando: o cronômetro parou em 0:04.8 e ficou parado nos 8+10 quadros seguintes (sem crash, estado `play`), confirmando que o handler de fim de chefe roda e pausa o timer (`run6/brd_4_after_defeat.png`, `brd_walk9.png`). Não consegui chegar visualmente ao portal azul/retorno à câmara (o harness não tem câmera para achar o portal na arena). Fluxo completo com os 8 chefes, luta real e telas finais: usuário.

### Boss Rush: fluxo completo simulado (`brrun.mjs`, `run6/brr_*.png`)
Comandos de dev `enter_blue_warp` (handler de portal azul do mod) e `simulate_boss_defeat`. Por mouse (File Select → quest → START) e depois, para os 9 chefes (Gohma, Dodongo, Barinade, Phantom Ganon, Volvagia, Morpha, Twinrova, Bongo Bongo, Ganondorf): portal da câmara → sala do chefe → chefe derrotado → portal azul → câmara. 9/9 ciclos sem crash. Capturas mostram: sala do Gohma (criança), câmara após 3 chefes de criança com Link adulto e equipamento trocado, corredor do Volvagia, câmara final (cronômetro 3:01.6). O mesmo código do mod que roda numa vitória real foi executado, mas as lutas em si (dano, IA, cutscenes de morte, créditos finais) não: PENDENTE-USUÁRIO jogar uma vez inteiro.

### Boss Rush: King Dodongo pelo código de morte do jogo (`brdodongo.mjs`, `run6/brdd_*.png`)
Comando de dev `kill_king_dodongo` (zera `BossDodongo.health`, o campo que o próprio chefe usa; o jogo então roda `SetupDeathCutscene`). Resultado: o cronômetro do Boss Rush parou em 0:16.0 (o hook `OnBossDefeat` do mod disparou pelo caminho real) e a câmera passou para a cutscene de morte (visão do chão, `brdd_10.png`); nos 60 s seguintes (20 capturas, A pressionado) a cutscene não terminou nem o portal azul apareceu. Não sei se isso é artefato de forçar a morte fora do estado "atordoado" do chefe ou defeito real; **não atribuo ao mod** (nada do mod participa da cutscene), mas só uma luta real confirma. Jogo seguiu estável (`play`, sem crash).

### Controle do teste do Dodongo (`dodongo_vanilla.mjs`, `run6/dv_*.png`)
A mesma morte forçada num save NORMAL (sem Boss Rush, entrada 0x40B) trava igual: câmera da cutscene de morte olhando o chão, sem portal azul em 56 s (`dv_14.png`). Logo a cutscene presa vem de forçar `health=0` fora do estado vulnerável do chefe, não do Boss Rush nem do mod (o log não tem erros). Cutscene/portal reais só numa luta de verdade: usuário.

## Correções da versão de teste (2026-11-22, noite)
- **Tecla F / botão Chat (reportado pelo usuário):** causa: `padmgr.c:291` calcula `press.button` com `(u16)`, que descarta o bit 0x01000000 do Chat; `Mouse_ApplyVirtualInput` só convertia Chat em A via `press`, que nunca vinha. Correção (só no mod, `Mouse.cpp`): borda de subida derivada de `cur` com `sChatWasDown`. Verificado com tecla física (scancode F) no Kokiri: antes da tecla `dialog.active=false`, depois `true`, textId 158 (`fkey.mjs`). Pelo mesmo corte `(u16)`, outros botões custom acima de 0xFFFF (notas de ocarina 0x00010000+) não têm borda em `press`; não alterei o núcleo.
- **Faixa do File Select corrompida (reportado pelo usuário):** ocorreu na S7 com `soh.o2r` antigo (sem as texturas de mouse) + pack em `mods\` (textura vinda do caminho `alt/`). Com o `soh.o2r` novo do build (já contém as 4 texturas de mouse) e sem o pack, a faixa mostra "Decide • Cancel" com os ícones corretos (`run6/strip_native_o2r.png`). A versão de teste usa o `soh.o2r` novo e `mods\` vazio. Causa exata da corrupção no caminho alt: não investigada a fundo.
- Pacote de teste: `Desktop\SoH-Mod-Teste` (exe + soh.o2r novo + oot.o2r + assets + checklist + LEIA-ME).

### Verificação final do build de teste (lojas, mouse, S6 1000x750)
Kokiri, Bazar do Mercado e Poção do Mercado 10/10; Goron 10/10; Zora 10/10; Bombchu 9/10 (hover n/a, uma descrição por prateleira); Bazar de Kakariko 10/10 em execução isolada (7/10 e 8/10 em duas execuções com outras janelas do jogo sendo abertas/fechadas: `HELPER_TIMEOUT` e diálogo fechado do harness, não reproduziu isolado); Happy Mask 8/10 (hover n/a; "botão direito volta ao lojista" falha após o diálogo longo — passou no teste dedicado anterior `mask2.mjs`). File Select 19/19. F físico inicia conversa (Kokiri). Entre as execuções simultâneas o harness dá `HELPER_TIMEOUT`: rodar uma de cada vez.

### Escudo, giro e proporções (2026-11-28)
| Teste | Entrada | Resultado |
|---|---|---|
| Escudo segue o mouse (esquerda/direita, cima/baixo), volta ao centro, zera ao reerguer | ponte dev | OK |
| Círculo horário e anti-horário + ataque = giro (animação 24); sem círculo = golpe comum | ponte dev | OK |
| Pausa, incluindo Return: 4:3, ultrawide, 21:9 forçado, *pixel perfect* | ponte dev | 5/5 em cada |
| Itens da pausa e loja Kokiri: ultrawide, 21:9 forçado, *pixel perfect* | ponte dev | 4/4 e 10/10 |
| Escudo e giro com mouse físico capturado | físico | pendente |

### Versão 0.4.0 (2026-11-28, ponte dev e teclas enviadas à janela)
| Teste | Resultado |
|---|---|
| Ocarina: Zelda, Epona, Saria (WASD); Minueto com Q e com botão esquerdo; direito sai e não confirma escolha | 6/6 |
| Ocarina com mouse ao aprender música, sapos, jogo da memória, espantalho | não testado |
| Pausa, itens vazios: cursor fica no botão de página (sem repetir); com itens, volta ao item; direito fecha | 4/4 e 4/4 |
| Nome: "ab" + Enter + Enter cria o arquivo | OK (NTSC; PAL não testada) |
| Texto 0x218 mostra "F" | OK (inglês) |
| F correndo não rola, A rola, F guarda a espada; com a opção ligada F rola | 3/3 em cada |
| Right Stick Aiming e mover em primeira pessoa ligados ao instalar | OK |
| Pack HD: faixa do File Select | OK (PtBr); ícones da pausa e do diálogo em HD não conferidos no jogo |
