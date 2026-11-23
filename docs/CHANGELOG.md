# Atualizações — Mouse Mod para OcarinaStoryCoop v1.0.5

Atualizações numeradas para rastrear o que foi pedido, implementado e validado. “Concluído pelo usuário” significa que o usuário confirmou o comportamento; “parcial” ou “pendente” não deve ser tratado como pronto.

## Atualizações

### 020 — Entrada sem foco e teste MCP

- Implementada uma ponte de memória compartilhada entre as ferramentas locais do MCP e o jogo para enviar posição do ponteiro, cliques, teclas/texto e roda sem ativar a janela nem mover o cursor global do Windows.
- O jogo agora consulta teclado físico e captura adaptativa levando em conta se sua janela está em primeiro plano; a câmera recebe o delta da ponte de teste.
- MCP local ampliado para sete ferramentas, incluindo digitação de texto. A primeira checagem mostrou uma incompatibilidade de carregamento do assembly no Windows PowerShell, corrigida na atualização 021.
- Build Release concluído e instalado em `soh.exe`, `mouse-mod-source/soh.exe` e `mouse-mod-source/soh-mouse-update.exe`; hashes coincidem. Backups `*.backup-update-020-20261115` preservam as versões substituídas.
- Estado: **compilado e instalado; testes em jogo sem foco pendentes**, inclusive título/logos, menus, teclado C/c/Backspace e gameplay/câmera.

### 021 — Eventos MCP persistentes até consumo

- Cliques esquerdo/direito e roda do MCP agora permanecem pendentes até um handler do jogo lê-los, evitando perda quando a atualização do mouse ocorre depois da lógica do menu.
- A fila de digitação só avança quando o handler de nome de save consome cada caractere, evitando perda entre quadros.
- Corrigido o carregamento de `System.IO.MemoryMappedFiles` no helper PowerShell para que `noFocusTestBridgeReady` reflita a ponte real.
- Build Release instalada nos três executáveis; SHA-256 coincidente (`957E404A47EE3D36216658C1451B830699EE673C96993F4A56716F5C38326BC2`). Backups 021 preservam os executáveis da versão 020.
- Estado: **compilado e instalado; validar clique persistente no título e nos menus sem foco, digitação e movimento da câmera**.

### 022 — Pular a demo do título sem save

- `EnMag_Update` agora trata também `fileNum=0xFF` como demo/título sem arquivo ao receber clique esquerdo; inicia a transição diretamente para Select File, sem exigir um segundo clique depois que o logo aparece.
- Estado: **compilado e instalado nos três executáveis (SHA-256 idêntico: `EFA1A763201D2143CC99840A377958AFA4202604349749EAB732F9A9A2B25C3A`); validar um clique desde a demo inicial**.
- Backups da atualização 021 preservados como `*.backup-update-022-20261115`.

### 001 — Mouse no Select a File

- Seleção de arquivos e navegação nos menus Copy, Erase e Options, incluindo submenus.
- Estado: **confirmado pelo usuário**, com pendências específicas de Erase/feedback listadas nas atualizações 005 e 006.

### 002 — Teclado na entrada de nomes

- Digitação por teclado físico e Backspace pela tecla correspondente à seta para a esquerda na tela.
- Estado: **confirmado pelo usuário**.

### 003 — Destaque e voltar

- Destaque de seleção acompanhando o ponteiro e botão direito para voltar.
- Estado: **implementado; validar em todas as telas**.

### 004 — Quest e confirmação de save

- Suporte à tela especial de seleção de quest e à confirmação “Open this file?” ao abrir um save.
- Estado: **pendente de validação em jogo**.

### 005 — Randomizer e Boss Rush

- Controles por mouse nas opções do Randomizer e Boss Rush; roda do mouse para rolar o menu vertical do Boss Rush.
- Estado: **parcial**, conforme o usuário; validar direção para cima/baixo e todos os itens.

### 006 — Sons, destaque e Erase

- Som ao passar pelas opções, estado visual selecionado em Options e acerto da área clicável de Erase.
- Estado: **parcial**; o usuário relatou ausência de som/destaque em Options e Erase sem funcionar.

### 007 — Start e logos iniciais

- Clique esquerdo em “PRESS START”: **confirmado pelo usuário**.
- Pular as logos/cutscenes iniciais: **pendente**; o usuário informou que essas telas não foram puladas.

### 008 — Isolamento da interface Ship

- Impedir que entrada de mouse no menu/configurações do Ship selecione opções do jogo ao fundo.
- Estado: **não implementado**, conforme o usuário.

### 009 — Captura adaptativa do cursor

- Uma opção combina controles de mouse com captura automática apenas durante gameplay, liberando o cursor em menus, inventário/pausa, cutscenes e Ship UI.
- Estado: **não implementado conforme solicitado**; a UI anterior tinha controles separados e a regra adaptativa ainda precisa de validação.

### 010 — Defaults do mod

- Enable Mouse Controls e Free Look ativos por padrão quando não houver preferência salva.
- Estado: **definido no código; validar em configuração limpa e na cópia funcional do usuário**.

### 011 — Resolução e tradução

- Converter coordenadas considerando proporção 4:3/letterboxing e acomodar layouts/textos de traduções.
- Estado: **parcial**; o menu de arquivos já usa mapeamento centrado 4:3, demais telas/traduções pendentes de validação.

### 012 — Graphify e memória do projeto

