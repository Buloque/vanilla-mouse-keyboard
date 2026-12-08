<p align="center">
  <img src="docs/images/icon.png" alt="Ícone do Vanilla Mouse/Keyboard" width="160">
</p>

<h1 align="center">Vanilla Mouse/Keyboard</h1>

<p align="center"><b>Hyrule no apontar e clicar.</b><br>
Mouse e teclado de verdade para <i>Ocarina of Time</i> no Ship of Harkinian, inclusive nos menus.</p>

<p align="center"><a href="README.md">English</a> · <b>Português (Brasil)</b></p>

---

## Sobre

Jogar no PC não deveria significar fingir que o teclado é um controle. Este mod ensina os **menus originais** a entender
o mouse: passe o cursor sobre um arquivo e clique, arraste um item para um botão C, compre na loja apontando para a
prateleira, digite o nome do save no seu teclado. No campo, o mouse move a câmera, usa a espada, levanta o escudo e dá o
giro, e a ocarina fica bem debaixo dos dedos, no WASD.

O jogo mantém a aparência original. Ligue um controle e ele continua funcionando, com as dicas na tela voltando aos
ícones de controle.

### Destaques

- 🖱️ **Menus clicáveis:** título, File Select (copiar, apagar, opções, nome do save), pausa e mapa, escolhas em diálogos,
  lojas, Game Over e menu do Boss Rush.
- ⚔️ **Combate no mouse:** câmera, mira em primeira pessoa, ataque e defesa nos botões, inclinação do escudo e giro
  fazendo um círculo com o mouse.
- 🎵 **Ocarina no teclado:** W/A/S/D e Q, ou o botão esquerdo para a nota A.
- 💬 **Tecla Chat própria (F):** conversar, abrir, ler, guardar e mergulhar sem rolar sem querer.
- 🎨 **Ícones de botão combinando,** com packs HD opcionais (inglês, ou português incluindo a tela de título).
- 🖥️ **Vários formatos de janela:** 4:3, widescreen, ultrawide e *Advanced Resolution* entraram nos testes.

