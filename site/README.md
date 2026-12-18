# Tempo Continuum

Site do Tempo Continuum: notícias, perfis de políticos, casos, streaming (documentários e vídeos do YouTube), dossiês, cursos com biblioteca e ferramentas de tecnologia cívica.

O site roda localmente para edição (veja "Rodar no computador") e é publicado como site estático (veja "Publicar o site"). O endereço antigo no GitHub Pages era https://tempocontinuum.github.io/tempocontinuum/.

## Como lançar matérias

Com o servidor local rodando (`python scripts/servidor.py`), abra http://localhost:8000/editor/ em qualquer navegador deste computador. O editor é próprio do site. Na lateral ficam as coleções (Matérias, Dossiês, Meta-dossiês, Publicações, Políticos, Casos, Vídeos, Curtos e Votações), com a contagem de cada uma; ao escolher uma, os itens aparecem em cartões, com a foto ou a capa, uma busca e o botão **+ Novo**. Clicar num cartão abre o formulário de edição (o botão **←** volta para os cartões). O editor sugere as tags e subtags que já existem, reduz as fotos ao enviar e mostra a prévia do texto enquanto você escreve. Cada matéria é gravada como um arquivo Markdown em `conteudo/noticias/`, e o servidor atualiza o índice sozinho. Não há etapa de revisão: salvou, aparece no site.

O botão **Arquivo Markdown** mostra e permite editar o arquivo inteiro, como ele fica gravado.

## Editor público: matérias e correções enviadas por qualquer pessoa

O editor (pasta `editor/`) também é publicado com o site, em **modo público** (`scripts/publicar.py` liga o modo na cópia publicada). É o mesmo editor da equipe, com as mesmas telas, mas não grava nada: lê os itens dos arquivos do site e, no botão **Enviar para revisão**, abre uma **issue** no GitHub com a proposta pronta. Basta uma conta no GitHub; não precisa de fork nem de pull request. Nada vai ao ar sozinho.

- Entradas no site: "Editor" no menu e no rodapé, "Propor uma matéria" em Notícias e no fim de cada matéria (abre `editor/#noticias/novo`) e "Propor correção" em cada matéria (abre a matéria no editor).
- A issue traz um marcador escondido (`<!-- tc-proposta {...} -->`, com o tipo, o endereço do arquivo e se é novo) e o arquivo Markdown inteiro num bloco ` ````markdown `. "Propor remoção" abre uma issue só com o marcador e o motivo.
- Texto curto vai preenchido pelo link. Texto longo vai por copiar e colar na caixa da issue: o editor mostra o passo a passo.
- Foto de matéria: quem propõe pode arrastar a imagem para a caixa da issue. Se o campo `foto` estiver vazio, a primeira imagem anexada vira a foto da matéria (é baixada para `imagens/materias/`). Imagens anexadas dentro do texto também são baixadas.
- No modo público não há envio de imagens pelo editor, PDF de dossiês, importação do e-Cidadania nem Mapas do Movimento. O Gerador de imagens funciona nas matérias já publicadas, mas fotos de outros sites só abrem se o site de origem permitir; senão, baixe a foto e abra-a no gerador.
- Para testar o modo público no computador: `http://localhost:8000/editor/?publico=1`.

**Para revisar:** abra a aba **Issues** do repositório no GitHub e leia a proposta. Se precisar de ajuste (data da publicação, `destaque`, um erro no texto), edite a própria issue (menu `…` › **Edit**) ou peça a quem enviou. Para publicar, ponha o rótulo **`aprovar`**: a Action `.github/workflows/propostas.yml` (na raiz do repositório) grava o arquivo, refaz os índices, faz o commit no `main` com quem propôs como autor, publica o site, comenta na issue e a fecha. Para recusar, feche a issue com um comentário.

