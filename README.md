# COGIT — site revisado

## Identidade visual 2026 (branch `feat/atualizacao-estrutura-visual`)

Redesign visual sem mudança de conteúdo ou funcionalidade:

- **Logo** COGIT em vetor: `assets/images/logo-cogit.svg` (tinta), `logo-cogit-branco.svg`, `icone-cogit*.svg`, `favicon.svg` (versão para tamanhos pequenos, troca de cor no modo escuro), `favicon.ico`, `icon-192/512.png`, `apple-touch-icon.png`.
- **Fontes**: somente Clash Display (títulos, números) e Satoshi (texto, interface), WOFF2 locais em `assets/fonts` (licença em `assets/fonts/LICENCA-FONTES.txt`).
- **Cores**: grafite `#121314`, papel `#F3F3F1`, cinza `#E6E6E2` e Marinho `#1A2C52` (destaque). Tokens em `css/tokens.css`.
- **Camada visual**: `css/identity.css`, carregada por último em todas as páginas. Raio 2 px, fios de 1 px, sem sombra, sem vidro e sem degradê.
- **Ritmo de seções e títulos**: `python3 tools/identidade-secoes.py` aplica `tone-paper | tone-grey | tone-white | tone-ink | tone-navy` às seções de `<main>` e o destaque de cor (`.t-tone`) em H1/H2. Não altera textos; pode rodar de novo (idempotente).
- **Home**: estrutura nova em `index.html` + `css/home-v2.css` + `js/home-v2.js` ("Monte sua solução" leva à página própria, demonstração animada, projetos, carrossel de modelos, sob medida).
- **Movimento**: `js/animations.js` com GSAP + ScrollTrigger em `assets/vendor` (locais), com a rolagem nativa do navegador. Revelações nos dois sentidos, corte a 45° nas faixas Marinho, contagem, parallax; sem JavaScript ou com movimento reduzido, tudo aparece parado. Troca de página com View Transitions.
- **Header**: menu completo a partir de 1024 px; abaixo disso, botão Menu.


Revisão de 9 de setembro de 2026 a partir do ZIP original. O site continua em HTML, CSS e JavaScript, sem dependências de produção ou etapa de build.

## App instalável (PWA)

- **Manifest** `site.webmanifest` (nome "CMK COGIT", tela cheia, `start_url` `/?source=pwa`), **ícones** `assets/images/icon-192.png`, `icon-512.png`, `icon-maskable-512.png` e `apple-touch-icon.png`, gerados a partir de `assets/images/icone-cogit.svg` por `node tools/pwa-icons.mjs`.
- **Service worker** `sw.js`: páginas pela rede (sem conexão: cópia guardada ou `offline.html`); CSS, JS, fontes e imagens do site em cache. Não toca em outros domínios (Analytics, plataforma) nem em `/api/`.
- **Aviso "Instalar app"** e dica do iPhone: `js/pwa.js` + `css/pwa.css`. Some com o app instalado e por 14 dias depois de dispensado.
- **Versão do site no app (Celular | Computador):** só no app instalado. No monitor, o seletor fica no canto inferior esquerdo; abaixo de 1024 px, dentro do menu. "Celular" num monitor abre `celular.html` (o site numa coluna de celular, com o mesmo seletor no topo); "Computador" num celular abre o layout de desktop (viewport de 1280 px). A escolha fica no aparelho (`localStorage` `cogit_modo`) e é aplicada no `<head>` pelo `<script data-cogit-modo>`, mantido pelo `tools/build-pwa.mjs`. No navegador comum nada muda.
- **Versões automáticas:** `node tools/build-pwa.mjs` põe `?v=<hash>` nos links de CSS/JS, mantém as metas do modo app no `<head>` e grava em `sw.js` a versão do cache (hash dos assets). Rode **`npm run gerar`** depois de qualquer mudança em `css/`, `js/` ou `assets/`; o `npm run check` falha se esquecer. O script se chama `gerar` (e não `build`) de propósito: com um `build` no `package.json`, a Vercel tenta compilar o site e procura uma pasta `public`; sem ele, publica a raiz como site estático, como sempre.

## Versão em inglês (PT | EN)

