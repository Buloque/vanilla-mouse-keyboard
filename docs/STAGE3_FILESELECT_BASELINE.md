# STAGE3 — File Select: linha de base medida (mod como está), 2026-11-20

Instrumento: `Tools/Ship-Development-MCP/scripts/live/stage3/fileselect_baseline.mjs` (entradas pelo MCP, leitura de `menu.state`, sem inferir por imagem) rodado em **7 instâncias isoladas em paralelo**, uma por resolução (`provision-instances.ps1`, `set-window-size.ps1`, perfis por PID). Evidências: `Tools/Ship-Development-MCP/docs/evidence/stage3/` (JSON por resolução, capturas, logs).
Coordenadas dos cliques: calculadas em **espaço lógico 320x240** e convertidas para pixels pelo tamanho real da janela (viewport 4:3 centrado), nunca fixas em pixels.

## Resultado (19 checagens por resolução)
| Resolução (cliente) | Viewport 4:3 usado | Resultado |
|---|---|---|
| 640x480 | 640x480 | **19/19 PASS** |
| 800x600 | 800x600 | **19/19 PASS** |
| 1280x720 (16:9) | 960x720, offset 160 | **19/19 PASS** |
| 1920x1080 | ≈1415x1061, offset 253 | **19/19 PASS** |
| 1000x1000 (1:1) | 1000x750, offset-Y 125 | **19/19 PASS** |
| 700x1000 (retrato) | 700x525, offset-Y 238 | **19/19 PASS** |
| 1800x700 (ultrawide) | 933x700, offset 433 | **19/19 PASS** |

Verificado em todas: hover acompanha o ponteiro nos 6 botões (`buttonIndex` 0..5); clique entra em Copy, Erase e Options; botão direito volta de cada um ao menu principal; clique no File 1 (save existente) leva a `SM_CONFIRM_FILE` e Quit/botão direito cancela; clique num slot vazio abre o **menu de quest**; botão direito sai do fluxo.

## Achados
1. **Sem trava anti-clique-duplicado (item 3.3 do plano).** Cinco cliques rápidos no mesmo ponto de Copy avançaram **1 ou 2 telas**, variando por execução/carga (`SELECT_COPY_SOURCE` em 3 resoluções, `SELECT_COPY_DEST` em 4; foram necessários 1 a 3 botões direitos para voltar). O mesmo ponto vale em duas telas seguidas e nada impede o segundo clique durante a transição. **Lacuna real, a corrigir na camada central.**
2. **Ponte de entrada de teste era global** (nome fixo de memória compartilhada): com várias instâncias, todas leriam os mesmos cliques. **Corrigido nesta sessão** (mapeamento por PID no jogo e no helper); isolamento comprovado (clique em uma instância, as outras seguiram no título). Só afeta a build de teste (Debug).
3. **A janela do jogo muda de tamanho entre execuções** (640x480 ↔ 1920x1025 por configuração salva/usuário); qualquer teste com pixel fixo quebra. Os testes agora são independentes de resolução, e o mod também precisa ser (confirmado nas 7 resoluções acima).
4. **Mapeamento 4:3**: o mod usa viewport 4:3 centrado; funciona nas proporções testadas (1:1, retrato, ultrawide). Não foi testado com HUD "Match window" ou traduções.

## Ainda NÃO medido neste grupo (próximos passos antes de dar o File Select por validado)
- Entrada de nome (digitar, Backspace, END, cancelar) e criação de save — fluxo completo; copiar e apagar com confirmação (nas instâncias isoladas, saves próprios).
- Opções: efeitos dos 4 modos de áudio, som e destaque (som não é mensurável pelo MCP: só log).
- Menu de quest completo (Normal/MQ/Boss Rush/Randomizer), Boss Rush e Randomizer (item 3.9, lista de opções).
- Teclado (navegação além de digitar), controle, roda do mouse no File Select.
- Mod habilitado × desabilitado (CVar) e comparação visual com vanilla; configurações do Ship abertas (3.11), alt-tab/foco, tela cheia.

