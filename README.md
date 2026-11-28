# Vanilla Mouse/Keyboard

Mod de **mouse e teclado para os menus vanilla** do Ship of Harkinian (Ocarina of Time): título, File Select, pausa,
lojas, diálogos e escolhas, mapas e Boss Rush, em qualquer resolução. O estado de cada item de teste está em
[`docs/STAGE3_TEST_MATRIX.md`](docs/STAGE3_TEST_MATRIX.md); o que só uma pessoa pode validar está em
[`docs/STAGE3_USER_CHECKLIST.md`](docs/STAGE3_USER_CHECKLIST.md).

## Base e entrega

O mod é um conjunto de alterações **no código-fonte do jogo**, entregue como patches:

| Arquivo | Aplica em |
|---|---|
| `patches/0001-vanilla-mouse-keyboard-soh.patch` | repositório do Ship (fork `ocarina-coop`, baseado no Ship 9.2.3), commit `7b912675` |
| `patches/0002-vanilla-mouse-keyboard-libultraship.patch` | submódulo `libultraship`, commit `62e973a` |
| `patches/BASE.json` | commits-base e número de arquivos |

`src/` é um espelho legível dos arquivos alterados (38 arquivos); **a fonte da verdade para aplicar são os patches**.
Ele não substitui o código do jogo: o jogo em si não faz parte deste repositório.

## Aplicar

Em um checkout **limpo** do Ship no commit-base (com o submódulo `libultraship` no commit-base):

```powershell
.\scripts\apply-patches.ps1 -ShipSource D:\caminho\do\ShipSource
```

O script confere o commit-base, recusa pastas com alterações locais e usa `git apply --ignore-whitespace`
(o checkout pode estar em CRLF).

Para o desenvolvedor, depois de mexer no código do jogo, regenere patches e espelho:

```powershell
.\scripts\export-from-source.ps1 -ShipSource D:\Dev\ShipSource-9.2.3
```

## Compilar

Pré-requisitos: Visual Studio 2022 (MSVC), CMake, e uma ROM de Ocarina of Time suportada para gerar `oot.o2r`
(o jogo faz isso na primeira execução). Exemplo (build de desenvolvimento usado nos testes):

```powershell
cmake -S D:\Dev\ShipSource-9.2.3 -B D:\Dev\ShipBuild-dev -G "Visual Studio 17 2022" -A x64
cmake --build D:\Dev\ShipBuild-dev --config Debug --target soh --parallel 8
```

O build gera `x64\Debug\soh.exe` e `soh.o2r`. **Os ícones de mouse já vão dentro do `soh.o2r`**
(`soh/assets/custom/textures/...`); não é preciso instalar o pack de `pack/`.

### Ponte de testes (opcional, só para desenvolvimento)