- **Botão PT | EN** no header e no menu do celular de todas as páginas. Em páginas que ainda não têm versão em inglês, o EN leva para a home em inglês.
- **Páginas em inglês** em `en/` (todas as páginas do site), geradas por `node tools/i18n/build.mjs` a partir da página em português e de `tools/i18n/en.json`. Não edite `en/` nem `js/i18n-en.js`.
- **Traduções:** `tools/i18n/en.json` → `texts` (português → inglês, trecho exato) e `patterns` (textos com valores, como preços e "Mover X para cima"). Para corrigir uma tradução, mude o texto em inglês e rode o build.
- **Texto montado pelo JavaScript** (diagnóstico, estúdio sob medida, demonstração, cookies) é traduzido no navegador por `js/i18n.js`, com o mesmo dicionário. Abra `en/index.html?i18n-debug` e veja `window.__i18nFaltando` para achar textos sem tradução.
- **Nova página em inglês:** acrescente o caminho em `pages`, rode `node tools/i18n/build.mjs --extract` (lista os textos que faltam com valor vazio), preencha e rode o build. `npm run check` falha se faltar tradução ou se algo ficar desatualizado. Os links para páginas sem versão em inglês apontam para o português.
- **Google:** `hreflang` nas duas versões e `/en/` no `sitemap.xml` (`python3 tools/seo.py`).
- O editor dos modelos prontos e a plataforma (app) continuam em português.

## O que mudou

- Cards de serviços, objetivos e modelos com superfícies grafite, textos claros e o roxo original da marca nos controles e ações.
- Seleção consistente, contraste, foco de teclado, botões e espaçamentos revisados.
- Layouts preparados para larguras a partir de 300 px; correções em grids, animações laterais, metodologia, menu, rodapé e formulários.
- Consentimento com aceitar, recusar, configurar e revogar cookies opcionais. Autorização de contato separada e desmarcada inicialmente.
- Fontes locais (hoje Clash Display e Satoshi), sem conexão com serviços externos durante a navegação.
- Dados de formulário sem gravação em sessionStorage ou console. Texto livre protegido contra interpretação como HTML.
- Contato pelo WhatsApp com mensagem preparada após autorização. A confirmação de recebimento que existia sem envio foi corrigida.
- Página de contato transformada em uma central de conversa, com WhatsApp, e-mail, formulário breve e dúvidas gerais, sem repetir o configurador.

## Usar os arquivos

Para hospedar, utilize o conteúdo da pasta `cmkcogit` como a raiz do site, preservando `assets`, `css`, `js`, `solucoes` e `projetos`. A pasta `docs` e os arquivos de revisão em `tools` são documentação e apoio local; não são necessários na hospedagem pública.

Para testar localmente com Node.js 20.11 ou superior:

```sh
node tools/preview.mjs --port 4173
```

Abra `http://localhost:4173/`. Não é necessário instalar pacotes. A página `http://localhost:4173/tools/review.html` permite escolher páginas e larguras para revisão visual.

Para executar as verificações repetíveis:

```sh
node tools/check.mjs
```

Os atalhos `npm run dev` e `npm run check` executam esses mesmos comandos.

**Responsividade (rode antes de publicar qualquer mudança de layout):** `npm run responsividade` abre o site num
navegador de verdade (Playwright + Chromium) em 10 larguras, de 320 a 1440 px, e confere todas as páginas (português,
inglês e modelos) e os fluxos inteiros do **Monte sua solução**: cada solução do diagnóstico, etapa por etapa até o
**Resumo (etapa 6)**, com e sem cupom aplicado, o configurador até a etapa final e o menu do celular aberto. Falha
(código 1) se a página rolar na horizontal, se algum elemento sair da tela ou se algum texto ficar cortado, e grava o
resultado em `docs/responsividade.json`. `--rapido` testa só celular (320, 375 e 414 px); `--fotos` guarda as capturas
em `docs/responsividade/` (fora do git). Foi ela que pegou o Resumo saindo da tela no celular (dezembro de 2026): a
grade do resumo não deixava a coluna encolher (`minmax(0, 1fr)` em `.dx-result`, `.dx-aside` e `.dx-choices`).

**Cupom de desconto no Monte sua solução:** no Resumo (diagnóstico) e na etapa final (configurador), o campo
"Tem um cupom de desconto?" confere o código na plataforma (`GET https://app.cmkcogit.com.br/api/solicitacoes?cupom=`),
mostra o desconto (10% abaixo de R$ 1.000, 20% a partir de R$ 1.000) e guarda o cupom neste navegador por 7 dias
(`cogit_cupom_v1`). Ao clicar em "Continuar na plataforma", só o código vai no link (`cupom` no `#cfg=`); a plataforma
confere de novo, guarda na solicitação e aplica o desconto no pagamento, sobre o valor aprovado pela equipe
(`js/handoff.js` > `campoCupom`).