## Medições adicionais (2026-11-20, instância S1, 640x480, mod como está)
Método: `scripts/live/stage3/explore.mjs` (coordenadas lógicas 320x240) + `get_menu_state` + capturas em `exports/inst-s1/`.
| Tela | Entrada | Resultado medido |
|---|---|---|
| Título/demo → File Select | clique em (0,-29) | `file_select`, MAIN |
| Slot vazio | clique File 2 | `configMode 42` (QUEST_MENU), texto "Please select a quest." (captura) |
| Quest, seta direita (x=+100) | 4 cliques | `questType[1]`: 0→2→3→0→2 (anel de 3 opções nesta save; MQ não aparece sem save que o libere) |
| Quest, seta esquerda (x=-100) | 1 clique a partir de 0 | permaneceu 0 (a verificar: esperado era voltar ao fim do anel) |
| Quest, logo central | clique (0,0) em Normal | `NAME_ENTRY`, `nameChars=0`, cursor do teclado em (6,2) |
| Nome | `type "AB"` | `nameChars` 0→2 |
| Nome | Backspace | 2→1; `type "C"` →2 |
| Nome | botão direito | 2→1→0 (B apaga caractere, como no vanilla) |
Pendente nesta rodada: Boss Rush/Randomizer (escolher e documentar opções), END + criação do save, Copy/Erase completos, Options (áudio), roda, mod ligado×desligado, Ship UI aberto, alt-tab/tela cheia/controle (assistidos).
Achado a investigar: seta esquerda no início do anel não mudou o tipo de quest.

### Rodada 2 (S1, 640x480)
- **Seta esquerda corrigida na medição:** a primeira leitura "sem mudança" foi clique durante a animação; repetida, o anel é 0→3→2 (esquerda) e 0→2→3 (direita); `questType[1]`: 2 = tela intermediária, **3 = Boss Rush (cfg 47)**; clique no logo central abre a tela da opção.
- **Boss Rush (cfg 47), primeira página** (captura `exports/inst-s1/no_scene_boss_rush_first_*.png`): BOSSES All, HEARTS 10, AMMO Limited, HEAL Before Ganondorf, HYPER BOSSES No, MAGIC Single, seta ▼ indicando mais linhas. A lista completa ainda NÃO foi percorrida.
- **Hover** muda o destaque da linha (BOSSES destacada ao mover o ponteiro): PASS.
- **Roda (MCP `scroll_ocarina_mouse`, -3, -5, +10):** os valores NÃO mudaram (requisito de "roda não altera valores" atendido), mas a lista também NÃO rolou. Lacuna: roda não rola a lista neste teste (pode ser limitação de entrega do scroll pelo MCP sem foco; a confirmar com leitura do estado/código antes de classificar como defeito do mod).
- Nova pendência: percorrer as demais páginas do Boss Rush (clique na seta ▼ em lx≈-16, ly≈-66) e documentar todas as opções.

### Boss Rush — lista completa de opções (lida de `BossRush.cpp:107-180`, confirmada por captura nas 6 primeiras)
| # | Opção | Valores |
|---|---|---|
| 0 | BOSSES | All, Child, Adult, Ganondorf & Ganon |
| 1 | HEARTS | 10, 15, 20, 3, 5, 7 |
| 2 | AMMO | Limited, Full, Maxed |
| 3 | HEAL | Before Ganondorf, Every Boss, Never |
| 4 | HYPER BOSSES | No, Yes |
| 5 | MAGIC | Single, Double |
| 6 | BIG. SWORD | No, Yes |
| 7 | BOTTLE | No, Empty, Fairy, Red/Green/Blue Potion |
| 8 | LONGSHOT | No, Yes |
| 9 | HOVER BOOTS | No, Yes |
| 10 | BUNNY HOOD | No, Yes |
| 11 | TIMER | Yes, No |
Comportamento do mod no código (`FileChoose_UpdateBossRushMenu`): linha sob o ponteiro vira a selecionada; clique em x≥-5 altera o valor (x<5 anterior, senão próximo, com wrap); botão direito = B (volta ao quest); A/Start carrega o jogo; 5 linhas visíveis; seleção passa do fim para o início (wrap).
**Roda:** `mouseWheel` só move o índice/offset da lista; nunca altera valores (requisito 3.9 atendido por construção). Setas ▼/▲ são cliques que injetam `mouseWheel=∓1`: medido, cada clique em ▼ avança UMA linha (HEARTS após 1 clique, HEAL após 3).
**Lacuna de arquitetura (3.3):** hit boxes fixas em coordenadas lógicas literais (`-120..125`, `-70..60`, setas `-30..-10`), sem lista de elementos central; a roda via MCP não moveu a seleção neste teste (entrega do scroll a verificar).