- Vale o texto da issue no momento em que o rótulo é posto: aprove logo depois de ler (e confira se ela não foi editada depois, no "edited" do topo).
- A Action só escreve em `site/conteudo/<tipo>/<id>.md` (e em `site/imagens/materias/`), confere o tipo e o endereço do arquivo e não sobrescreve uma matéria existente com uma proposta de matéria nova (o novo arquivo ganha `-2`). Uma correção só é aplicada se o arquivo ainda existir.
- Se algo der errado (texto cortado ao colar, imagem que não baixa), a Action explica numa resposta na issue e tira o rótulo; corrija a issue e ponha `aprovar` de novo.
- Só quem tem permissão de triagem ou escrita no repositório consegue pôr rótulos: é isso que impede alguém de aprovar a própria proposta.

Uma vez só, no GitHub: crie o rótulo `aprovar` (**Issues › Labels › New label**) e confira que as Issues estão ligadas (**Settings › General › Features › Issues**). O repositório usado nos links fica em `GITHUB`, no começo de `editor/editor.js`.

## Citações com nota numerada, como na Wikipédia

Em qualquer texto em Markdown (matérias, dossiês, votações), uma fonte pode ser citada com uma nota: `[^1]` logo depois do trecho e, numa linha à parte no fim do texto, `[^1]: [Título da matéria — Veículo, 4 out. 2026](https://…)`. Na página, a nota vira um [1] pequeno e clicável que leva à lista "Referências" no fim do texto; a seta ↑ volta ao ponto da leitura (com "a", "b"… quando a mesma fonte é citada mais de uma vez).

- No editor, o botão **[1] Fonte** (ou Ctrl+Shift+F) pergunta a fonte, põe a nota no cursor e a definição no fim do texto. Colar título e link juntos ("Título — Veículo, data https://…") já vira um link. Para citar de novo uma fonte, responda só com o número dela.
- O rótulo pode ser qualquer palavra (`[^ibge]`). Na página, as notas são numeradas pela ordem em que aparecem no texto, então o número mostrado pode ser diferente do rótulo escrito.
- Uma nota citada sem definição aparece como "Fonte ainda não informada"; uma definição que ninguém cita também entra na lista, no fim.

## Onde fica cada coisa