- Instalar Graphify no projeto, manter o grafo sincronizado e registrar as atualizações nesta lista numerada.
- Estado: **Graphify instalado e grafo inicial gerado**; reexecutar `graphify update .` depois de cada mudança de código.

### 013 — Arrastar e equipar itens

- Mouse para arrastar/equipar itens durante inventário/gameplay.
- Estado: **planejado e aguardando instruções detalhadas do usuário**; não iniciar implementação até recebê-las.

## Regra de versões

Cada nova alteração recebe o próximo número, descreve arquivos/função afetados, status de implementação e evidência de validação. Atualize também `MEMORIA_DO_PROJETO.md` e execute `graphify update .` após mudanças no código.

### 014 — Prioridade da tecla C na entrada do nome

- Corrige o conflito em que o C físico também podia chegar como botão B do controle virtual e acionar apagar/voltar antes de inserir c ou C.
- Ao detectar uma letra física válida, remove BTN_B da borda de pressionamento antes de confirmar BTN_A.
- Arquivo: source/soh/src/overlays/gamestates/ovl_file_choose/z_file_nameset_NES.c, sincronizado em source/soh e no checkout de compilação.
- Estado: **implementado; aguardando validação no jogo para C maiúsculo e minúsculo**.
- Compilação Release concluída. soh.exe do jogo e ambos os executáveis do pacote apontam para a mesma build; executáveis anteriores preservados em backups backup-update-014-20261115 (jogo) e backup-20261115-014 (pacote). Build não alterou o backup de referência das 02:19.

### 015 — Diagnóstico de captura e câmera

- O log existente não informa captura, estado dos menus, delta do mouse nem entrada recebida pela câmera.
- Adicionados registros apenas quando a política de captura muda, amostras de delta em intervalos de 120 quadros e registros limitados quando a câmera em terceira pessoa recebe movimento.
- Fontes sincronizados no projeto, no pacote e no checkout de compilação.
- Compilação Release concluída e instalada como `soh.exe` no projeto e no pacote. Builds anteriores preservadas em backups `backup-update-015-20261115` e `backup-015-20261115`.
- Resultado do log: ao abrir o Ship UI, registrou `shipUi=true` e `captured=false`; no file select, `gameplay=false`. A captura ficou ativa por cerca de 54 ms antes de o Ship UI ser detectado novamente, sem tempo para uma amostra de câmera.
- Estado: **diagnóstico confirma detecção do overlay; falta validar clique bloqueado no fundo e movimento da câmera durante gameplay contínuo**.

### 016 — Alt para liberar o cursor e rastreamento de cliques

- Segurar Alt libera temporariamente a captura; ao soltar, a política volta a capturar somente se gameplay estiver ativo e o Ship UI estiver fechado.
- Os logs passam a separar menu/menubar, popup e `WantCaptureMouse`, além de registrar se cliques chegam à tela de arquivos ou ao título e suas coordenadas.
- Compilação Release concluída e instalada no diretório do jogo e no pacote. Build 015 e executáveis anteriores preservados em backups `backup-update-016-20261115` e `backup-016-20261115`.
- Estado: **Alt e diagnóstico de clique instalados; aguarda teste em jogo**.

### 017 — Corrigir falso positivo de captura ImGui

- O log da tentativa 016 mostrou cliques bloqueados somente porque `WantCaptureMouse=true`, mesmo com menu e popup do Ship fechados.
- A detecção agora identifica quando a janela sob o ponteiro é a janela principal do jogo e ignora esse sinal genérico nesse caso; menus, popups e janelas do Ship continuam bloqueando entrada para o jogo.
- Compilação Release concluída e instalada no diretório do jogo e no pacote. Build 016 e executáveis anteriores preservados em backups `backup-update-017-20261115` e `backup-017-20261115`.
- Estado: **correção instalada; aguarda confirmação do clique no menu inicial**.

### 018 — Restaurar teclado e avanço das logos

- A captura de teclado do ImGui agora ignora o falso positivo da janela principal do jogo, preservando o bloqueio quando menus ou popups reais do Ship estão ativos.
- O clique esquerdo fica disponível para todos os handlers durante o quadro, evitando que uma chamada consuma o evento antes do handler das logos ou da tela inicial.
- O log identifica quando a digitação é aceita/bloqueada e quando o clique ou controle aciona o pulo da logo, sem registrar o texto digitado.
- Compilação Release concluída e instalada no diretório do jogo e no pacote; versões anteriores preservadas em backups numerados 018.
- Estado: **aguarda confirmação do teclado e do pulo das logos em jogo**.

### 019 — Classificar telas, liberar intro/demo e calibrar Options

- A política adaptativa agora nomeia os estados Ship UI, seletor de arquivo, título/transição, demo/sem save, menu interno, cutscene e gameplay; a captura só fica ativa em gameplay e o log registra as transições.
- O ator de abertura agora aceita clique quando o jogo está no estado especial sem save (`0xFEDC`) e envia a sequência de título/demo ao seletor de arquivos.
- As quatro áreas de áudio em Options foram realinhadas aos centros dos rótulos exibidos e limitadas à largura de cada rótulo; o log registra opção e coordenadas lógicas no hover.
- Criado MCP local com seis ferramentas para estado/log, captura de tela, mover/clicar, teclado e roda do mouse. Foi registrado no `config.toml` local; requer reiniciar o Codex para carregar as ferramentas.
- Estado: **fontes implementadas; compilação e verificação do MCP em andamento; validar intro e hitboxes em jogo**.
