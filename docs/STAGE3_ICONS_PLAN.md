# Item 7 — ícones e prompts dinâmicos (plano, 2026-11-21)

Base: workflow wf_022b0cdc-312 (4 leituras somente-leitura do código).

## Achados
- Não há "A - Decide • B - Cancel" em string: é UMA textura IA8 144x16 por idioma `gFileSelControls{ENG,GER,FRA,JPN}Tex` (z_file_choose.c:2817-2822, desenho ~2988-2993, com PrimColor ciano e alpha `controlsAlpha`). O jogo só tem idiomas ENG/GER/FRA/JPN (não existe POR).
- Pausa: barra inferior "A to Equip/Decide/Play Melody" = ícone `gABtnSymbolTex` (24x16 IA8, tingido por `aButtonColor`) + textura de texto por idioma (z_kaleido_scope_PAL.c:1914-1930, 2240-2430). Textos "to Equipment/Map/..." das setas L/R (1933-1942, 2268-2287). Botões L/R da pausa = DLs `gLButtonIconDL/gRButtonIconDL` (2121-2143). Ícone A do ciclo de itens: z_kaleido_item.c:205-219 e z_kaleido_equipment.c:115-127.
- HUD: rótulos Do-Action (Attack/Check/Return/Save/Speak…) = texturas por idioma (z_parameter.c ~189-196, 2741-2850, 3780-3790); botões A/B/C tingidos por prim color; notas da ocarina `gOcarinaBtnIcon*Tex`.
- Mensagens: glifos de fonte 0x9F–0xAB (A,B,C,L,R,Z,setas C, stick, pad) via `fontTbl[]` em z_kanfont.c.
- Título "PRESS START": texto char a char com a fonte NES (z_en_mag.c:45-55, 460-493, 714-753): só maiúsculas, sem acentos.
- Texture packs: texturas são recursos nomeados `__OTR__textures/<arquivo>/<nome>`; com AltAssets ligado, `alt/textures/<arquivo>/<nome>` (em .o2r ou pasta) sobrescreve. Texturas novas entram em `soh/assets/custom/` e ganham `#define` em `soh_assets.h`; trocar em runtime = escolher a string do nome no momento do desenho. Fixos: tamanho/formato (IA8 144x16, 24x16, I4 16x16...). `ResourceMgr_PatchGfxByName` só para DLists.
- Último dispositivo: não existia. IMPLEMENTADO (fase A): `Mouse_GetLastInputDevice()` (teclado/mouse/controle) com histerese (teclas e botões imediatos; mouse >= 3 px; eixo 0,35 por 2 leituras; bloqueio de 30 leituras após troca). Log `Last input device -> ...` ao trocar.

## Fases (ordem de risco)
- A. Detecção do dispositivo — FEITO (compilado; precisa do teste do usuário com teclado/controle: ver log).
- B. File Select: textura 144x16 de "mouse/teclado" escolhida em `FileChoose_Main` por `Mouse_GetLastInputDevice()`; nome em `soh_assets.h` (sobrescrevível por texture pack).
- C. Pausa: ícone A -> ícone de clique/tecla; textos "to Equip…" e L/R.
- D. HUD (A/B/C/Start) e ocarina; glifos de mensagem.
- E. Título "PRESS START" -> "CLICK OR PRESS ENTER" (só maiúsculas).

## Decisões pendentes do usuário
- Idioma/redação dos textos (sem POR no jogo): recomendado inglês estilo vanilla (ex. "Click - Decide  Right Click - Cancel" / "Enter - Decide  Esc - Cancel").
- Estilo do ícone: recomendado teclas/mouse em escala de cinza + alfa, tingidas como os botões vanilla.

## Fase B concluída: File Select (dica do rodapé por dispositivo)
- Texturas novas (IA8, **224x16**, branco com contorno preto; o jogo tinge de ciano): `title_static/gFileSelControlsMouseENGTex` ("L-Click - Decide / R-Click - Cancel") e `title_static/gFileSelControlsKeyboardENGTex` ("X - Decide / C - Cancel"). Fontes: `soh/assets/custom/textures/title_static/*.ia8.png`, declaradas em `soh_assets.h`.
- `z_file_choose.c`: gamepad -> textura vanilla 144x16; mouse/teclado -> textura nova (retângulo x=50..274). Vale para todos os idiomas do jogo (só ENG existe).
- **Compatibilidade com o mod de tradução PT-BR:** o jogo carrega por nome `__OTR__textures/title_static/<nome>`; com AltAssets ligado, um texture pack que contenha `alt/textures/title_static/gFileSelControlsMouseENGTex` e `...KeyboardENGTex` (mesmas dimensões 224x16, IA8) substitui o texto sem mexer no código. Teclas padrão: A=X, B=C (se o jogador remapear, o texto não acompanha).
- Verificado na S2: dica do mouse aparece correta; a do teclado depende de teclado real (entrada de teste é ignorada pela detecção) -> testar na S4.
- Revisão (pedido do usuário): as texturas do File Select agora usam ícone de mouse com o botão esquerdo/direito destacado (branco no corpo escuro) + "Decide"/"Cancel"; no teclado, tecla desenhada "X"/"C" + texto. Mesmo nome/tamanho (224x16 IA8), então a nota de compatibilidade PT-BR acima continua valendo (o tradutor só precisa trocar o texto "Decide"/"Cancel"). Verificado na S2 (mouse).
- Ajuste 2 (feedback do usuário na S4): teclado NÃO troca mais — mouse e teclado usam a mesma textura (`gFileSelControlsMouseENGTex`); só o controle volta ao vanilla. A textura de teclado foi removida. Layout compacto e centralizado como o original: [mouse L] Decide • [mouse R] Cancel (conteúdo ~122 px centrado nos 224).

## Fases C/D parciais (aprovadas pelo usuário em 2026-11-21)
- C (pausa): símbolo "A" (`gABtnSymbolTex`, 24x16) -> `gABtnSymbolMouseTex` (mouse com botão esquerdo) via macro `MOUSE_ABTN_SYMBOL_TEX` (Mouse.h) nos 5 pontos de z_kaleido_*.c. Textos "to Equip…" e setas L/R NÃO mexidos.
- D (mensagens): glifos A (0x9F) e B (0xA0) trocados em `Font_LoadChar` (z_kanfont.c) por `gMsgCharMouseLeftTex/RightTex` (I4 16x16, `nes_font_static`). Para teclado/mouse; controle = vanilla. Glifos C/L/R/Z intactos.
- Regra geral: só o controle usa os ícones vanilla; mouse e teclado usam os de mouse. Packs PT-BR/outros podem sobrescrever por `alt/textures/<arquivo>/<nome>`.
- Pendente: E (título "PRESS START"), HUD/ocarina (sem letras A/B no HUD vanilla; nada a trocar além do que já existe).
- Teclado na criação do personagem: digitar já funciona (verificado na S2 com texto de teste).
- E (título): `EnMag_ShouldDrawPressStart` (z_en_mag.c) desenha "CLICK TO START" (fonte do jogo, só maiúsculas) quando o último dispositivo é mouse/teclado; controle = "PRESS START" vanilla. Funciona em ROM PAL e NTSC (`FONT_TYPE_NTSC` usa deslocamento 0xA1 nos índices; PAL=0). Espaços não desenham glifo. Verificado na S2 (ROM NTSC). O texto é fixo em inglês no código (não é textura): um mod PT-BR por texture pack NÃO o altera.