### Rodada 3 — DEFEITO MEDIDO: seleção de slot em Copy e Erase (S2/S3, 640x480)
Varredura de hover (x=-80, `buttonIndex` lido por `menu.state`) nas telas "Copy which file?" e Erase:
| y lógico | -5 | -22.5 | -39.2 | -55 | -72 |
|---|---|---|---|---|---|
| desenho (captura) | (acima do File 1) | **File 1** | File 2 | File 3 | Quit |
| `buttonIndex` medido | 0 (File 1) | **1 (File 2)** | 2 (File 3) | 3 (Quit) | 3 |
Captura `exports/inst-s2/no_scene_hover_visual_file1_*.png`: com o ponteiro sobre o File 1 desenhado, o destaque aparece no **File 2** ("This is an empty file."). Mesmo deslocamento (~1 linha, ≈17 unidades lógicas) em Erase. Consequência: clicar no slot desenhado seleciona o vizinho de baixo; o File 1 só é alcançável clicando acima do desenho; o Quit fica com meia-área. Isso explica o relato "Erase sem funcionar" (CHANGELOG 006). Causa provável: hit boxes fixas dessas telas usam as posições do menu principal, sem considerar o deslocamento dos botões nessas telas (exatamente a lacuna 3.3). Fluxo Copy/Erase completo (destino + confirmação) **não pôde ser concluído** por mouse nesta linha de base por causa disso; deve ser reexecutado após a correção.
Layout medido (lógico, 320x240): Main: File1 38.5, File2 21.6, File3 5.3, Copy -20, Erase -36.4, Options -61.4; Copy/Erase: File1 -22.5, File2 -39.2, File3 -55, Quit -72 (desenhado).
## Ainda NÃO medido
Randomizer; END + criação do save; Copy/Erase com destino/confirmação; efeito do áudio em Options; mod ligado × desligado; Ship UI aberto/recuperação; alt-tab/tela cheia/controle físico (assistidos); roda via entrega real (scroll do MCP não moveu a seleção).

### RETRATAÇÃO da Rodada 3 (2026-11-20) — o "deslocamento" em Copy/Erase NÃO existe
Erro de medição meu: converti mal pixel→lógico (File 1 desenhado em y_px≈262 vale y_lógico≈-11, não -22,5). `menu.state` agora expõe `buttonYOffsets` reais: `[-48,-48,-48,-24,-24,0]` (= `sChooseFileYOffsets` do código), e as caixas de clique (`top = offset + 0x2C - 16i` → File 1 em [-20,-4], File 2 [-36,-20], File 3 [-52,-36], Quit [-68,-52]) coincidem com o desenho. A varredura de hover (btn 0 em y=-5, 1 em -22,5, 2 em -39,2, 3 em -55) estava **correta** com esse layout. Conclusão: hit test de Copy/Erase = desenho; nada a corrigir. A hipótese sobre "Erase sem funcionar" (CHANGELOG 006) fica **não confirmada**. Layout lógico correto de Copy/Erase: File1 -11, File2 -27.5, File3 -44, Quit -60.

### Rodada 4 — fluxos completos com efeito em disco (S2, saves isolados em `D:\Dev\ShipTestRun-S2\Save`, 640x480, mod como está)
| Fluxo | Passos (clique esquerdo, coordenadas lógicas) | Resultado medido |
|---|---|---|
| **Copy** | Copy (-80,-20) → File 1 (-80,-11) → COPY_DST → File 2 (-80,-27.5) → COPY_CONFIRM ("Are you sure?") → Yes (-80,-44) | volta a MAIN; **`file2.sav` criado** (disco) |
| **Erase** | Erase (-80,-36.4) → ERASE_SEL → File 2 (-80,-27.5) → ERASE_CONFIRM → Yes (-80,-44) | volta a MAIN; **`file2.sav` removido** (disco) |
| **Novo arquivo** | File 3 vazio (-80,5.3) → quest → logo (0,0) → NAME_ENTRY → `type "ZZ"` (chars=2) → END (87,-56.5) | volta a MAIN; **`file3.sav` criado** (48610 B) |
Layout lógico confirmado: Main File1 38.5/File2 21.6/File3 5.3/Copy -20/Erase -36.4/Options -61.4; Copy/Erase: File1 -11, File2 -27.5, File3 -44, Yes -44, Quit -60; END (87,-56.5).
Observações: (1) uma janela ImGui "Zelda Online" (mod de rede) fica sobre o File Select na S2/S3; não interceptou os cliques medidos (fora da sua área), mas cobre parte do desenho — registrar para o teste 19 (configurações abertas). (2) Todas as instâncias S* foram encerradas externamente às 21:01:44 (log com destrutores normais), não por falha do jogo; S2 foi relançada.
**Ainda NÃO medido:** Randomizer; efeito do áudio em Options; mod ligado × desligado; Ship UI aberto/recuperação; alt-tab/tela cheia/controle (assistidos); roda com entrega real.

