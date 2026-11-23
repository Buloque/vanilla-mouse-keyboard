> **Documento histórico (auditoria inicial de 2026-11-20).** As lacunas da seção 2 foram tratadas depois; o estado atual de cada item está em [`STAGE3_TEST_MATRIX.md`](STAGE3_TEST_MATRIX.md) e o que ainda depende de pessoas em [`STAGE3_USER_CHECKLIST.md`](STAGE3_USER_CHECKLIST.md). Em particular: 3.3 (camada única `MouseMod`), 3.6 pausa, 3.7 lojas, 3.8 diálogos/escolhas e 3.9 Boss Rush hoje existem no código.

# STAGE3_AUDIT — Mod Teclado e Mouse: auditoria inicial e plano (2026-11-20)

Escopo: ETAPA 3 do Plano Mestre. Fonte auditada: `D:\Dev\ShipSource-9.2.3` (git 7b912675 + 12 arquivos do mod de mouse + `dev-bridge/`).
Regra desta etapa: grupos de menus **um de cada vez**, na ordem File Select → Inventário/pausa → Vendedores → Conversas → Boss Rush/especiais → pacote de indicadores; cada grupo só é ampliado depois de validado. Nenhuma equivalência visual é declarada sem análise.

## 1. O que o mod já tem (lido no código, não assumido)
| Área | Onde | O que faz de fato |
|---|---|---|
| Entrada de mouse | `Mouse.cpp` (664 linhas) | `Mouse_GetFileSelectInput` (posição lógica 320x240 centrada em 4:3 + clique em borda), `Mouse_GetFileSelectBack` (botão direito), `Mouse_GetFileSelectWheel`, `Mouse_GetLeftClick` (logos/título), `Mouse_GetTypedCharacter` (teclado físico para nomes) |
| Classificação de contexto | `Mouse_GetInteractionContext` | 8 estados: ShipUi, FileSelect, TitleOrTransition, TitleDemoOrNoFile, NoPlayState, InGameMenu, Cutscene, Gameplay (por `gameMode`, `fileNum`, `pauseCtx`, `Player_InCsMode`) |
| Captura do cursor | `Mouse_UpdateCapturePolicy` | captura só em Gameplay, com a janela em foco, sem UI do Ship e sem Alt |
| Bloqueio por UI do Ship | `Mouse_GetUiCaptureState` | menu/barra visível, popup sob o cursor, `WantCaptureMouse/Keyboard` ignorando a janela principal do jogo |
| File Select | `z_file_choose.c`, `z_file_copy_erase.c`, `z_file_nameset_NES.c` | mouse nos slots, Copy, Erase, Options, confirmação "Open this file?", quest, teclado de nomes; traduz mouse em `BTN_A/BTN_B` virtuais e em hit tests **com coordenadas fixas dentro de cada handler** |
| Título/logos | `z_en_mag.c`, `z_demo.c`, `CustomLogoTitle.cpp` | clique avança título/logos/demo |
| Boss Rush | `BossRush.cpp` (+45 linhas) | mouse e roda no menu do Boss Rush (que é desenhado dentro do File Select) |
| Câmera/gameplay | `Mouse_HandleThirdPerson/FirstPerson/Shield/Quickspin` | já existente, fora do escopo desta etapa |

