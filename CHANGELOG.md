# Changelog — Vanilla Mouse/Keyboard

Formato livre, mais recente primeiro. Base: Ship of Harkinian (fork `ocarina-coop`) commit `7b912675`.

## 0.5.2 — 2026-12-08
- Montado na Epona, em primeira pessoa, o botão direito agora aciona o "Return" (botão A) e volta à câmera normal.
  Vale também com a flecha puxada: ela é descartada sem disparar e sem gastar munição.
  A pé nada muda. Vale para o 9.3.2 e para o co-op.
- `dll/build.py`: uma mudança no `Mouse.cpp` agora recompila o objeto que entra na DLL (antes era reaproveitado o
  antigo em builds repetidos na mesma pasta).

## 0.5.1 — 2026-12-08
- A lista "MOD LOADED:" em Settings > General > About saiu deste mod: quem desenha agora é o SoH Mod Loader 1.1.0.
  Com um loader mais antigo, a lista não aparece. O mod continua registrando o próprio nome. Vale para o 9.3.2 e
  para o co-op.

## 0.5.0 para o co-op — 2026-12-07
- DLL para o Ocarina Story Co-op v1.0.5, no `soh.exe` original do fork. Código em `patches/coop-1.0.5/`. Testada e
  aprovada pelo autor no jogo.

## 0.5.0 — 2026-12-07
- Primeiro download pronto: uma DLL para o SoH Mod Loader que roda no `soh.exe` oficial 9.3.2, sem executável do
  jogo. Código portado para o 9.3.2 em `patches/9.3.2/`; ferramenta de geração em `dll/`.
- Testada com entrada simulada. O autor testou e aprovou no jogo: troca de alvo arrastando o mouse, pular
  cutscenes com clique, duas instâncias, controle, mouse e teclado físicos.

## Criação do oot.o2r testada — 2026-11-28
- O build Release da instalação do zero criou o `oot.o2r` a partir de uma ROM USA (Rev 2) e funcionou (teste do
  autor). READMEs atualizados. Sem mudança no executável.

## Build Release jogado — 2026-11-28
- O autor jogou brevemente o build Release da instalação do zero e funcionou. READMEs atualizados; a criação do
  `oot.o2r` a partir da ROM continua sem teste. Sem mudança no executável.

## Instalação do zero — 2026-11-28
- Guia seguido do download à tela de título numa pasta vazia (Release, ~10 GB, ~37 min de compilação, 44 arquivos
  alterados idênticos aos de desenvolvimento). READMEs atualizados: espaço, tempo, painel *Zelda Online* do fork e o que
  ainda não foi testado. Sem mudança no executável.

## Apresentação — 2026-11-28
- A pasta `src/` (cópias completas dos arquivos alterados) saiu do repositório e do histórico: ficam só os patches.
- README em inglês (`README.md`) e português (`README.pt-BR.md`), com ícone do mod, instalação passo a passo, o que não
  foi testado, erros conhecidos e modelo de issue. Detalhes técnicos em `docs/DEVELOPMENT.md`. Sem mudança no
  executável.
- `scripts/apply-patches.ps1` agora para com erro (sem alterar nada) quando um patch não aplica ou falta o submódulo;
  antes mostrava `OK` mesmo falhando. Mensagens em inglês e português.

## Licença — 2026-11-28
- Definida: código do mod sob MIT; ícones e faixas sob CC BY-NC 4.0 com permissão extra para projetos Ship (`LICENSE`,
  `ASSETS-LICENSE.md`, `NOTICE.md`, `CREDITS.md`). Sem mudança no executável.

## 0.4.3 — 2026-11-28
- **Corrigido:** o espaçamento da 0.4.2 não valia com pack de tradução (mensagens no formato PAL), em que o título usa a
  fonte das caixas de diálogo, com letras em outra posição. As duas fontes são medidas agora. Conferido em capturas com
  OoT Reloaded HD + tradução PtBr, só tradução, só o pack do mod e sem mods.