### Rodada 5 — clique atravessando janelas ImGui (teste 19) — DEFEITO ENCONTRADO E CORRIGIDO
Instruções do usuário: o clique NÃO pode atravessar a janela "Zelda Online"; fechá-la nos testes normais e usá-la para testar o atravessamento.
- **Antes (medido):** com a janela aberta sobre o File Select, clique injetado em (0,0) (sob a janela) confirmou o quest (`NAME_ENTRY`); log: `imguiWantsMouse=false accepted=true`.
- **Causa:** `Mouse_GetUiCaptureState` depende do hover real do ImGui (cursor do SO). O ponteiro injetado (MCP/teste) nunca chega ao ImGui, então nunca "capturava". Além disso, as janelas ImGui estão em **coordenadas de tela** (log de diagnóstico: `Main Game pos=(-911,600)`, `Zelda Online###zo_room pos=(-711,650) size=(240,380)`), e o ponteiro injetado está em pixels do cliente.
- **Correção (`Mouse.cpp`, `Mouse_GetUiCaptureState`, só `_WIN32`):** o ponteiro injetado é somado à origem da janela "Main Game" e testado contra o retângulo de cada janela ImGui visível (ignora janela do jogo, filhas, tooltips, `NoMouseInputs` e hosts ≥95% da tela). Mouse real continua pelo hover do ImGui (inalterado).
- **Depois (medido, mesmo cenário):** cliques em (320,240) e (320,160) px, sob a janela → `accepted=false imguiWantsMouse=true`, estado inalterado; clique em (520,270) fora da janela → `accepted=true`. Sem a janela, o clique em (0,0) confirma o quest normalmente (controle).
- **Configuração de teste:** `gZeldaOnline.Enabled=0` nas instâncias S1/S2/S4 (janela fechada nos testes normais); **S3 mantém `Enabled=1`** como instância de teste de sobreposição.
- Limite: o teste cobre clique esquerdo e hover de janelas ImGui comuns; botão direito/roda/teclado sob janela ainda não medidos.

### Rodada 6 — Options, Randomizer, menu do Ship aberto (S2, 640x480, Zelda Online desligado)
- **Options (cfg 37), layout lógico:** SOUND em y≈18.8 (Stereo x≈-122, Mono -25.6, Headset 28, Surround 82); Z TARGETING em y≈-22 (Switch -122, Hold -25.6); CHECK BRIGHTNESS abaixo. **Cliques mudam a seleção visível** (capturas: Surround ciano/destacado; Headset e Hold selecionados em branco). **Som: NÃO medido** (a ponte não observa áudio; CHANGELOG 006 "sem som" continua não verificável sem ouvido humano). Valores persistidos de áudio não lidos.
- **Quest ring valor 2 = Randomizer:** clique no logo abre `cfg 51` (RANDOMIZER_SETTINGS_MENU) com 3 linhas: **Start Randomizer** (esmaecida: sem seed), **Generate New Randomizer Seed**, **Open Randomizer Settings** (lógico x≈-17; y ≈ 35 / 19 / 3). Hover destaca a linha (PASS, captura).
- **"Open Randomizer Settings"** abre o menu do Ship (ImGui, aba Randomizer) por cima do jogo; o `cfg` permanece 51.
- **Prioridade 3.11 com menu do Ship aberto (PASS):** clique esquerdo sob o menu → log `accepted=false shipUi=true menuVisible=true`; botão direito (B) também não voltou a tela (cfg inalterado 51). 
- **Recuperação (teste 20) NÃO concluída por automação:** a tecla Escape injetada pelo MCP não fecha o menu do Ship (entrada injetada não alcança o ImGui). Fechar exige tecla/clique reais (assistido) ou reinício da instância.
- Não medido ainda: efeito de "Generate New Randomizer Seed"/"Start Randomizer" (geração de seed é pesada e cria arquivos); mod ligado × desligado.