## 2. Lacunas contra o plano (cada uma é trabalho real)
| Item do plano | Situação | Evidência |
|---|---|---|
| 3.3 Gerenciador central de controles | **Ausente.** Cada tela lê a API crua e tem hit boxes fixas. Não há "menu atual / elementos / seleção" como modelo único, nem trava anti-clique-duplo central, nem tabela de transições | 11 chamadas `Mouse_Get*` espalhadas em 6 arquivos |
| 3.4 Teclado configurável | **Ausente.** `GetAsyncKeyState` fixo (A-Z, 0-9, Backspace, Enter, espaço, ponto, hífen); só Windows; sem mapeamento; sem navegação por teclado nos menus além do que o SoH já mapeia para o controle | `Mouse_PollTypedCharacter` |
| 3.4 Roda | só no Boss Rush; sem proteção contra alterar valor ao rolar a lista | `Mouse_GetFileSelectWheel` |
| 3.5 File Select | **Parcial**: slots/cópia/apagar/opções/nome existem; CHANGELOG 003/004/006/007/011 marcam "validar", "parcial" ou "pendente" (Erase, sons/destaque em Options, pular logos, resoluções) | CHANGELOG |
| 3.6 Inventário e pausa | **Ausente.** nenhuma chamada em `ovl_kaleido_scope`; só captura liberada em `InGameMenu` | grep |
| 3.7 Vendedores | **Ausente** | grep |
| 3.8 Conversas/escolhas | **Ausente** (`z_message_PAL.c` não tocado) | `git status` |
| 3.9 Boss Rush | **Parcial** (CHANGELOG 005); lista completa de opções não documentada; sem garantia de a roda não alterar valores | CHANGELOG |
| 3.10 `Auto Mouse Visibility (Menus & Cutscenes)` | **Ausente.** Existe só `Enable Mouse Controls (Auto Capture in Gameplay)`; sem a opção nova, sem distinguir título/intro/demo/cutscene/menus/interfaces não interativas como o plano exige | `SohInputEditorWindow.cpp:1877` |
| 3.11 Prioridade das configurações do Ship | **Parcial**: bloqueia clique/teclado quando o Ship UI captura, mas sem teste de recuperação e sem tratar scroll/botão preso | `Mouse_GetUiCaptureState` |
| 3.12 Pacote de indicadores | **Ausente** (nem pesquisa de OTRMod; OTRMod.CLI 1.0.0 já instalado em `D:\Dev\ShipTools`) | — |

## 3. Decisões de arquitetura propostas (para o grupo File Select já nascer certo)
1. **Camada única `MouseMenu`** (novo arquivo em `Enhancements/controls/`): recebe do jogo, por tela, a lista de elementos interativos **no espaço lógico 320x240 do próprio menu**, faz hit testing e entrega eventos normalizados (hover, A, B, roda) com trava de clique duplicado e bloqueio por UI do Ship. As telas deixam de ter lógica de clique própria. Coordenadas continuam derivadas da geometria que o jogo já usa para desenhar (não de pixels da janela).
2. **Migração incremental**: File Select primeiro (substitui as 11 chamadas), depois cada grupo seguinte registra seus elementos na mesma camada.
3. **Teclado**: tabela de mapeamento em CVars (`gSettings.MouseMod.Keys.*`) com padrão atual; entrada de texto separada da navegação.
4. **Estado do jogo**: ampliar `menu.state` da DevBridge para expor, por tela, os elementos/índice atual (já lê File Select, pausa e diálogo) — é o instrumento de teste, não a fonte da verdade do mod.
5. **Compatibilidade**: o mod continua opcional (CVar) e desabilitável; `Mod desabilitado` precisa reproduzir o comportamento vanilla (testes 17/18).

