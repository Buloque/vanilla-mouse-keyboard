# Escopo do mod (o que "100%" cobre)

Decidido em 2026-11-28. Estado de cada teste: [`STAGE3_TEST_MATRIX.md`](STAGE3_TEST_MATRIX.md).

## Dentro do escopo: mouse e teclado funcionam e são testados

- Título e logos.
- File Select: arquivos, copiar, apagar, opções, escolha de quest, tela de nome (NTSC; PAL portada e não testada).
- Menu de pausa: todas as páginas, salvar, arrastar item para os botões C.
- Game Over.
- Diálogos com escolha e lojas.
- Boss Rush (menu).
- Gameplay: câmera, mira, ataque e defesa nos botões do mouse, tecla F (Chat).

## Fora do escopo: sem tratamento específico de mouse

- Créditos (clique não pula, por decisão).
- Scene Select e demais telas de depuração.
- Pesca e outros minijogos: valem só os controles normais de gameplay.
- Menu do Ship (tecla Esc): usa o mouse próprio do Ship; o mod apenas não deixa o clique passar para o jogo.
- Configurações do Randomizer: o mod cobre só os itens do menu no File Select.

Um pedido para alguma tela desta segunda lista é uma funcionalidade nova, não um defeito.

## Verificação pendente

- Escudo e giro pelo movimento do mouse (corrigidos na 0.3.3): confirmados pelo autor com mouse físico.
- O que continua sem teste está na seção "O que não foi testado" do [README](../README.pt-BR.md).