### Rodada 7 — mod desligado (testes 17/18), S1 com `CVars.gSettings.EnableMouse=0` no config, build atual
Medido: com `EnableMouse=0`, o clique no título avançou para o File Select e o clique em File 2 abriu o menu de quest (`cfg 42`). **O mouse nos menus do File Select continua ativo com o mod "desligado"** — `Mouse_GetFileSelectInput`/`Mouse_GetLeftClick` não consultam `EnableMouse` (só o caminho de gameplay usa `MOUSE_ENABLED`). Consequência: o requisito "mod desabilitado reproduz o vanilla" (18) **não é atendido** hoje; também é pré-requisito do item 3.10 (a nova opção deve respeitar `Enable Mouse Controls`). Ressalva: o rótulo atual é "Enable Mouse Controls (Auto Capture in Gameplay)", então a intenção original pode ter sido só gameplay; decisão de escopo a confirmar com o usuário. Correção prevista na camada central `MouseMod`.
## Resumo do que falta medir/fazer
Randomizer: efeito de gerar seed/iniciar (não executado, pesado); roda com entrega real (MCP não move seleção); teclas além de texto; Ship UI: recuperação (assistida); alt-tab/tela cheia/controle físico (assistidos); sons (sem instrumento). Defeitos abertos: sem debounce (cliques rápidos), `EnableMouse` ignorado nos menus. Corrigido nesta etapa: clique atravessando janelas ImGui sob ponteiro injetado.

### Rodada 8 — `Enable Mouse Controls` (decisão do usuário: desligado = menus sem mouse) e Free Look
- **Implementado (`Mouse.cpp`):** com `gSettings.EnableMouse=0`, `Mouse_GetFileSelectInput`, `Mouse_GetLeftClick`, `Mouse_GetFileSelectBack` e `Mouse_GetFileSelectWheel` não devolvem entrada (posição fora da tela, sem clique). O teclado de nomes não foi alterado (não depende da opção de mouse).
- **Medido (build com a correção):** S1 (`EnableMouse=0`): cliques no título não avançaram (permaneceu `play_no_file(title_or_demo)`); S2 (`EnableMouse=1`): título→File Select, File 2→quest (cfg 42), botão direito→MAIN (sem regressão). Teste 18 passa para os cliques; roda/botão direito desligados por código (não exercitados separadamente).
- **Armadilha de teste:** `CVars.gOpenWindows.Menu=1` fica salvo no config; um menu do Ship aberto numa execução bloqueia todo o mouse da seguinte (`menuVisible=true`). Os configs S1/S2 foram ajustados para `Menu=0`.
- **Pedido novo (Free Look):** ao **ativar** `Enable Mouse Controls`, o callback agora liga `FreeLook.Enabled` e desliga `FreeLook.InvertXAxis/InvertYAxis` e salva os CVars (`SohInputEditorWindow.cpp`). **Compilado, NÃO exercitado:** o callback só dispara pelo clique real na caixa do menu do Ship (a entrada injetada não alcança o ImGui). Verificação pendente: marcar/desmarcar a opção com o mouse real e conferir Free Look marcado e as duas inversões desmarcadas.