## 4. Matriz de testes obrigatórios (23 itens do plano) — como cada um será medido
Instrumentos: MCP (`get_menu_state`, `capture_game_frame`, `click/move/press/scroll`, `type_ocarina_text`), log do jogo (`[MouseMod]`), scripts reprodutíveis em `Tools/Ship-Development-MCP/scripts/live/stage3/`.
| # | Teste | Medição |
|---|---|---|
| 1-3 | Mouse / teclado / controle | entradas pelo MCP (mouse, teclas); controle: ver limitação abaixo |
| 4-6 | Seleção / confirmação / cancelamento | `get_menu_state` antes e depois (índices de menu) |
| 7-10 | Sons / destaques / animações / transições | **sons: sem medição automática hoje** (só log de evento de som, se existir); destaques/animações: capturas comparadas com vanilla |
| 11-13 | Resoluções / tela cheia / janela | `capture_game_frame` + hit test em 2+ resoluções e proporções; tela cheia pode exigir ação do usuário |
| 14-15 | Cliques rápidos / repetidos | rajadas pelo MCP; asserção de ação única por clique |
| 16 | Salvamento e retorno | save de teste isolado em `ShipTestRun` |
| 17-18 | Mod habilitado / desabilitado | CVar; comparação com vanilla |
| 19-21 | Configurações internas abertas, recuperação, alt-tab | ShipUi aberto por CVar/DevTools; alt-tab/foco **não automatizáveis pelo MCP sem foco** → sessão assistida pelo usuário |
| 22 | Boss Rush completo | percorrer todas as opções documentadas |
| 23 | Ausência de regressões | suíte MCP + roteiros por grupo |

### Limitações já conhecidas (declaradas antes de testar)
- **Controle físico:** não há gamepad para o MCP; testes de controle usarão as teclas já mapeadas ao controle virtual do SoH e uma sessão assistida pelo usuário com controle real.
- **Sons:** a ponte não observa áudio; só dá para verificar chamadas/log, não "ouvir".
- **Equivalência visual:** só comparação de capturas lado a lado (mod ligado × desligado); sem declarar equivalência sem olhar as imagens.
- **Entrada real do usuário** durante os testes interfere (ocorreu na Etapa 2); sessões de teste com janela precisam de aviso.

## 5. Ordem de execução desta etapa
1. (**agora**) Auditoria + plano — este documento. 2. Linha de base medida do File Select (todos os 23 itens aplicáveis, com o mod **como está**). 3. Camada `MouseMod` + migração do File Select + correção das lacunas medidas. 4. Validar File Select. 5. Só então Inventário/pausa (e assim por diante).

## 6. Telas do File Select a cobrir (do código real: `file_choose.h`, enums `MenuMode`, `ConfigMode`, `SelectMode`)
`menu.state` da DevBridge já expõe `menuMode`, `configMode`, `selectMode`, `buttonIndex`, `titleLabel`, `warningLabel`, `kbdX/kbdY`, `newFileNameCharCount`, então cada tela abaixo é **verificável por leitura de estado**, sem inferência por imagem.
| Tela (ConfigMode) | Elementos interativos esperados | Estado do mod (CHANGELOG) |
|---|---|---|
| Principal (`CM_MAIN_MENU`, `FS_TITLE_SELECT_FILE`) | File 1-3, Copy, Erase, Options | confirmado (001) |
| Abrir arquivo (`SM_CONFIRM_FILE`, `FS_TITLE_OPEN_FILE`) | Yes, Quit | pendente de validação (004) |
| Copiar origem/destino/confirmação (`CM_*COPY*`) | slots, Yes/No (Quit) | implementado (001), animações sem medição |
| Apagar seleção/confirmação (`CM_*ERASE*`) | slots, Yes/No | **"Erase sem funcionar" relatado (006)** |
| Entrada de nome (`CM_NAME_ENTRY`) | teclado na tela, setas, Backspace, END | confirmado (002); conflito C/B corrigido (014) sem validar |
| Opções (`CM_OPTIONS_MENU`) | áudio (4 modos), foco, brilho etc. | **sem som/destaque relatado (006)**, hitbox recalibrada (019) |
| Quest (`CM_QUEST_MENU`) | Normal, Master Quest, Boss Rush, Randomizer | pendente (004) |
| Boss Rush (`CM_BOSS_RUSH_MENU`) | todas as opções (lista a documentar), scroll, setas | parcial (005) |
| Randomizer (`CM_RANDOMIZER_SETTINGS_MENU`) | configurações do randomizer | parcial (005) |
| Avisos (`FS_WARNING_*`) | mensagens, retorno | sem relato |