> **Situação:** projeto de fã em fase de testes. Para o **Ship of Harkinian 9.3.2** oficial é uma DLL pronta:
> [**como instalar**](#instalar-no-ship-of-harkinian-932-oficial). Nenhum arquivo do jogo está incluído.

## Instalar no Ship of Harkinian 9.3.2 oficial

É preciso a versão oficial para Windows do Ship of Harkinian **9.3.2**, já configurada com a sua cópia do jogo.

1. Feche o jogo e faça uma cópia da pasta dele.
2. Baixe o [**SoH Mod Loader**](https://github.com/Buloque/soh-mod-loader/releases/latest) e extraia ao lado do `soh.exe`.
3. Baixe o [**Vanilla Mouse/Keyboard**](https://github.com/Buloque/vanilla-mouse-keyboard/releases/latest) (`VanillaMouseKeyboard-0.5.1-SoH-9.3.2.zip`) e extraia na mesma pasta.
4. Abra o `soh.exe` normalmente. A tela de título mostra "CLIQUE PARA INICIAR".

Se você usou um pacote de teste anterior, apague antes `plugins\10_VmkLauncher.dll` e a pasta `mods\vmk`.

**Como funciona.** O mod loader carrega `plugins\50_VanillaMouseKeyboard.dll`, que desvia na memória as funções do
jogo que o mod muda. O `soh.exe` não é alterado e nenhum outro programa é aberto. Funciona somente com o 9.3.2 oficial:
em outra versão ele avisa e o jogo abre sem o mod. Detalhes em [`dll/`](dll/).

No primeiro início, um teclado ainda no padrão do jogo passa para o padrão do mod; antes disso suas configurações são
copiadas para `shipofharkinian.json.antes-do-vmk`.

**Para remover,** apague a DLL e os dois arquivos `VanillaMouse*.o2r` em `mods\`. Para voltar as teclas e opções de
antes, troque o `shipofharkinian.json` por essa cópia. Os saves não mudam.

## Instalar no Ocarina Story Co-op 1.0.5

O [Ocarina Story Co-op](https://github.com/cranebeaker/ocarina-coop) é o fork de cranebeaker, um projeto separado e sem
vínculo com este mod. Ele tem a própria DLL: não use nele a do 9.3.2.

Siga os mesmos passos acima, mas baixe o `VanillaMouseKeyboard-0.5.1-CoOp-1.0.5.zip` no
[release](https://github.com/Buloque/vanilla-mouse-keyboard/releases/latest). Funciona somente com o co-op **v1.0.5**.

## Compilar o jogo a partir do código (alternativa)

Este caminho antigo compila o jogo inteiro a partir de um fork, sem o mod loader.

### O que é preciso

| Requisito | Observação |
|---|---|
| Windows 10 ou 11, 64 bits | Só o Windows 11 foi testado |
| [Visual Studio **2022** Community (instalador)](https://aka.ms/vs/17/release/vs_community.exe) | Marque **Desenvolvimento para desktop com C++**, com **MSVC v143** e um **Windows SDK**. Só o Visual Studio 2026 não funciona com os comandos abaixo |
| [Git](https://git-scm.com/download/win) | |
| [Python 3](https://www.python.org/downloads/) | Usado para gerar o `soh.o2r` |
| [CMake](https://cmake.org/download/) 3.26 ou mais novo | |
| 8 GB de RAM ou mais | |
| Cerca de 15 GB livres em disco | Um build Release do zero por estes passos ocupou cerca de 10 GB |
| Internet | A primeira configuração baixa as bibliotecas (pelo vcpkg) e pode demorar bastante |
| **Sua própria** ROM de *Ocarina of Time* | Uma versão [aceita pelo Ship of Harkinian](https://github.com/HarbourMasters/Shipwright#readme). Não peça ROMs aqui |

### Passo a passo

Ao instalar Git, Python e CMake, marque a opção que os **adiciona ao PATH**; depois abra um PowerShell novo e confira se
`git --version`, `python --version` e `cmake --version` respondem.

Abra o **PowerShell** em uma pasta vazia e de caminho curto (por exemplo `C:\Dev`) e rode cada bloco em ordem. No PC de
teste (4 threads) os passos 1 e 2 levaram cerca de 30 segundos, e os três comandos `cmake` do passo 3 cerca de 37
minutos no total (cerca de 11 no primeiro, que também baixa e compila as bibliotecas).

**1. Baixe o código do jogo em que o mod se baseia** (o fork [`ocarina-coop`](https://github.com/cranebeaker/ocarina-coop),
num commit fixo):

```powershell
git clone https://github.com/cranebeaker/ocarina-coop.git ShipMouse
```

```powershell
git -C ShipMouse checkout 7b912675f2e0627fb5c9a7e4a5ae937e574160f1
```

```powershell
git -C ShipMouse submodule update --init --recursive
```

**2. Baixe o mod e aplique:**

```powershell
git clone https://github.com/Buloque/vanilla-mouse-keyboard.git
```

```powershell
powershell -ExecutionPolicy Bypass -File .\vanilla-mouse-keyboard\scripts\apply-patches.ps1 -ShipSource .\ShipMouse
```

Devem aparecer duas linhas `OK:`, uma para cada patch. Se o script parar com um erro, recomece de uma cópia limpa
(passo 1).

**3. Compile:**

```powershell
cd ShipMouse
```

```powershell
cmake -S . -B build/x64 -G "Visual Studio 17 2022" -T v143 -A x64
```

```powershell
cmake --build build/x64 --target GenerateSohOtr --config Release
```

```powershell
cmake --build build/x64 --target soh --config Release
```

O `GenerateSohOtr` cria o `soh.o2r`, que leva os ícones de mouse do mod. Não reaproveite o `soh.o2r` de outro build.

**4. Jogue:**

1. Vá até `ShipMouse\x64\Release`. Mantenha juntos o `soh.exe`, o `soh.o2r` e a pasta `assets`.
2. Para reconhecer melhor os controles, copie também para lá o `ShipMouse\build\x64\gamecontrollerdb.txt`.
3. Abra o `soh.exe`. Na primeira vez, aponte a sua ROM para ele criar o `oot.o2r`.
4. O fork em que o mod se baseia mostra um painel **Zelda Online** ao abrir, até você desativá-lo. Para jogar offline,
   aperte **Esc**, vá em **Network > Zelda Online** e clique em **Disable** (a escolha fica salva).
5. Clique para iniciar. A tecla **Esc** abre o menu do Ship.

> **Já usa o Ship of Harkinian?** Deixe este build numa pasta própria e faça backup dos saves e do
> `shipofharkinian.json` antes de copiar qualquer coisa para ele. Saves de outros builds não foram testados.

### Ícones em HD (opcional)

Copie **um** destes para a pasta `mods` do jogo e mantenha *Alt Assets* ligado (a tecla **Tab** liga e desliga):

| Pack | O que faz |
|---|---|
| `pack/VanillaMouseHD.o2r` | Ícones de mouse em HD, "Decide / Cancel" |
| `pack/VanillaMouseHD-PtBr.o2r` | Ícones em HD, "Decidir / Cancelar" e "CLIQUE PARA INICIAR" no título |

Para desativar, tire o arquivo ou desligue no Mod Menu.

### Atualizar ou remover

O mod é compilado dentro do jogo. Para atualizar, baixe uma cópia limpa do código (passo 1) e aplique os patches novos;
para remover, volte a usar a sua pasta anterior do Ship of Harkinian.

## Controles

| Mouse | Nos menus | No jogo |
|---|---|---|
| Mover | Apontar e destacar | Câmera e mira; troca de alvo com o Z travado |
| Botão esquerdo | Confirmar | Espada (B). Faça um círculo e clique para o giro |
| Botão direito | Voltar (fecha a pausa) | Escudo (R). Mova segurando para inclinar. Mirando na Epona: Return, que também cancela a flecha puxada |
| Roda | Troca a página da pausa | |

| Teclado (padrão) | Ação |
|---|---|
| W A S D | Andar |
| F | Chat: A sem rolar |
| X ou Ctrl | A |
| C | B |
| Espaço | Mirar (Z) |
| R / Q | R / L |
| E | Start (pausa) |
| N, 1, 2, 3 | C cima, C esquerda, C baixo, C direita |
| T, G, V, H | D-pad cima, baixo, esquerda, direita |
| Ocarina: W A S D, Q | C cima, C esquerda, C baixo, C direita, A (o botão esquerdo também toca A, o direito para) |
| Esc | Menu do Ship |

Esses são os padrões de um **perfil novo**. Se você já tem controles salvos, suas teclas são mantidas (só o F/Chat e o
D-pad esquerdo podem mudar, e teclas de nota da ocarina que faltem são adicionadas); para ter este layout, restaure os
mapeamentos do teclado no editor de controles.

As teclas podem ser trocadas no editor de controles. Opções úteis lá: **Enable Mouse Controls**, **Chat Key (F) Can
Roll** e **Customize Ocarina Controls** (o modo antigo, com tom pelo mouse).

### Ajustes que o mod faz sozinho

Na primeira vez que roda, mesmo num perfil já existente, o mod liga o Free Look, a mira pelo analógico direito e o
movimento em primeira pessoa, e desliga as inversões de mira, escudo e câmera e a centralização automática em primeira
pessoa. *Customize Ocarina Controls* vem desligado (perfis de uma versão anterior deste mod têm a opção desligada uma
vez). Em perfis existentes, o D-pad esquerdo do teclado também passa para **V**, liberando o **F** para o Chat (só se
você ainda usava os padrões antigos).

## O que não foi testado

- **ROMs PAL:** a tela de nome PAL nunca foi executada.
- As faixas de dicas em **alemão, francês e japonês** nunca foram vistas no jogo (só as em inglês e português).
- **Linux, macOS** e qualquer plataforma além do Windows 11.
- **Boss Rush completo** com lutas reais até os créditos (só o fluxo foi exercitado).
- **Compilar o jogo inteiro com os patches do 9.3.2** por estas instruções: elas são para o fork e o commit
  acima. Os patches do 9.3.2 foram usados para gerar a DLL.
- **Estas instruções num PC novo:** foram seguidas do download até o jogo numa pasta vazia, num PC que já tinha
  Visual Studio Build Tools 2022, Git, Python e CMake. O build Release gerado criou o `oot.o2r` a partir de uma ROM
  USA (Rev 2), foi jogado brevemente e funcionou (a maior parte dos testes usou o build Debug).
- As funções de **co-op online** do fork, o **Randomizer** e o **Master Quest** junto com o mouse.
- Minijogos como a pesca não têm tratamento especial de mouse: usam os controles normais.

## Erros conhecidos e possíveis

- Numa janela alta, de 700x1000, o jogo travou ao abrir em 3 de 6 tentativas (assertion do `imgui`, causa desconhecida,
  vista com o lançador de testes).
- Em uma de duas medições, clicar na seta da prateleira da loja não fez som.
- Com a fonte clássica, o "CLICK TO START" em inglês fica com o espaçamento um pouco irregular.
- Usar os dois packs HD ao mesmo tempo não é suportado: escolha um.
- Com um `soh.o2r` antigo (sem as texturas do mod), a faixa de dicas do File Select pode aparecer corrompida.
- Packs de textura ou tradução que troquem os mesmos ícones podem sobrepor as dicas do mod.
- Preferências de teclado ou câmera podem mudar por causa dos ajustes automáticos acima.

## Achou um problema? Abra uma issue

Qualquer coisa, seja erro, dúvida ou ideia: é só
[**abrir uma issue**](https://github.com/Buloque/vanilla-mouse-keyboard/issues/new/choose). Pode escrever em português ou
inglês. Ajuda muito informar a versão do Windows, o tamanho da janela ou resolução, os mods instalados, o que você fez, o
que aconteceu, e anexar uma captura ou o arquivo da pasta `logs` do jogo. **Nunca anexe ROMs nem o `oot.o2r`.**

## Para desenvolvedores

A organização dos patches, os scripts de exportação e a ponte de testes opcional estão em
[docs/DEVELOPMENT.md](docs/DEVELOPMENT.md). O histórico está no [CHANGELOG.md](CHANGELOG.md) e em [docs/](docs/).

## Licença e créditos

- **Código escrito para o mod** e documentação: [MIT](LICENSE).
- **Ícones e faixas de dicas** feitos para o mod: [CC BY-NC 4.0 com permissão extra para projetos Ship](ASSETS-LICENSE.md),
  no modelo da licença de recursos do Ship of Harkinian.
- **Código do Ship e dos forks, libultraship e o jogo** continuam com seus donos: veja [NOTICE.md](NOTICE.md).

Agradecimentos à Harbour Masters, aos autores dos forks usados como base e ao libultraship: veja [CREDITS.md](CREDITS.md).

*Projeto de fã não oficial, sem vínculo nem endosso da Nintendo ou da Harbour Masters. The Legend of Zelda e Ocarina of
Time são marcas da Nintendo. Você precisa da sua própria cópia do jogo, obtida legalmente.*