### Rodada 9 — Camada central `MouseMod`, Fase A (porta única de cliques + anti-clique-duplo)
**Implementado:** `controls/MouseMod.h` (C++, incluído por `Mouse.cpp`; cabeçalho para não exigir reconfigurar o CMake — `GLOB_RECURSE` não é reavaliado no build incremental). `MouseMod::AcceptClick(botão, bordaBruta, uiCapturada, habilitado)` é a **única** regra de aceitação: mouse desligado → recusa; Ship UI/ImGui com o ponteiro → recusa; clique do mesmo botão a menos de `gSettings.MouseMod.ClickGapMs` (padrão **300 ms**, 0 desliga, limite 2000) da última ação aceita → recusa e loga `click debounced`. `Mouse_GetFileSelectInput`, `Mouse_GetLeftClick` (título/logos) e `Mouse_GetFileSelectBack` passam por ela; contadores por botão (aceitos/bloqueados por desligado/UI/debounce).
**Correção de diagnóstico anterior:** o "achado (a) 5 cliques rápidos avançam 1–2 telas" medido pelo MCP era **falso**: o auxiliar do MCP espaça cada clique ~1,6 s, então eram cliques legítimos e separados, cada um caindo num elemento da tela seguinte. Cliques realmente rápidos foram medidos com `scripts/live/stage3/burst.ps1` (escreve direto na memória compartilhada da ponte por PID).
**Medidas (S2, 640x480, Menu do Ship fechado, Zelda Online desligado):**
| Configuração | Rajada: 5 cliques em Copy, 40 ms entre eles | Resultado |
|---|---|---|
| gap 180 ms (1ª versão) | segundo clique aceito 183 ms depois | **2 telas avançadas** (COPY_DST) — gap insuficiente (duplo clique humano cabe aí) |
| gap 300 ms (padrão atual) | 1 aceito, 4 recusados (50/100/150/183 ms) | **1 ação** (`COPY_SRC`) nas 3 rodadas |
Regressão: `fileselect_baseline.mjs` com a trava ativa = **19/19 PASS** (`docs/evidence/stage3/fileselect_mousemod_A_640x480.json` e `logs/fileselect_mousemod_A_640x480.log`).
**Limites honestos:** (1) é a fase A — o hit testing por elemento (lista de elementos por tela em espaço lógico) **ainda não** foi centralizado; cada handler mantém suas caixas (já alinhadas ao desenho: ver Rodada 3/retratação). (2) Não há ainda registro/modelo de "menu atual/elementos/foco/captura" (3.3 completo), nem teclado configurável (3.4), nem `Auto Mouse Visibility` (3.10). (3) A trava vale para botão esquerdo e direito; roda e teclado não têm trava. (4) 300 ms é uma política escolhida (cobre duplo clique); valor ajustável pelo CVar.
**Ambiente:** novas regras do usuário — janelas de teste só no **monitor secundário** (X<0; memória `feedback-second-monitor-only`). `set-window-size.ps1` agora aceita `-X -Y` (padrão -1240,40), acha a janela por classe `N64GAME` e restaura minimizadas já na posição certa sem ativar; instâncias devem ser lançadas com `-WindowStyle Minimized` e restauradas pelo script (a posição salva no config não é respeitada no lançamento). A janelinha auxiliar "ImGui Platform" (32x32 em 0,0) continua no principal (criada pelo próprio ImGui multi-viewport; não controlada).

### Rodada 10 — `Auto Mouse Visibility (Menus & Cutscenes)` (item 3.10)
**Implementado:**
- Opção em *Settings > Controls > Camera Controls*, **acima** de `Enable Mouse Controls` (`SohInputEditorWindow.cpp`), CVar `gSettings.AutoMouseVisibility`, **padrão ligado**, persistente; fica desabilitada (cinza) quando `Enable Mouse Controls` está desligado.
- Política por **contexto** (`Mouse_GetCursorPolicy`, `Mouse.cpp`), não só por `PlayState`: **Visível** em Ship UI, File Select, título/logos/transições, demo do título (clique avança), pausa/inventário e **escolhas de diálogo** (`textboxEndType` = 2 ou 3 opções); **Oculto** em cutscenes e créditos finais (`GAMEMODE_END_CREDITS`); **Inalterado** em gameplay (a ocultação lá continua sendo da captura automática) e sem `PlayState`. Visível = `SetForceCursorVisibility(true)` (sem esconder por inatividade); Oculto = `SetCursorVisibility(false)` reaplicado quando o mouse se move (o Ship reexibe ao mover).
- **Respeita:** `Enable Mouse Controls` (desligado = opção sem efeito), `Cursor Always Visible` do usuário (ligado = a opção não faz nada e o valor do usuário é restaurado), foco da janela, Alt solto e a captura automática (com cursor capturado a opção não age).
**Medido (S2, build Debug, janela no monitor secundário; log `[MouseMod] Auto cursor visibility`):**
| Cenário | Resultado |
|---|---|
| Título/logos | `context=title_or_transition policy=visible active=true` |
| File Select | permaneceu visível (sem nova linha, pois a política não mudou) |
| Intro do arquivo novo (File 3) | `context=cutscene policy=hidden active=true` |
| Entrada em gameplay | `context=gameplay policy=unchanged` |
| Opção **desligada** (`AutoMouseVisibility=0` no config) | nenhuma mudança de política registrada ao percorrer título → File Select → carregar arquivo; arquivo carregou em gameplay |
**Não medido (honesto):** (1) **visibilidade real do ponteiro** — a ponte lê a política aplicada (log), não o estado do cursor do SO; (2) **pausa/inventário**: a tecla injetada não abriu a pausa, contexto `in_game_menu` só verificado por código; (3) **escolha de diálogo** e **créditos**: só por código; (4) **Ship UI**: coberto pelo teste da Rodada 6, sem log da nova política; (5) **mouse real** movendo na cutscene (reexibição pelo Ship e reocultação) — precisa de teste assistido; (6) o foco injetado conta como foco na build de desenvolvimento (para testar sem roubar o foco).
**Atalho de teste:** `scripts/live/stage3/enable-skip-cutscenes.py <config.json> on|off` liga as 10 opções de pular cutscene (`gEnhancements.TimeSavers.*`) nas instâncias de teste (aplicado em S2/S3/S4; S1 não, estava em execução). Instruído pelo usuário em 2026-11-20.

