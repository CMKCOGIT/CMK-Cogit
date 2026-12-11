# Templates comerciais da CMKCOGIT

Três sites estáticos e independentes, vendidos como **Modelos prontos**. Um modelo pronto tem **estrutura fixa**: as mesmas seções, na mesma ordem, com os mesmos componentes. Por cliente mudam só a marca (`css/tokens.css`), as fotos (`img/`) e os textos. É isso que permite entregar em poucos dias e o cliente saber exatamente o que recebe; o que fugir da estrutura é **sob medida**.

| Pasta | Modelo | Estrutura fixa | Marca de demonstração (fictícia) |
| --- | --- | --- | --- |
| `landing/` | Landing Page Essencial | 1 página, 5 seções: topo, benefícios (3), como funciona (3 passos), depoimentos (3 + números), contato (formulário + 3 dúvidas) | Alento, agenda para psicólogos |
| `portfolio/` | Portfólio Profissional | 1 página: topo, trabalhos (até 6), sobre (foto + números), serviços (até 3), depoimentos (2), contato | Lia Toledo, designer de identidade visual |
| `landing-basica/` | Landing Page Básica (nível básico) | 1 página, 7 seções: início, serviços (3 com ícone e características), sobre nós (missão, visão e valores), diferenciais (4), depoimentos (2 + nota) e portfólio (2 fotos), contato (formulário + WhatsApp, e-mail, telefone e redes) e rodapé. Tem o painel **Personalizar** (ver abaixo) | Ponto Firme Reformas |
| `landing-profissional/` | Landing Page Profissional (nível intermediário) | 1 página, 8 seções: cabeçalho, banner, sobre, serviços (3 com foto), diferenciais (4), depoimentos (3 + foto), chamada para ação e rodapé. Tem o painel **Personalizar** (ver abaixo) | Florescer Nutrição, nutricionista |
| `landing-formal/` | Landing Page Corporativa (nível formal) | 1 página, 12 seções: cabeçalho, apresentação (proposta de valor), sobre (história, atuação, missão/visão/valores, propósito, compromisso), serviços e soluções (4), diferenciais (6), metodologia (6 etapas), projetos (3), indicadores (opcional, só dados reais), depoimentos com nota, case e logotipos de parceiros, perguntas frequentes (6), contato e rodapé com privacidade e termos. Tem o painel **Personalizar** | Monteiro Engenharia & Consultoria |
| `institucional/` | Site Institucional Essencial | 4 páginas: Início (serviços, diferenciais, casos, depoimentos, proposta), Sobre, Serviços (até 6 + dúvidas) e Contato | Arrimo Contabilidade |
| `institucional-basico/` | Site Institucional Básico | 1 página: início, sobre nós (missão, visão e valores), serviços (3), contato e rodapé; depoimentos e dúvidas frequentes opcionais. Painel **Personalizar** | Solaris Energia Solar |
| `institucional-intermediario/` | Site Institucional Intermediário | 1 página: início com banner, serviços (6), diferenciais (4), sobre nós com números, galeria (5 fotos), contato e rodapé; depoimentos opcionais. Painel **Personalizar** | Bem Viver Clínica |
| `institucional-profissional/` | Site Institucional Profissional | 1 página, 14 seções: início com indicadores, clientes, a empresa, serviços (6), diferenciais, como trabalhamos (4 etapas), projetos com resultado (3), números, galeria, depoimentos, dúvidas, chamada final, contato e rodapé; equipe opcional. Painel **Personalizar** | Nexo Soluções em TI |
| `portfolio-basico/` | Portfólio Básico | 1 página: apresentação pessoal, descrição profissional, projetos (6), contato e rodapé; depoimentos opcionais. Painel **Personalizar** | Marina Costa, fotógrafa |
| `portfolio-intermediario/` | Portfólio Intermediário | 1 página: apresentação, sobre mim, habilidades (3 grupos), experiências (linha do tempo), projetos (4, com etiquetas e links), contato e rodapé; recomendações opcionais. Painel **Personalizar** | Rafael Moreira, desenvolvedor |
| `portfolio-profissional/` | Portfólio Profissional | 1 página, 10 seções: apresentação, projetos em destaque (2), trabalhos com filtro por categoria (6), sobre, serviços, experiências, especialidades, depoimentos, contato e rodapé; imprensa e prêmios opcional. Painel **Personalizar** | Helena Prado, arquiteta |

Os três usam **o mesmo** `css/styles.css` e o mesmo `js/main.js` (fontes em `tools/templates/base/`). Só `css/tokens.css` muda de um modelo para outro, e de um cliente para outro.

