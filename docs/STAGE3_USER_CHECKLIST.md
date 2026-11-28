# Etapa 3 — O que só você pode testar (checklist)

Gerada em 2026-11-22. Marque cada item; se algo falhar, anote o menu, a ação e o que viu.
Dica: use o build atual (`D:\Dev\ShipSource-9.2.3\x64\Debug\soh.exe`) com o pack `VanillaMouseButtonPrompts.o2r` em `mods\`
para ver os ícones de mouse; **sem o pack** o jogo agora mostra os ícones vanilla (corrigido o crash).

## A. Controle físico (gamepad) — item 3
- [ ] Título: Start abre o File Select; o texto "Press Start" continua vanilla.
- [ ] File Select: stick/direcional navega, A confirma, B volta; strip inferior mostra "A-Decide / B-Cancel" (não o de mouse).
- [ ] Trocar de mouse para controle no meio do menu: os ícones voltam para os de controle sozinhos (e vice-versa).
- [ ] Diálogos: A avança/completa o texto (um A completa a caixa, outro avança), B não pula caixa extra.
- [ ] Lojas (stick esquerda/direita pelas prateleiras, A seleciona, B volta) em ao menos Kokiri, Bazar, Zora.
- [ ] Pausa: navegar itens, equipar nos botões C, trocar de página com Z/R.
- [ ] Ocarina: notas nos botões C, afinação (sustenido/bemol) como antes.
- [ ] Gameplay: câmera, mira (Z-target), ataque/defesa sem interferência do mouse parado.

## B. Janela, tela cheia e foco — itens 12, 13, 21
- [ ] Alternar tela cheia (F11/menu) no título, File Select, loja e pausa: clique/hover continuam no lugar certo (barras pretas).
- [ ] Voltar para janela: o mouse continua alinhado.
- [ ] Alt-Tab para fora e voltar com um menu aberto: sem cliques fantasmas, sem tecla "presa", o cursor não some.
- [ ] Perder foco durante diálogo e voltar: o texto continua e não pula.
- [ ] Redimensionar a janela arrastando a borda (mesmo muito estreita): sem crash (houve assertion do imgui em 700x1000 durante o lançamento; causa não confirmada — se reaparecer, anote o tamanho).

## C. Menu do Ship (F1) — itens 19 e 20
- [ ] Abrir o menu do Ship com **Esc** (F1 só mostra um aviso "Menu Moved"): clicar nos menus não aciona nada no jogo por trás (o harness confirmou no título e no File Select).
- [ ] Com o menu aberto, clicar na área do jogo: o jogo não reage; o menu reage como ImGui normal.
- [ ] Fechar o menu: o jogo volta a responder no primeiro clique (File Select, diálogo e pausa).
- [ ] Abrir o editor de controles (aba Buttons): existe o botão **Chat** logo após A; mapear outra tecla nele funciona.
- [ ] Desligar "Enable Mouse": o mouse deixa de agir nos menus, teclado/controle seguem normais; ligar de novo restaura.

## D. Botão Chat (F) e diálogos — item 2
- [ ] Chegar perto de um NPC e apertar **F**: inicia a conversa; X/Ctrl (A) também iniciam.
- [ ] Durante a digitação do texto, F/clique completa só a caixa atual (não pula para a próxima).
- [ ] Remapear Chat para outra tecla, reiniciar o jogo: o mapeamento persiste.
- [ ] Decidir se os logs de diagnóstico (`diag F key`, `msg inject`) podem sair.

## E. Lojas — conferir na tela (o harness só mede estado)
Para cada loja: falar, clicar para avançar, hover/clique nas setas das prateleiras, hover nos itens (cursor e descrição mudam),
clicar em um item, escolher Comprar/Não comprar, botão direito volta, sair.
- [ ] Kokiri  - [ ] Bazar (Mercado)  - [ ] Bazar (Kakariko)  - [ ] Poção do beco/Mercado
- [ ] Goron   - [ ] Zora
- [ ] **Bombchu** (abre depois de concluir Dodongo; o harness passou 9/10 com a flag)
- [ ] **Vovó da poção**: com o cogumelo trocado ela oferece a poção azul (Sim/Não por clique)
- [ ] Happy Mask aberta (carta mostrada ao guarda): emprestar uma máscara (o harness passou com a Keaton; conferir visual)
- [ ] Poção de Kakariko como adulto (harness 10/10; conferir visual)
- [ ] Seta direita da prateleira (corrigida): clicar em qualquer ponto da seta funciona; espelhar o mundo (MirroredWorld) também.
- [ ] Compra de verdade já confirmada pelo harness no Kokiri (escudo, −40 rupees); repetir em Bazar/Goron/Zora e com o inventário cheio.
- [ ] Sem rupees suficientes e com inventário cheio: mensagens aparecem e dá para fechar por clique.
- [ ] Texto/ícones: o botão "Decide/Next" e os ícones A/B mostram o glifo de mouse (com o pack) ou vanilla (sem o pack).

## F. Sons (de ouvido) — item 7
O harness confirmou que há som (pico de áudio) nas ações abaixo, mas não a qualidade. Escute:
- [ ] File Select: som de cursor ao mover o mouse entre botões, "decidir" ao clicar, "cancelar" no botão direito.
- [ ] Loja: cursor ao passar por itens, "decidir" ao selecionar/comprar, cancelar ao voltar.
- [ ] **Clique na seta da prateleira** deve tocar o som de cursor (numa medição não tocou; conferir).
- [ ] Menu de pausa: cursor nos itens, confirmar ao equipar, soltar item nos botões C ao arrastar.
- [ ] Diálogos: o som de avanço de texto igual ao do botão A do controle.
- [ ] Ocarina com mouse: notas e afinação soam como com teclado.
- [ ] Volumes sem estourar/duplicar o som (cliques rápidos não empilham sons estranhos).

## G. Menus vanilla com mouse (aparência e sensação)
- [ ] Título: 1º clique mostra "Click to start", 2º abre o File Select; intros pulam por clique.
- [ ] File Select completo: abrir arquivo, Copiar, Apagar, Opções, teclado de nome (digitar e clicar nas letras).
- [ ] Pausa: todas as páginas (itens, equipamento, mapa, quest, rodinha do mouse trocando página); arrastar item para C-esq/baixo/dir. _(testado pela ponte em 2026-11-27; falta confirmar com mouse real)_
- [ ] Mapa-múndi/mapas de dungeon: cursor e clique.
- [ ] Game Over / Continuar, menu de salvar e escolhas Sim/Não (hit boxes alinhadas). _(testado pela ponte em 2026-11-27; falta confirmar com mouse real)_
- [ ] Dica do rodapé do File Select com mouse vs controle.
- [ ] Resoluções: 640x480, 1280x720, 1920x1080, ultrawide e janela vertical — hit boxes alinhadas com o desenho.

## H. Boss Rush (completo) — item 22
- [ ] Menu do Boss Rush: botão START com mouse (harness entrou na câmara por clique), hover destaca, A/Enter também.
- [ ] Rodar o Boss Rush inteiro (todos os chefes) com mouse+teclado: nenhum menu trava, pausa e diálogos funcionam.
- [ ] Concluir e voltar ao menu/título.

## I. Gameplay com mouse
- [ ] Botão esquerdo = ataque (B), direito = defender (R); em menus o direito continua sendo "voltar".
- [ ] Mouse some/aparece corretamente ao entrar/sair de gameplay e de diálogos com escolhas.
- [ ] Mira/câmera livre com o mouse; sensibilidade de troca de alvo.
- [ ] Ocarina: afinação por arrasto do mouse.

## J. Regressões e estabilidade — item 23
- [ ] Jogar ~20 minutos normal (exploração, combate, loja, pausa, salvar e carregar) sem crash/travada.
- [ ] Salvar, fechar o jogo, abrir e continuar: nada de configuração perdida (mapeamentos, Chat, volume).
- [ ] Rodar com `mods\` vazio e com o pack: os dois funcionam.
- [ ] Rodar com outro texture pack (tradução PT-BR) por cima: ícones de mouse sobrescrevíveis.
- [ ] Mod desligado: o jogo se comporta como o Ship original.

## Como reproduzir o que eu rodei (para você ou para a próxima sessão)
```powershell
cd D:\Projeto_mods\Tools\Ship-Development-MCP\scripts\live\stage3
.\launch-instance.ps1 -Name S7 -Width 1000 -Height 750 -X -1840 -Y 100   # muda por padrão; -Sound liga o som
$env:MCP_ROOT='D:\Projeto_mods\Tools\Ship-Development-MCP'; $env:PROFILES_DIR="$PWD\profiles-gen"; $env:PROFILE='inst-s7'
node shops.mjs kokiri,bazaar_market        # lojas
node repeat.mjs "repeat s7"                # entradas repetidas (File Select)
node fileselect_baseline.mjs out.json      # baseline do File Select
```
Relatórios: `STAGE3_TEST_MATRIX.md`; evidências em `Tools\Ship-Development-MCP\docs\evidence\stage3\` (`shops\`, `run3\`–`run5\`).