`-DSOH_DEV_BRIDGE=ON` compila uma ponte local de entrada de teste (usada pelo MCP em
[`ship-development-mcp`](https://github.com/Buloque/ship-development-mcp)). Fica **desligada por padrão**, só existe na
configuração Debug e, mesmo compilada, só ativa com a variável de ambiente `SOH_DEV_BRIDGE=1`. Um build sem a opção
não contém nenhum código da ponte (verificado nos binários). **Nunca distribua um build com a ponte.**

## Instalar / usar

1. Copie `soh.exe`, `soh.o2r` e `oot.o2r` para a mesma pasta e abra `soh.exe`.
2. Menu do Ship (tecla **Esc**): volume e opções; o mouse liga/desliga no editor de controles (opção *Enable Mouse Controls*).

Controles:

- **Mouse:** esquerdo = confirmar (menus) / ataque B (jogo); direito = voltar (menus; na pausa fecha o menu) / defender R
  (jogo); roda troca a página da pausa. `gSettings.MouseMod.GameplayButtons = 0` desliga os botões de jogo.
- **Ocarina:** W/A/S/D = C cima/esquerda/baixo/direita; **Q** ou botão esquerdo = A; botão direito para de tocar. Quem
  preferir o modo antigo (com *pitch* pelo mouse) liga *Customize Ocarina Controls*. As teclas das notas são trocadas nas
  linhas de notas do editor de controles, que só ficam editáveis com essa opção ligada.
- **Teclado:** **F** (botão novo **Chat**), **X** ou **Ctrl** = interagir (A). O D-pad esquerdo do teclado passa a ser **V**
  (migração única `InteractKeyMigrated3`; só altera perfis que ainda usam os padrões antigos; se o F já estiver em outro
  botão, o Chat fica sem tecla e o usuário escolhe no editor de controles). O **F não rola**; a opção *Chat Key (F) Can
  Roll* liga a rolagem.
- **Controle:** inalterado. As dicas do rodapé trocam entre mouse e controle conforme o último dispositivo usado.

## Textura de ícones (`pack/`)

`pack/VanillaMouseButtonPrompts.o2r` repete as 4 texturas de mouse que já estão no `soh.o2r` do build. Serve só como
exemplo/ponto de partida para tradutores sobrescreverem os ícones (caminho `alt/textures/...`). Com um `soh.o2r` **antigo**
(sem as texturas) mais o pack, a faixa do File Select apareceu corrompida; use o `soh.o2r` gerado pelo build.

### Ícones em HD (opcional)

Copie **um** destes para a pasta `mods` do jogo: `pack/VanillaMouseHD.o2r` (faixa "Decide / Cancel") ou
`pack/VanillaMouseHD-PtBr.o2r` (faixa "Decidir / Cancelar" e, no título, "CLIQUE PARA INICIAR" no lugar de "CLICK TO
START"). Os packs exigem *Alt Assets* ligado. Para desativar, tire o arquivo ou desligue no Mod Menu.
São gerados por `scripts/make-mouse-hd-pack.py`.

## Limitações conhecidas

- Faixa de dicas do File Select tem versões em inglês, alemão, francês e japonês (as três últimas geradas por `scripts/make-mouse-hint-strips.py`, textos escolhidos pelo autor do mod; **não verificadas no jogo**, pois exigem ROM PAL). O título `CLICK TO START` é desenhado no código.
- Tela de nome da versão PAL (`z_file_nameset_PAL.c`): cliques nas teclas/Backspace/END e digitação física portados, mas **não testados** (sem ROM PAL no ambiente); não tem o modo compacto da NTSC (a grade de letras fica sempre visível).
- Não verificado por pessoa: som de ouvido, controle físico, Boss Rush com luta real, 20 min de jogo normal.
  Detalhes e estado de cada item em [`docs/STAGE3_TEST_MATRIX.md`](docs/STAGE3_TEST_MATRIX.md).
- Nenhuma equivalência visual com o jogo original foi declarada sem análise das capturas.

## Documentos

- `docs/SCOPE.md` — o que o mod cobre, o que fica de fora e limitações de janela.
- `docs/STAGE3_TEST_MATRIX.md` — estado dos 23 testes da Etapa 3, lojas, bugs e impedimentos.
- `docs/STAGE3_USER_CHECKLIST.md` — o que testar à mão.
- `docs/STAGE3_AUDIT.md`, `STAGE3_PAUSE_AUDIT.md`, `STAGE3_FILESELECT_BASELINE.md`, `STAGE3_ICONS_PLAN.md`, `STAGE3_USER_BACKLOG.md` — auditorias e pedidos (histórico).
- `docs/legacy/` — changelog da versão antiga (Ocarina Story Co-op v1.0.5), mantido só como histórico.
- `CHANGELOG.md` — mudanças deste mod.

## Licença e créditos

Modelo inspirado no do Ship of Harkinian original (resumo; os textos que valem são os arquivos citados):

- **Código escrito para o mod** e documentação: [MIT](LICENSE), código aberto.
- **Ícones e faixas de dicas** feitos para o mod: [CC BY-NC 4.0 com permissão extra para projetos Ship](ASSETS-LICENSE.md),
  como os recursos do Ship. Fora de um projeto Ship, o uso comercial não é permitido.
- **Código do Ship e do fork base, libultraship e conteúdo do jogo** continuam com seus donos: veja [NOTICE.md](NOTICE.md).

Créditos em [CREDITS.md](CREDITS.md). Nenhum arquivo do jogo original está neste repositório.