## 0.4.2 — 2026-11-28
- **Corrigido:** com fonte em HD (ou o texto em português) o texto do título ficava com buracos em volta do I. Passa a
  ser espaçado pela largura real de cada letra. O `CLICK TO START` com a fonte clássica não mudou.

## 0.4.1 — 2026-11-28
- Com o pack opcional `VanillaMouseHD-PtBr.o2r`, o título mostra **CLIQUE PARA INICIAR**. Sem ele continua `CLICK TO
  START`; com controle, o `PRESS START` original.

## 0.4.0 — 2026-11-28
- **Ocarina no teclado e mouse:** o padrão passa a ser *Customize Ocarina Controls* **desligado**: W/A/S/D = C cima/esquerda/
  baixo/direita, **Q** ou botão **esquerdo** = A, botão **direito** para de tocar. Corrigido: com o analógico no WASD, W e S
  distorciam o tom e a música não era reconhecida. O modo customizado (com *pitch* por arrasto) continua como opção.
  O botão direito não confirma perguntas como "Warp to…?". Não testados em jogo: aprender música, sapos, jogo da memória e
  espantalho com o mouse.
- **F não rola** mais (conversa, abre, guarda etc. como antes). Opção *Chat Key (F) Can Roll* volta ao comportamento anterior.
  Pulo para trás e para os lados e o golpe saltado não mudaram.
- **Pausa:** botão direito fecha o menu (antes abria o salvar; salvar continua no botão *Save*). Corrigido o som repetido na
  página de itens vazia ao mexer o mouse.
- **Nome do save:** o segundo Enter, com o cursor em END, confirma. O mouse parado não desfaz mais o cursor.
- **Tutorial de mira (texto 0x218):** no teclado/mouse mostra a tecla do botão Chat no lugar do ícone de A.
- Ao instalar, *Right Stick Aiming* e *Allow moving while in first-person mode* são ligados uma vez.
- Packs **opcionais** de ícones do mouse em HD: `pack/VanillaMouseHD.o2r` e `pack/VanillaMouseHD-PtBr.o2r`.

## 0.3.3 — 2026-11-28
- **Corrigido:** inclinar o escudo e fazer o giro movendo o mouse. Os dois liam a posição absoluta do cursor, presa no centro
  durante a captura (defeito herdado do Ship base); agora acumulam o movimento relativo. Verificado pela ponte dev: o escudo segue
  o mouse nos dois eixos, volta ao centro e zera ao ser erguido de novo; círculo (nos dois sentidos) + ataque dá o giro, e sem o
  círculo dá o golpe comum. **Não verificado com mouse físico capturado.**
- Ponte dev: mouse de gameplay sem capturar o cursor real e círculo automático; o estado do jogador passa a informar escudo e golpe.
- Menu de pausa (4:3, ultrawide, 21:9 forçado, *pixel perfect*) 5/5; itens da pausa 4/4 e loja Kokiri 10/10 (ultrawide, 21:9
  forçado, *pixel perfect*).

## 0.3.2 — 2026-11-28
- **Corrigido:** com *Advanced Resolution* (proporção forçada, *pixel perfect*) os alvos do mouse ficavam deslocados; o cálculo agora
  usa o retângulo onde a imagem do jogo foi desenhada. File Select 6/6 em 640x480, 1280x720, 1680x720 (ultrawide), 480x640,
  16:9, 21:9 e 1:1 forçados e *pixel perfect*.
- **Corrigido:** em janela mais estreita que 4:3 os alvos do mouse ficavam deslocados (o jogo mantém 240 linhas na altura toda e
  corta os lados). Verificado em 480x640 nos 6 botões do File Select.
- **Corrigido, não testado:** sem foco, o ponteiro sobre outra janela não mexe mais nos menus; botões do mouse são soltos na perda
  de foco (antes podiam ficar presos após Alt-Tab); tamanho da janela errado ao mudar de DPI/monitor (`gfx_dxgi.cpp`).