```
<template>/
  index.html            página principal (institucional: + sobre, servicos e contato)
  privacidade.html      política de privacidade (institucional e landing)
  404.html              página de erro (caminhos absolutos: funciona na raiz do domínio)
  css/tokens.css        a marca: cores, fontes, cantos. ÚNICO arquivo de estilo por cliente
  css/styles.css        estrutura comum aos três modelos (não muda por cliente)
  js/main.js            menu, revelação ao rolar, formulário, aviso da demonstração (comum)
  fonts/                fontes WOFF2 locais + licenças OFL
  img/                  fotos AVIF/WebP/JPG, ícones e imagem de compartilhamento
  site.config.json      domínio, modo, hospedagem e endpoint do formulário
  robots.txt, site.webmanifest, favicon.svg
```

As páginas são geradas por `python3 tools/templates/build-models.py` a partir do conteúdo de cada modelo (o dicionário de cada função no arquivo). Depois de gerar, rode `node tools/templates/configure.mjs`.

## Landing pages por nível e o painel "Personalizar"

A Landing Page tem três níveis de modelo pronto: **básico** (`landing-basica/`), **intermediário** (`landing-profissional/`) e **formal** (`landing-formal/`). No site, o modal de prévia mostra esses níveis em `MODEL_TIERS`, em `js/components.js`. Abrir a prévia pelo serviço `landing-page` mostra o básico. A Landing Page Essencial (`landing/`) continua no repositório, mas não aparece no seletor.

Esses modelos não usam o `styles.css` e o `main.js` comuns. Cada um tem o próprio `css/styles.css`, que define o visual do nível. O script do site e o painel são **iguais em todos os níveis**:

| Fonte única | Cópia em cada modelo | O que faz |
| --- | --- | --- |
| `tools/templates/base/landing-site.js` | `js/site.js` | Menu, revelação ao rolar, espaços de imagem, ano do rodapé e formulário. Com `data-endpoint`, envia por POST; sem ele, abre o WhatsApp ou o e-mail do site com a mensagem pronta. |
| `tools/templates/base/landing-editor.js` | `js/editor.js` | O painel **Personalizar**. |

Edite só a fonte e rode `node tools/templates/sync-landing.mjs`. O `npm run check` falha se alguma cópia ficar diferente. Cada modelo se identifica na tag `<script data-lp-editor data-model="..." data-model-name="...">`, e o painel monta os campos a partir dos atributos do HTML. Um modelo novo só precisa do próprio HTML e CSS.

O botão **Personalizar** abre o painel (`?personalizar` na URL abre direto no computador). Ele permite:

- **Cores:** 8 paletas ou 6 cores em HEX (principal, secundária, destaque, fundo, títulos e textos). Todo o CSS deriva dessas 6 cores, e a cor do texto sobre botões é calculada pelo contraste.
- **Textos:** todo elemento com `data-k` vira um campo. Com o painel aberto, clicar num texto da página leva ao campo dele.
- **Imagens:** os espaços `data-img` (básico: IMAGEM 1 a 4; intermediário: 1 a 6; formal: 1 a 9, com 4 logotipos de parceiros) e o logotipo. Cada um aceita upload, substituição, remoção, posição horizontal e vertical, zoom e texto alternativo. As fotos são reduzidas no navegador para no máximo 1800 px, em WebP.
- **Seções:** ocultar qualquer seção, exceto o início e o rodapé. Os itens do menu e do rodapé somem junto.
- **Links:** todo `data-href`. Link vazio oculta o botão ou a rede social.
- **Limites de texto:** cada campo tem um limite proporcional ao texto do modelo, com contador. Um elemento pode fixar o próprio limite com `data-max`. Palavras longas quebram de linha (`overflow-wrap`).
- **Enviar:** o cliente **não baixa o site**. O botão **Enviar para a CMKCOGIT** abre `app.cmkcogit.com.br/continuar.html` com `#cfg`, que leva o modelo pronto, a `variante` (`data-variant` da tag do editor) e `personalizacao: true`. Os dados vão para a plataforma por `postMessage`. A solicitação entra **em validação**, a equipe revisa, ajusta e envia o orçamento, e depois do pagamento entrega o site. No banco da plataforma, rode `sql/31_personalizacao_modelo.sql`.
- **Modos abertos por outra aba** (o editor conversa com quem o abriu por `postMessage`, conferindo a origem):
  - `?personalizar&origem=diagnostico`: aberto pela etapa Modelo do "Monte sua solução". A aba "Concluir" devolve a personalização ao diagnóstico, que segue para o resumo. Na etapa Modelo também existe **Continuar sem personalizar**.
  - `?personalizar&origem=plataforma`: aberto em "Minhas solicitações" (app). Recebe a versão enviada, e "Salvar e reenviar para análise" devolve a nova versão para a plataforma.
  - `?equipe&origem=preview`: "Visualizar projeto" no admin da plataforma. Mostra o site com os dados do cliente sem salvar nada neste navegador.
  - `?equipe&origem=gerar`: "Arquivo do site" no admin da plataforma (em quadro oculto, automático quando não há pendências, ou em nova aba pelo botão). Aplica a personalização recebida e devolve um `.zip` com o site pronto (index.html personalizado, CSS, JS, fontes, privacidade/termos com o nome do cliente) e a lista de pendências: nome da empresa, textos de conteúdo iguais aos da demonstração, textos em branco, imagens não enviadas e contatos/redes de demonstração (bloqueiam) e rótulos curtos e logotipo (só avisos). A plataforma precisa do `frame-src` do site no CSP (`vercel.json` do app).