- `*.html` e `js/runtime.js`: as páginas do site.
- `conteudo/noticias/*.md`: uma matéria por arquivo Markdown. O cabeçalho entre linhas `---` guarda título, data, tags, foto etc.; o texto vem embaixo. A página `materia.html?id=<arquivo>` mostra a matéria. A foto principal aparece sempre recortada: em 3:2 na matéria e nos cartões da Home e de Notícias, em 16:9 no destaque da Home. O campo opcional `recorte: "X Y Z"` (posição horizontal e vertical em %, zoom em %) escolhe a parte que fica à vista; no editor, ele é ajustado com os controles e arrastando a foto nas prévias (`js/recorte.js`).
- `conteudo/politicos/*.md`: uma ficha por arquivo Markdown. O cabeçalho guarda os dados, selos e eleições; o texto tem uma seção `## ` para Resumo, Trajetória, Atuação, Posições declaradas, Controvérsias e processos e Fontes. A página `ficha.html?id=<arquivo>` monta a ficha.
- `js/markdown.js`: lê e grava esses arquivos (usado pelas páginas e pelo editor). O formato completo está descrito no começo dele.
- `dados/contatos/NN.json`: os contatos de `dados/parlamentares.json` divididos em 64 partes por `scripts/gerar-indice.py`; a ficha de um parlamentar baixa só a sua parte (uns 15 KB).
- `dados/noticias.json`, `dados/politicos.json` e `dados/votacoes.json`: índices gerados por `scripts/gerar-indice.py`. A Home e a página Notícias leem o primeiro; a página Políticos, o segundo; a página Votações, o terceiro (que já traz a descrição de cada votação). O mesmo script grava `dados/politicos-nomes.json`, um índice leve (id, nome e se é parlamentar em exercício, cerca de 90 KB) que a Matéria usa para ligar nomes às fichas e a página Sobre usa para contar parlamentares, sem baixar o `politicos.json` inteiro (mais de 800 KB).
- `conteudo/votacoes/*.md`: uma votação do e-Cidadania por arquivo. O cabeçalho guarda os dados da consulta, o placar e a `recomendacao` (`sim` ou `nao`); o texto é a nossa descrição.
- `scripts/ecidadania.py`: lê uma consulta pública do e-Cidadania (o editor usa pelo servidor local).
- `conteudo/videos/*.md`: um vídeo do YouTube por arquivo (só cabeçalho: `titulo`, `criador`, `link`, `capa`, `data`). Indexado em `dados/videos.json`, que a parte "Vídeos do YouTube" de `streaming.html` lê.
- `conteudo/curtos/*.md`: um vídeo curto por arquivo (cabeçalho com `titulo`, `link`, `plataforma`, `criador`, `data`, `capa` e `tags`; o texto, opcional, é a descrição). Indexado em `dados/curtos.json`, que `curtos.html` (Recursos › Repositório de Vídeos Curtos) lê.
- `conteudo/arquivo/*.md`: um link do Arquivo por arquivo (cabeçalho com `titulo`, `link` original, `copia` preservada, `formato`, `origem`, `data`, `arquivado` e `tags`; o texto, opcional, é a descrição). Indexado em `dados/arquivo.json`, que `arquivo.html` (aba Arquivo) lê.
- `imagens/materias/`, `imagens/politicos/`, `imagens/videos/` e `imagens/curtos/`: fotos e capas enviadas pelo editor. As pastas que ainda não existem são criadas no primeiro envio.
- `imagens/compartilhar.png` (1200×630): a imagem que aparece quando um link do site é compartilhado (WhatsApp, redes sociais). `logos/logo-escuro.png` é o ícone da tela inicial do celular.
- `editor/`: o editor de matérias e fichas (`index.html`, `editor.js`, `editor.css`). Ele grava pelos endereços `/api/...` do servidor local, que só aceitam pedidos do próprio computador.
- `editor/mapas/`: os Mapas do Movimento, só neste computador. A pasta está no `.gitignore` (não vai para o GitHub), fica fora do site publicado e o editor online recusa gravar nela. Para usar em outro computador, copie a pasta à mão.
- `editor/gerador.js`: o Gerador de imagens, que fica no editor. Aparece só em matérias já publicadas (o editor confere no índice `dados/noticias.json` do site no ar, em https://tempocontinuum.la.tec.br/) e se preenche sozinho com título, editoria, foto e link da matéria, que vão no rodapé e no QR code. Monta a imagem no navegador. Fotos de outros sites passam pelo servidor local (`/api/imagem-externa`), porque o navegador não deixa desenhar imagem de outro site; no editor publicado, sem servidor, o gerador tenta abri-las direto. Os formatos e as áreas de cada um ficam em `dados/layouts-imagens.json`. A logo das imagens é `logos/logo-imagem.svg`: o logo escuro recortado em círculo, como aparece no site, com tamanho fixo. O desenho é feito por um motor em Rust compilado para WebAssembly (`js/motor/`; o código-fonte fica fora do site, em `../motor-imagens/`).
- `projecao-de-pais.html` e `js/projecao-dados.js`: a ferramenta Projeção de País (Recursos), um mapa de blocos flutuantes com as propostas do documento "Propostas unificadas". Cada proposta, no arquivo de dados, traz título, descrição, origem (L, M, J), manchete, motivo, como fazer, o que traz de bom e os ids das propostas com que se liga. Um link direto abre uma proposta: `projecao-de-pais.html#escala6x1`.
- `curso.html?id=<curso>`, `js/academia.js` e `conteudo/cursos/<curso>.md`: a Academia interativa (protótipo), no estilo da Khan Academy. Cada curso é um arquivo Markdown com unidades, aulas, habilidades e exercícios (múltipla escolha, verdadeiro ou falso, ordenar e associar), marcados por linhas que começam com `@`; o formato completo está no começo de `js/academia.js`. A página mostra a visão geral com o próximo passo recomendado, as aulas, as práticas, o teste de cada unidade, o desafio do curso, a revisão espaçada, o mapa de habilidades e o progresso. O progresso fica só no navegador (localStorage), com botões para baixar e carregar. Todos os cursos com página têm versão interativa: `greve`, `movimento-estudantil`, `defesa-pessoal`, `musculacao` e `marxismo`. Os cartões da Home, de Cursos e da Livraria levam a ela; a página antiga de cada curso continua como "versão de leitura" (campo `leitura` no cabeçalho). Os cursos estão marcados como prova de conceito gerada por IA: na faixa do topo e na capa de `curso.html`, nos cartões e no topo das páginas de leitura.
- `js/tags.js`: tags com subtag ("violência/contra indígenas"), usadas por Home, Notícias, Matéria e Casos.
- `scripts/servidor.py`: servidor local que refaz os índices sozinho.
- `compose.yaml`: alternativa para servir a pasta com nginx no Docker (`docker compose up`, em http://localhost:1111). Escuta só em 127.0.0.1 e, pela configuração `scripts/nginx-local.conf`, não entrega `local/`, `scripts/`, os Mapas do Movimento nem a documentação. Serve os arquivos estáticos: o editor abre, mas não grava (não há as rotas `/api/...`), e os índices não são refeitos.
- `scripts/publicar.py`: monta a versão publicável do site em `_site/` (veja "Publicar o site").
- `../.github/workflows/publicar-site.yml` (na raiz do repositório): publicação no GitHub Pages, usando `scripts/publicar.py`.

## Como lançar ou editar fichas de políticos

No editor, abra **Políticos** e crie uma ficha nova ou edite uma existente. Como as matérias, a ficha é gravada direto em `conteudo/politicos/`. Toda informação precisa estar nas fontes da ficha. O link "Ver histórico de edições" de cada ficha mostra todas as mudanças feitas nela.

### Fichas-esqueleto: todos os parlamentares em exercício

Todo deputado federal, senador e deputado estadual ou distrital em exercício tem ficha na Wiki. Elas são criadas por

```
python scripts/esqueletos-politicos.py            # cria as que faltam
python scripts/esqueletos-politicos.py --simular  # só mostra o que faria
```

a partir de `dados/parlamentares.json` (ver "Parlamentares" abaixo). Cada esqueleto traz nome, partido, estado, casa, foto oficial, a página oficial como fonte e o campo `parlamentar` (`camara-<id>`, `senado-<id>` ou `estadual-<id>`), que liga a ficha aos contatos: a página da ficha mostra e-mail, telefone, gabinete e redes lidos na hora de `dados/parlamentares.json` e o botão "Ver no plenário". Os textos são neutros quanto a gênero ("Mandato no Senado Federal pelo Acre"), porque os dados oficiais não informam.

- Enquanto a ficha não tiver a seção **Resumo** escrita, ou tiver `incompleta: true` no cabeçalho (caixa "Ficha incompleta" no editor), a Wiki a mostra como "Ficha em construção" (o índice marca `completa: false`). Na lista, as completas vêm primeiro, depois as que já têm texto e por último os esqueletos. Para completar, escreva as seções com fontes e desmarque "Ficha incompleta".
- Filtros da Wiki: **Situação** (Em exercício, Eleitos aguardando posse, Ex-ocupantes, Nunca eleitos), **Cargo eletivo que ocupa, ocupou ou vai ocupar** (Presidentes, Governadores, Vice-governadores, Senadores, Deputados federais, Deputados estaduais e distritais, Prefeitos, Vereadores) e **Perfil**. Situação e cargo valem juntos para o mesmo cargo: "Ex-ocupantes" + "Governadores" mostra quem já foi governador.
- Também há filtro por **Partido** (as siglas são unificadas: PODE e Podemos, PC do B e PCdoB, "S/Partido" vira "Sem partido") e por **Estado**. Acima dos filtros, as abas **Mapa do Brasil** (a cor de cada estado mostra quantas fichas ele tem com os filtros escolhidos; clicar filtra pelo estado) e **Plenário** (Câmara, Senado ou uma Assembleia, com as cadeiras das fichas ligadas a mandatos em exercício; passar o mouse mostra quem é, clicar abre a ficha, a legenda filtra pelo partido e as cadeiras fora dos filtros ficam apagadas). O desenho do plenário é o mesmo da página Parlamentares e fica em `js/plenario.js`.
- Os filtros vêm do campo `cargos` da ficha (seção "Cargos eletivos" no editor: cargo, local, situação `atual`/`eleito`/`ex` e período), mais o mandato de parlamentar ligado pelo campo `parlamentar` (em exercício enquanto estiver em `dados/parlamentares.json`, encerrado quando sair). Quem nunca teve cargo eletivo fica sem `cargos` e é classificado pelo campo `perfil` (seção "Perfil": candidato, dirigente partidário, ativista, comunicador, jornalista, jurista, empresário, cargo nomeado, militar, líder religioso, acadêmico, outro).

### Governadores

```
python scripts/governadores.py            # cria ou atualiza as fichas
python scripts/governadores.py --simular  # só mostra o que faria
```

Cria fichas para quem governou no mandato 2023–2026 e para quem foi eleito governador em 2026, a partir dos dados do TSE (candidaturas de 2022 e 2026 do Portal de Dados Abertos, guardadas em `../privado/tse/`, e resultados e fotos de resultados.tse.jus.br). Regras:

- Governador eleito em 2022 que se candidatou a outro cargo em 2026 renunciou (a lei exige) e o vice assumiu. O vice só entra como governador se ele mesmo não se candidatou a outro cargo; senão o script avisa para conferir à mão (foi o caso do Amazonas).
- Quem governa e foi reeleito (ou eleito, no caso do vice que assumiu) fica "em exercício" e "eleito para 2027–2030". Quem não foi reeleito fica como ex-governador, mesmo que o mandato só termine em 6 de janeiro de 2027. Quem foi eleito em 2026 sem governar hoje fica como "eleito".
- Também entram os outros cargos para os quais essas pessoas foram eleitas em 2026 (por exemplo, ex-governadores eleitos senadores).
- Ficha que já existe (de um senador ou deputado eleito governador) só ganha as linhas novas em `cargos`. Rodar de novo não duplica nada.
- Avisos que o script dá para conferir à mão: estados sem governador eleito em 2026 registrado no TSE (Roraima, por enquanto) e estados com eleição suplementar no ciclo 2022 (Roraima).
- Textos com gênero (Governadora, eleita) usam o gênero informado ao TSE.
- O script nunca sobrescreve uma ficha. Uma ficha escrita à mão para quem é parlamentar (mesmo nome e estado) só ganha a linha `parlamentar:`.
- Rode de novo depois de atualizar os contatos (`scripts/parlamentares.py`): ele cria as fichas de quem assumiu e lista as de quem saiu, que continuam na Wiki para a redação decidir o que fazer.
- Nomes iguais: o segundo ganha a sigla do estado no endereço (`daniel-almeida-am`).

## Como lançar votações do e-Cidadania

No editor, abra **Votações** e clique em **+ Nova votação**. Cole o link da consulta pública no e-Cidadania (por exemplo `https://www12.senado.leg.br/ecidadania/visualizacaomateria?id=173618`) ou só o número dela e clique em **Trazer do e-Cidadania**: o editor traz a sigla, a autoria, a ementa e o placar (o servidor lê a página do Senado, por isso precisa de internet). Depois escreva um título em linguagem simples, escolha a recomendação (**Vote SIM** ou **Vote NÃO**) e escreva a descrição em Markdown. Cada votação é gravada em `conteudo/votacoes/` e aparece em `votacoes.html` (link em Ferramentas), com o botão para votar no e-Cidadania.

O placar não se atualiza sozinho: abra a votação, clique em **Atualizar dados e votos** e salve. Para testar a leitura de uma consulta no terminal: `python scripts/ecidadania.py 173618`.

## Arquivo: links para arquivos a preservar

No editor, abra **Arquivo** (último grupo da lateral) e clique em **+ Novo link**. Cole o endereço original do arquivo (documento, página, vídeo, planilha…), dê um título e, se quiser, formato, origem, data e tags. Na parte **Cópia preservada**:

- **Preservar agora no Wayback Machine** abre, numa aba nova, o pedido de cópia do Internet Archive; espere a página de lá terminar de carregar. Se o campo da cópia estiver vazio, o editor já preenche com o endereço da cópia mais recente.
- **Usar a cópia mais recente do Wayback** só preenche o campo (para links que já foram preservados).
- **Ver cópias já feitas** abre a lista de cópias do link no Wayback Machine.
- Também vale colar uma cópia do archive.today (archive.ph) ou um caminho `arquivos/...` para um arquivo guardado no próprio site.

Cada link é gravado em `conteudo/arquivo/` e aparece em `arquivo.html`, com número de catálogo, busca e filtros por formato e tags. Sem cópia, o site mostra um botão para procurar o link no Wayback Machine.

## Parlamentares: contatos e plenário

A página `contatos.html` faz parte da Wiki (link "Parlamentares: contatos e plenário" no alto de `politicos.html`) e mostra e-mail, telefone, gabinete, página oficial e redes sociais dos deputados federais, senadores e deputados estaduais e distritais em exercício, com busca e filtros por casa (Câmara, Senado, Assembleias), estado e partido. Quem usa pode copiar os e-mails da lista filtrada ou baixar uma planilha CSV. Cada cartão tem o link para a ficha da pessoa na Wiki.

A aba **Plenário** desenha as cadeiras da casa escolhida (Câmara, Senado ou a Assembleia de um estado), agrupadas por partido (a maior bancada primeiro) ou por estado. Passar o mouse numa cadeira mostra quem senta nela e acende a bancada inteira; clicar escolhe ou tira a pessoa, e a legenda escolhe a bancada toda. Os escolhidos aparecem embaixo, com os botões de copiar e-mails e baixar a planilha. O Senado segue a planta do plenário (Mesa em cima, dois blocos de 7 cadeiras por fileira e corredor no meio; as cadeiras que sobram aparecem tracejadas). Endereços diretos: `contatos.html#plenario=camara`, `#plenario=senado`, `#plenario=estadual-RJ`.

A aba **Mapa por estado** tem um mapa do Brasil clicável (também funciona pelo teclado: Tab até o estado e Enter) e mostra, de um estado só, os senadores, os deputados federais e os deputados estaduais (ou distritais), separados por casa. Dá para passar de um estado ao outro pelas setas da página, pela faixa de siglas ou pelas setas ← → do teclado; o endereço `contatos.html#estado=SP` abre direto num estado. O desenho do mapa fica em `dados/mapa-ufs.json`, gerado por `scripts/gerar-mapa.py` a partir da malha oficial de estados do IBGE (só precisa rodar de novo para mudar o desenho).

Os dados ficam em `dados/parlamentares.json`. De onde vêm:

- **Câmara e Senado:** APIs oficiais de dados abertos (`scripts/parlamentares.py`).
- **Assembleias e CLDF:** não há base nacional, então `scripts/estaduais.py` lê o que cada casa publica. SP, MG e RS têm dados estruturados; AC, AL, PB, PI, RR e TO usam o SAPL (sistema do Interlegis, com API); as outras são lidas da página de cada deputado no site oficial. O que se repete em quase todos os perfis de um estado (telefone geral, ouvidoria, redes da própria Assembleia) é descartado.

Para atualizar (depois de eleições, trocas de partido ou suplentes que assumem), rode com internet:

```
python scripts/parlamentares.py
```

Leva uns 8 minutos. Com `--estaduais`, atualiza só as Assembleias. Se o site de uma Assembleia estiver fora do ar, os dados anteriores dela são mantidos e a página avisa. Para testar um estado sem gravar nada: `python scripts/estaduais.py RJ`.

Limites conhecidos: Goiás ainda não entrou (o site da Alego não respondeu às coletas); MT não publica e-mail nem telefone dos gabinetes; MS e TO não informam partido; o cadastro de AL lista mais parlamentares ativos do que cadeiras. Sites de Assembleia mudam de layout sem aviso: se um estado vier com contagem estranha, o script avisa (`<- esperado ~N`) e o coletor dele precisa de ajuste.

O script só guarda dados de contato do mandato, nada de CPF ou outros dados pessoais.

## Como adicionar vídeos do YouTube

No editor, abra **Vídeos** e clique em **+ Novo vídeo**. Cole o link do vídeo, escreva o nome do vídeo e o nome do criador, e escolha a capa: **Enviar imagem** (ou arraste uma) ou **Usar a miniatura do YouTube**. Ao salvar, o vídeo aparece em Streaming › Vídeos do YouTube (`streaming.html#youtube`); clicar no cartão abre o vídeo no YouTube, numa aba nova. A antiga página `documentarios.html` agora só redireciona para `streaming.html`.

## Meta-dossiês

Um meta-dossiê junta vários dossiês que já existem num documento só, para ler um tema de ponta a ponta. No editor, abra **Meta-dossiês**, clique em **+ Novo meta-dossiê**, escreva o título e escolha os dossiês em **Dossiês reunidos** (as setas mudam a ordem). Cada dossiê vira uma parte, com página de abertura (título, subtítulo e apresentação dele) e os seus capítulos, numerados do primeiro ao último. O texto continua sendo editado em cada dossiê: o meta-dossiê sempre mostra a versão salva de cada um.

O arquivo fica em `conteudo/metadossies/<id>.md` (o cabeçalho é o do dossiê, mais a lista `dossies`; o texto é a apresentação) e aparece em `dossie.html?meta=<id>` e na parte "Meta-dossiês" da página Dossiês. O botão **Gerar PDF** grava `arquivos/metadossies/<id>.pdf`. O PDF fica desatualizado quando o meta-dossiê ou qualquer dossiê reunido muda; aí é só gerar de novo.

## Casos acompanhados

No editor, abra **Casos** e clique em **+ Novo caso**. Preencha o título, a situação (Em andamento, Em julgamento ou Encerrado), a data de abertura, a última atualização e a última etapa, o resumo, os envolvidos (um por linha), os documentos (título e link de cada um) e as tags. Cada caso é gravado em `conteudo/casos/<id>.md` e indexado em `dados/casos.json`. Ele tem a sua página, `caso.html?id=<id>`, com a situação, a última etapa, o resumo, os envolvidos (com link para a ficha da Wiki quando o nome antes da vírgula for o de uma ficha), os documentos, as matérias sobre o caso e o dossiê de que faz parte. A lista de casos fica na Wiki (`politicos.html#casos`), com filtro por situação, tags e busca. Os endereços antigos (`casos.html` e `dossies.html#caso-<id>`) redirecionam.

As ligações entre matérias, dossiês, meta-dossiês e casos são feitas por tag, como a de uma matéria com a ficha de um político: um item com o título de outro entre as tags fica ligado a ele, e as duas páginas mostram uma à outra (quadros para casos, dossiês e meta-dossiês; a lista "Matérias relacionadas" para matérias). Dossiê e meta-dossiê também ficam ligados quando o dossiê está na lista do meta-dossiê. As regras ficam em `js/ligacoes.js`.

No editor, a seção **Ligações** (no fim do formulário de matérias, dossiês, meta-dossiês e casos) mostra tudo o que está ligado ao item, nos dois sentidos, com os botões **Abrir** e **Desligar**. Para ligar, escolha o tipo e o item e clique em **+ Ligar**: a tag com o título do outro item entra neste item (salve para valer no site). De um dossiê, ligar a um meta-dossiê põe o dossiê na lista do meta-dossiê; de um meta-dossiê, ligar a um dossiê o acrescenta em "Dossiês reunidos". Desligar uma ligação feita pelo outro item tira a tag dele e o salva na hora. Se o título de um item mudar, as tags que apontam para ele precisam ser refeitas.

## Dossiês impressos

A página Publicações tem a parte **Dossiês impressos** (`publicacoes.html#dossies-impressos`), com todos os dossiês e meta-dossiês na versão para imprimir. Quando o PDF foi gerado pelo editor e está em dia, o botão é **Baixar PDF**; senão, **Imprimir / salvar PDF** abre a versão impressa com a janela de impressão do navegador ("Salvar como PDF").

O PDF é gerado com o Edge, o Chrome, o Chromium ou o Brave do computador. Se o navegador estiver em outro lugar, informe o caminho na variável `TC_NAVEGADOR` antes de iniciar o servidor.

## Repositório de Vídeos Curtos

A página `curtos.html` (cartão em Recursos) reúne vídeos curtos de qualquer plataforma: YouTube (Shorts), TikTok, Instagram (Reels), Kwai, X, Facebook, Threads, Bluesky ou outra. Quem visita filtra por plataforma, por uma ou mais tags (com subtags, como nas notícias) e por palavra; o botão "Assistir" abre o vídeo na plataforma de origem, numa aba nova.

Para adicionar: no editor, abra **Curtos** e clique em **+ Novo vídeo curto**. Cole o link (a plataforma é reconhecida sozinha, mas dá para trocar), escreva o título e, se quiser, o criador e uma descrição curta, e coloque de 1 a 8 tags. O editor sugere as tags que já existem nos vídeos curtos. A capa é opcional: para YouTube há o botão **Usar a miniatura do YouTube**; nas outras plataformas, envie um print. Sem capa, o cartão mostra o nome da plataforma numa cor própria. O endereço `curtos.html#<id>` leva direto ao vídeo.

## Celular e compartilhamento

- Todas as páginas têm descrição, cor do navegador (`theme-color`), ícone e cartão de compartilhamento (Open Graph). Matéria, Dossiê, Caso, Ficha e Curso trocam título e descrição pelos do item aberto.
- Sem escolha guardada, o tema segue o do aparelho (claro ou escuro). A escolha do botão fica guardada em `tc-tema`, para o site todo.
- Em telas de até 760 px, o topo some ao rolar para baixo e volta ao rolar para cima (`js/runtime.js`); os campos de texto usam 16 px para o iPhone não dar zoom ao tocar.
- Em `curso.html`, no celular, o sumário do curso abre pelo botão "Sumário" do topo.
- O link "Buscar" de todas as páginas leva a `noticias.html#busca`, que já abre com o cursor na busca.

## Rodar no computador

```
python scripts/servidor.py
```

Depois abra http://localhost:8000 (site) e http://localhost:8000/editor/ (editor). Com `--rede`, outros aparelhos do mesmo Wi-Fi também abrem o site.

## Publicar o site

```
python scripts/publicar.py
```

Monta em `_site/` a versão para a internet: refaz os índices de `dados/` e copia só o que o público usa (páginas, `js/`, `dados/`, `conteudo/`, `imagens/`, `logos/`, `arquivos/`). O editor (`editor/`) vai em modo público, sem os Mapas do Movimento e a tela de login do editor online, mas com o Gerador de imagens e o seu motor, `js/motor/` (ver "Editor público" acima). Os scripts e a documentação ficam de fora. Todos os dossiês são publicados, inclusive os que ainda estão com o texto-modelo do editor.

`_site/` é um site estático comum (não está no Git) e pode ir para qualquer hospedagem:

- **GitHub Pages:** com Settings › Pages › Source = "GitHub Actions", cada push no `main` que mexa em `site/` roda `.github/workflows/publicar-site.yml` (na raiz do repositório), que usa este mesmo script.
- **Netlify ou Cloudflare Pages:** comando de build `python3 scripts/publicar.py`, pasta de publicação `_site`. Ou arraste a pasta `_site/` no painel.
- **Servidor próprio:** copie o conteúdo de `_site/` para a pasta pública do servidor.

Para conferir antes de enviar: `python -m http.server 8000 --directory _site` e abra http://localhost:8000.

Os PDFs dos dossiês (`arquivos/dossies/`) só são gerados pelo editor local; se o PDF de um dossiê não existir, o botão "Baixar PDF" abre a impressão do navegador.