## Arquivos para manutenção

- `css/refinements.css`: ajustes compartilhados e cores dos cards. A paleta principal permanece em `css/variables.css`.
- `js/privacy.js`: consentimento, preferências e autorização de contato.
- `js/analytics.js`: carregamento da análise somente após consentimento.
- `js/components.js`: diagnóstico da página inicial e diálogo de modelos.
- `js/configurator.js`: estimativa, adicionais e mensagem do configurador.
- `js/contact-page.js`: contexto de origem, contador e preparação segura da mensagem da nova página de contato.
- `js/utils.js`: escape de texto, telefone, movimento reduzido e foco.
- `docs/RELATORIO.md`: achados, alterações, testes e limites da entrega.
- `docs/AUDITORIA-2026-10.md`: auditoria de valores, visual, responsividade, acessibilidade e desempenho (outubro de 2026), com as divergências que ainda dependem de confirmação comercial.

### Tokens de layout e tipografia

Ficam em `css/variables.css` e substituem números soltos espalhados pelas folhas:

- `--header-h` / `--header-h-compact`: altura do cabeçalho (transparente sobre o hero e compacto ao rolar). Mudam sozinhas no celular e em telas baixas na horizontal. Todo hero deve somar `var(--header-h)` ao próprio respiro, nunca um valor fixo, para o título não ficar por baixo do cabeçalho.
- `--sticky-top`: distância do topo para resumos e painéis fixos (`position: sticky`).
- `--fs-hero`, `--fs-section`, `--fs-card`: tamanhos de h1, h2 de seção e título de card, já fluidos (`clamp`). Não crie tamanhos por página no `responsive.css`; ajuste o token.
- `--text-tertiary`: cinza de apoio que ainda passa no contraste AA sobre branco e `--neutral`.

### Animações de rolagem

`js/animations.js` revela os elementos `.reveal`, `.reveal-up` e `.card-stagger-item` ao entrar na tela e os esconde de novo ao sair (`is-visible` / `is-above`), nos dois sentidos. O estado escondido só vale com JavaScript ativo (`html.js`, definido no início de cada página) e é desligado com `prefers-reduced-motion`.

### CSS sem uso

`python3 tools/purge-css.py css/arquivo.css` relata as regras cujas classes e ids não aparecem em nenhum HTML ou JS (com `--write`, remove). Classes montadas no JS por prefixo (`'state-' + n`, `` `wf--${x}` ``) são preservadas. Depois de rodar, confira a página afetada no navegador: a ferramenta não enxerga classes vindas de fora do repositório.

### Fontes e ícones

- `assets/fonts/clash-display-*.woff2` e `satoshi-*.woff2` (Fontshare). As antigas Inter e Manrope estão no histórico do Git.
- `css/bootstrap-icons.css` e `css/fonts/bootstrap-icons.woff2/.woff` contêm só os ícones usados no site. Para usar um ícone novo, copie a regra `.bi-nome::before` da versão completa (Bootstrap Icons 1.11.3, também no histórico até `5e8f7cb`) e gere a fonte de novo com os códigos das regras presentes.
- O ícone da aba e do menu móvel agora é `favicon.svg` / `assets/images/icone-cogit.svg`. Os PNGs antigos (`cmk.png`, `cmk-symbol.png`, `logo-white*.png`) ficam só como referência.

## Configurações existentes

O identificador `siteConfig.gaId` em `js/data.js` permanece vazio, como no original. Não há coleta de Analytics enquanto ele não for configurado; mesmo configurado, o carregamento depende da autorização do visitante.

O projeto não contém um backend de formulários. O canal implementado utiliza o WhatsApp existente da COGIT. O visitante precisa revisar e enviar a mensagem no WhatsApp para a equipe recebê-la. O site não afirma que uma mensagem apenas preparada já foi recebida.

O botão “Ver modelo” abre o vídeo e a demonstração navegável dos três modelos prontos (`templates/`). Não foram inventados exemplos de projetos de clientes.

As fontes locais mantêm suas licenças SIL Open Font License em `assets/fonts`.

## Templates comerciais (Modelos prontos)

Os três modelos demonstrativos (portfólio, site institucional e landing page) ficam em `templates/`, cada um como um site independente. As instruções de personalização, publicação, SEO e gravação dos vídeos estão em `templates/README.md`, e o relatório da entrega está em `docs/TEMPLATES-RELATORIO.md`. Verificação: `node tools/templates/check.mjs`.