- **Equipe (`?equipe` na URL):** importar ou exportar o `.json` e **Gerar site final (.html)**. O arquivo sai sem o painel, sem os avisos de demonstração e com as imagens embutidas, e substitui o `index.html` da pasta. Depois rode `configure.mjs`. No admin da plataforma, o botão "Baixar personalização (.json)" do pedido traz o arquivo do cliente. O `?equipe` só esconde as ferramentas da interface; o código do modelo é público como em qualquer site estático.

A personalização fica salva no navegador de quem edita: textos e cores no `localStorage`, imagens no IndexedDB.

## Site Institucional e Portfólio por nível

Site Institucional e Portfólio também têm três níveis de modelo pronto: **básico**, **intermediário** e **profissional** (`institucional-*/` e `portfolio-*/`). No site, ficam em `MODEL_TIERS['site-institucional']` e `MODEL_TIERS['portfolio']` (`js/components.js`): a etapa **Modelo** do "Monte sua solução" mostra só os três da modalidade escolhida. As páginas `solucoes/modelos-site-institucional.html` e `solucoes/modelos-portfolio.html` mostram os três lado a lado. Os modelos antigos `institucional/` e `portfolio/` continuam no repositório, fora do seletor.

Os seis usam o **mesmo painel** e o **mesmo script** das landing pages (`landing-editor.js` e `landing-site.js`) e uma base de CSS comum, `tools/templates/base/model-base.css` (copiada para `css/base.css` pelo `sync-landing.mjs`). O `css/styles.css` de cada um tem só as fontes e a personalidade visual. O HTML, as páginas de apoio e os arquivos de publicação são gerados por:

```sh
python3 tools/templates/build-tiers.py          # gera os 6 modelos (conteúdo no dicionário MODELS)
node tools/templates/sync-landing.mjs           # copia editor, script e CSS base
node tools/templates/configure.mjs              # metadados de publicação
python3 tools/templates/build-tiers.py --check  # confere se está atualizado
```

Além do que o painel já fazia nas landing pages, ele ganhou recursos que valem para **todos** os modelos com painel:

- **Fontes:** fonte dos títulos e dos textos (7 estilos com fontes do sistema, sem download), tamanho dos textos e formato dos botões (retos, suaves ou arredondados).
- **Seções opcionais** (`data-optional` na seção): começam ocultas e o cliente marca para adicionar.
- **Ordem:** setas para subir e descer as seções (o menu acompanha) e os itens das listas (`data-items="grupo"` com `data-item="id"` em cada item). Cada item também pode ser ocultado, mantendo pelo menos um visível.
- **Filtro por categoria** (portfólio profissional): `data-filters="lista"` nos botões e `data-cat` nos itens.

A personalização enviada leva `estilo`, `estiloNomes` e `ordem` (com a ordem original em `padroes.ordem`). A plataforma mostra fontes, botões e a ordem alterada no resumo do pedido, e o arquivo final sai com tudo aplicado.

## Rodar localmente

```sh
node tools/templates/serve.mjs --all
# portfolio      http://localhost:5101/
# institucional  http://localhost:5102/
# landing        http://localhost:5103/
# landing-profissional 5104, landing-basica 5105, landing-formal 5106,
# institucional-basico 5107, -intermediario 5108, -profissional 5109,
# portfolio-basico 5110, -intermediario 5111, -profissional 5112
```

O servidor imita uma hospedagem estática: serve cada template na raiz e responde `404.html` com status 404.

## Personalizar para um cliente