- Logs por quadro ou por entrada removidos ou rebaixados para `debug`.
- Limite de elementos clicáveis conferido: máximo de 67 por quadro (tela de nome), limite 96, com aviso no log. Sem mudança.
- Lojas: Bazar de Kakariko 10/10; Happy Mask: o botão direito na prateleira encerra a conversa, igual ao B do controle.
- File Select idêntico com e sem o pack de ícones.
- Novo `docs/SCOPE.md` com o que o mod cobre e o que fica de fora.

## 0.3.1 — 2026-11-27/28
- **Corrigido:** depois de equipar pelo menu de pausa, o jogo ficava em `MSGMODE_PAUSED` (sem caixa de texto) e o mod tratava isso como
  diálogo aberto: botões esquerdo/direito do mouse sem efeito em gameplay. O estado agora não conta como diálogo
  (`Mouse_IsTextboxActive`). Compilado; **efeito dos botões ainda não verificado com mouse físico**.
- **Perfis personalizados:** se o F já estiver em outro botão escolhido pelo usuário, a migração não o coloca no botão Chat.
  Vale para perfis ainda não migrados. Compilado; não testado.
- Verificados no jogo (entrada de teste): arrastar item para os três botões C e cancelamentos; prompts de Game Over. Ponte dev ganhou
  "segurar botão esquerdo" e "definir vida" (só em build com `SOH_DEV_BRIDGE`).
- **Novo:** faixa de dicas do mouse no File Select em alemão, francês e japonês (antes caía no inglês). Escolhida pelo idioma do jogo;
  sem a imagem do idioma usa a inglesa. Imagens geradas por `scripts/make-mouse-hint-strips.py`. Só o inglês foi visto no jogo.
- **Novo:** tela de nome da versão PAL (`z_file_nameset_PAL.c`) com cliques (teclas, Backspace, END, botão direito = voltar) e digitação
  física, como na NTSC. Compila; **não testado** por falta de ROM PAL.

## 0.3.0 — 2026-11-22/23 (Etapa 3, versão de teste)
- **Corrigido:** tecla F / botão **Chat** não iniciava conversa. `padmgr.c` calcula o "aperto" (`press`) com `(u16)` e descarta o bit
  `0x01000000`; a borda do Chat agora é derivada de `cur` (`Mouse_ApplyVirtualInput`). Verificado com a tecla física no Kokiri.
- **Corrigido:** seta direita das prateleiras de loja respondia só na metade direita (`z_en_ossan.c`, zona de borda ±118).
- **Corrigido:** o File Select travava (`ImportTextureIA8`) sem o pack de ícones; sem as texturas cai nos ícones vanilla (`Mouse_TexAvailable`).
- **Novo:** botão **Chat** (F) no editor de controles; migração única `InteractKeyMigrated3` (F sai do A; D-pad esquerdo do teclado vira V).
- **Novo:** ícones de mouse embutidos no `soh.o2r` (`soh/assets/custom`), sem depender de pack externo.
- **Limpeza:** removidos o log `diag F key` (por quadro) e o log `msg inject` (por mensagem); o código só de teste (modo invencível,
  analógico/pad virtuais) ficou atrás de `SOH_DEV_BRIDGE`.
- **Entrega:** patches contra o commit-base (`patches/`), scripts de aplicar/exportar, README reescrito; removidos o patch antigo
  (v1.0.5), `tools-mcp-copy/` (agora em `ship-development-mcp`) e arquivos gerados.
- **Testes:** harness MCP com lojas, Boss Rush (fluxo simulado), foco/F11/Alt-Tab, som por pico de áudio. Ver `docs/STAGE3_TEST_MATRIX.md`.

## Anteriores
Histórico da versão antiga (Ocarina Story Co-op v1.0.5, atualizações 001–022): `docs/legacy/CHANGELOG-v1.0.5-historico.md`.