### Rodada 11 — Hit testing central (`MouseMod_ClearElements / AddElement / HitTest`)
**Implementado:** registro único de elementos em `Mouse.cpp` (API C em `Mouse.h`, até 96 elementos por quadro): cada tela registra seus retângulos em coordenadas lógicas 320x240 (derivadas da mesma geometria do desenho: `windowPosX`, `buttonYOffsets`…), e **um** teste decide o elemento sob o ponteiro e a prioridade (o último registrado fica por cima; bordas inclusivas). O ponteiro bloqueado (Ship UI, mouse desligado) fica em (1000,1000) e nunca acerta nada.
**Telas migradas (todas as 9 chamadas externas de `Mouse_GetFileSelectInput`):** menu principal (File 1-3, Copy, Erase, Options); quest (setas e logo); Randomizer (3 linhas); confirmação de abrir arquivo (Yes/Quit); Copy/Erase (slots + Quit; confirmação Yes/Quit); entrada de nome (grade 13x5 + Backspace + END); Options (faixas, 4 rótulos de som, Switch/Hold); Boss Rush (5 linhas visíveis + setas ▲/▼).
**Medido (S2, 640x480):**
| Verificação | Resultado |
|---|---|
| Linha de base do File Select (`fileselect_baseline.mjs`) | **20/20 PASS** (`docs/evidence/stage3/fileselect_hittest_640x480.json`, `logs/…hittest…log`) |
| Boss Rush: clique à direita do valor / seta ▼ | AMMO Limited→**Full**; 2 cliques em ▼ levaram a seleção de AMMO a **HYPER BOSSES** (capturas `ht_br_*`) |
| Novo arquivo: nome "QQ" + END | **`file2.sav` criado** (disco) |
| Erase do File 2 / Copy File 1→2 | `file2.sav` **removido** / **recriado** (disco) |
| Options | Surround e Hold selecionados por clique; com Switch ativo, clique longe dos rótulos **não** troca para Hold |
| Randomizer | hover destaca a linha certa (y=8 → "Open Randomizer Settings"; y=24 → "Generate New Randomizer Seed") |
**Mudanças deliberadas de comportamento (declaradas):** (1) **Options/Z Targeting:** antes, clicar em qualquer ponto da linha trocava Switch/Hold; agora só vale sobre os rótulos (como o hover já indicava). (2) **Boss Rush:** a zona das setas ▲/▼ tem prioridade sobre a linha 0/última sob ela (antes o clique na seta também selecionava a linha por hover). (3) **Entrada de nome:** faixa de ~4 unidades entre a grade e os botões (y −46…−40, x≥30) agora pertence aos botões (antes era zona morta). Empates em bordas comuns foram preservados registrando em ordem que reproduz o vencedor antigo.
**Não medido / limites:** (1) ordem de prioridade só testada onde há sobreposição prática (setas do Boss Rush); (2) outras resoluções/proporções **não** reexecutadas após a migração (as caixas são lógicas, mas a verificação em 7 resoluções não foi repetida); (3) Randomizer "Start/Generate" (efeito) não executado; (4) pausa/inventário e demais grupos ainda sem camada (próximas etapas); (5) teclado configurável (3.4) segue pendente.
**Ambiente:** `scripts/live/stage3/launch-instance.ps1 -Name Sx [-Width -Height -X -Y]` (monitor secundário, minimizada → restaura sem foco, zera `gOpenWindows.Menu`, desliga Zelda Online, atualiza `instances.json`/perfis). Armadilha: abrir o menu do Ship numa instância salva `gOpenWindows.Menu=1` e bloqueia o mouse na execução seguinte.