1. **Identidade:** edite `css/tokens.css` (cores, famílias tipográficas, escala). Os comentários indicam quais cores são usadas como texto e precisam manter contraste mínimo de 4,5:1.
2. **Fontes:** coloque os WOFF2 em `fonts/`, ajuste os `@font-face` e os `preload` do `<head>`. Mantenha no máximo duas famílias. Para evitar deslocamento de layout, ajuste o `size-adjust` da fonte de reserva quando houver.
3. **Conteúdo:** troque os textos no conteúdo do modelo em `tools/templates/build-models.py` e gere de novo. Os limites da estrutura valem: mesmo número de seções, cartões, trabalhos e páginas. Links de contato usam `data-contact="email|whatsapp|phone|social"`.
4. **Imagens:** cada foto ocupa um quadro de proporção fixa (4:3, 4:5 ou 16:10) e é recortada para caber. Substitua os arquivos em `img/` mantendo os nomes. Exporte AVIF e WebP em duas larguras e um JPG de reserva. Fotos de clientes não passam pelo gerador de arte.
5. **Publicação:** edite `site.config.json` e rode `node tools/templates/configure.mjs <template>`.

O que **não** muda: a ordem e a composição das seções, a quantidade de itens de cada seção, o `styles.css` e o `main.js`. A barra superior "Modelo pronto" só aparece no modo demonstração.

## `site.config.json`

| Campo | Uso |
| --- | --- |
| `mode` | `demo` (padrão): `noindex`, aviso de site demonstrativo e links de contato que apenas explicam o que fariam. `production`: indexável e com contatos reais. |
| `siteUrl` | Domínio final com `https://`, sem caminho. Gera canonical, `og:url`, `og:image` absoluto, `url` no JSON-LD e o sitemap. Obrigatório em produção. |
| `host` | `netlify`, `cloudflare-pages`, `vercel`, `apache` ou `github-pages`. Gera `_headers`, `vercel.json` ou `.htaccess` com CSP (com o hash do script inline), cabeçalhos de segurança, cache e, no Apache, `ErrorDocument 404` e redirecionamento para HTTPS. `null` não gera nada. |
| `formEndpoint` | URL HTTPS que recebe `POST` JSON (Formspree, Basin, função serverless etc.). Vazio: o portfólio e o institucional abrem o e-mail com a mensagem pronta e a landing abre o WhatsApp. |
| `allowEmbedFrom` | Origem que pode exibir o site em iframe (`frame-ancestors`). |
| `pages` / `indexable` | Páginas processadas e páginas que entram no sitemap em produção. |

### Por que a demonstração não tem canonical nem sitemap

Os domínios definitivos ainda não existem, e as demonstrações usam marcas fictícias. Por isso:

- todas as páginas usam `noindex, nofollow`;
- o `robots.txt` **libera** o rastreamento, porque um `Disallow` impediria o buscador de ler o `noindex`;
- não há `sitemap.xml`: não existem URLs indexáveis;
- nenhum canonical aponta para um domínio inventado.

Quando um cliente contratar o modelo, `mode: "production"` e `siteUrl` geram tudo isso de uma vez.

### Subdomínios das demonstrações

O plano original cita `template_site.cmkcogit.com.br`. **Sublinhado não é válido em nomes de host** e as autoridades certificadoras, como a Let's Encrypt, recusam emitir HTTPS para ele. Use hífen:

- `template-portfolio.cmkcogit.com.br`
- `template-site.cmkcogit.com.br` (institucional)
- `template-landing.cmkcogit.com.br`

Até os subdomínios existirem, o site principal aponta para `/templates/<nome>/` dentro do próprio `cmkcogit.com.br` (em `js/components.js`, `MODEL_PREVIEW_DATA.liveUrl`, e em `solucoes/modelos-prontos.html`).

## Ferramentas (`tools/templates/`, não vão para a hospedagem)

| Comando | O que faz |
| --- | --- |
| `node tools/templates/serve.mjs --all` | Servidor local dos três templates. |
| `node tools/templates/configure.mjs [nome]` | Aplica o `site.config.json`. |
| `node tools/templates/check.mjs [nome]` | Verificação no navegador: metadados, links, 404, robots, larguras de 320 a 1440 px, rolagem horizontal, alvos de toque, revelação descendo e subindo, sem JavaScript, movimento reduzido, teclado, hierarquia de títulos, formulário, menu e Web Vitals com rede e CPU limitadas. |
| `node tools/templates/render-art.mjs [nome] [cena]` | Renderiza as composições de `art/*.html` em AVIF, WebP e JPG. |
| `node tools/templates/record-video.mjs [nome]` | Grava os vídeos em `assets/videos/templates/`. |

Requisitos: Node 20+, Playwright com Chromium, Python 3 com Pillow (AVIF/WebP) e `ffmpeg` com `libx264`.

## Vídeos

Os vídeos são gravados a partir dos próprios templates, quadro a quadro, em `tools/templates/motion/stage.html`. O roteiro de cada um está em `tools/templates/motion/scenes.js` e a descrição técnica está em `tools/templates/motion/ROTEIROS.md`. Para revisar em tempo real: `stage.html?t=portfolio&preview=1`, servido a partir da raiz do repositório.
