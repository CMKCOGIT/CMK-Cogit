// Varredura de responsividade do site (navegador de verdade, Playwright).
//
//   node tools/responsividade.mjs            -> todas as páginas + fluxos do "Monte sua solução"
//   node tools/responsividade.mjs --rapido   -> só larguras de celular (320, 375, 414)
//   node tools/responsividade.mjs --fotos    -> guarda capturas em docs/responsividade/ (não versionadas)
//   node tools/responsividade.mjs --so landing-formal -> só as páginas com esse trecho no caminho (sem os fluxos;
//                                               use --so monte para os fluxos do Monte sua solução)
//
// O que confere, em cada largura (320 a 1440 px):
//   · a página não rola na horizontal;
//   · nenhum elemento visível sai da tela (fora de áreas com rolagem/recorte de propósito);
//   · nenhum texto cortado pelo próprio elemento (overflow escondido sem reticências).
// Fluxos (não só a página parada): todas as soluções do diagnóstico do "Monte sua solução",
// etapa por etapa até o Resumo (etapa 6), com o campo de cupom vazio e com cupom aplicado (alternado); o configurador (rota ?problem=)
// até a etapa final; o menu do celular aberto.
// Movimento reduzido (as animações de entrada não deslocam nada). Sai com código 1 se achar
// problema e grava o resultado em docs/responsividade.json. Precisa do Playwright com Chromium.
import { createRequire } from 'node:module';
import { spawn } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';

const { chromium } = createRequire(import.meta.url)('playwright');
const raiz = path.resolve(import.meta.dirname, '..');
const args = process.argv.slice(2);
const RAPIDO = args.includes('--rapido');
const FOTOS = args.includes('--fotos');
const SO = args.includes('--so') ? args[args.indexOf('--so') + 1] || '' : null;
const FLUXOS = SO === null || /monte|configurador/i.test(SO);
const LARGURAS = RAPIDO ? [320, 375, 414] : [320, 360, 375, 390, 414, 600, 768, 1024, 1280, 1440];
const LARGURAS_FLUXO = RAPIDO ? [320, 390] : [320, 360, 390, 414, 768, 1024, 1280];
const VERSAO_CONSENTIMENTO = (fs.readFileSync(path.join(raiz, 'js', 'privacy.js'), 'utf8').match(/const VERSION = '([^']+)'/) || [])[1];
const PORTA = 4190 + Math.floor(Math.random() * 300);
const BASE = `http://127.0.0.1:${PORTA}`;
const pastaFotos = path.join(raiz, 'docs', 'responsividade');
if (FOTOS) fs.mkdirSync(pastaFotos, { recursive: true });

// Todas as páginas públicas (português e inglês) e os modelos demonstrativos
function paginas() {
  const lista = [];
  const ler = (dir) => fs.existsSync(path.join(raiz, dir)) ? fs.readdirSync(path.join(raiz, dir)).filter((f) => f.endsWith('.html')).map((f) => (dir ? dir + '/' : '') + f) : [];
  lista.push(...ler(''), ...ler('solucoes'), ...ler('projetos'), ...ler('en'), ...ler('en/solucoes'));
  for (const d of fs.readdirSync(path.join(raiz, 'templates'), { withFileTypes: true })) {
    if (d.isDirectory() && fs.existsSync(path.join(raiz, 'templates', d.name, 'index.html'))) lista.push('templates/' + d.name + '/index.html');
  }
  // páginas internas que não são do visitante
  return lista.filter((p) => !/^(googlec|og-|celular\.html)/.test(path.basename(p)) && !p.startsWith('docs/'));
}

// Roda dentro da página: devolve a lista de problemas de layout
function medir() {
  const vw = document.documentElement.clientWidth;
  const nome = (el) => el.tagName.toLowerCase() + (el.id ? '#' + el.id : '') + (typeof el.className === 'string' && el.className.trim() ? '.' + el.className.trim().split(/\s+/).slice(0, 2).join('.') : '');
  const recortado = (el) => {
    for (let p = el.parentElement; p && p !== document.body; p = p.parentElement) {
      const s = getComputedStyle(p);
      if (/(auto|scroll|hidden|clip)/.test(s.overflowX) && p.getBoundingClientRect().right <= vw + 1 && p.getBoundingClientRect().left >= -1) return true;
      if (s.position === 'fixed' && (s.visibility === 'hidden' || Number(s.opacity) === 0)) return true;
    }
    return false;
  };
  const invisivel = (el, cs) => cs.display === 'none' || cs.visibility === 'hidden' || Number(cs.opacity) === 0 || el.closest('[hidden],[inert],[aria-hidden="true"]');
  const problemas = [];
  for (const el of document.querySelectorAll('body *')) {
    const cs = getComputedStyle(el);
    if (invisivel(el, cs)) continue;
    // escondidos de propósito para leitores de tela
    if (el.classList.contains('sr-only') || el.classList.contains('visually-hidden') || cs.clipPath === 'inset(50%)' || (cs.position === 'absolute' && el.getBoundingClientRect().width <= 1)) continue;
    const r = el.getBoundingClientRect();
    if (r.width < 2 || r.height < 2) continue;
    if ((r.right > vw + 1 || r.left < -1) && cs.position !== 'fixed' && !recortado(el)) {
      // só o elemento mais externo que sai da tela (os filhos dele saem junto)
      const pai = el.parentElement && el.parentElement.getBoundingClientRect();
      if (!pai || !(pai.right > vw + 1 || pai.left < -1)) problemas.push(`sai da tela: ${nome(el)} [${Math.round(r.left)}–${Math.round(r.right)} px, tela ${vw} px]`);
    }
    if (!el.children.length && el.textContent.trim() && /(hidden|clip)/.test(cs.overflowX) && cs.textOverflow !== 'ellipsis' && el.scrollWidth > el.clientWidth + 2) {
      problemas.push(`texto cortado: ${nome(el)} "${el.textContent.trim().slice(0, 40)}"`);
    }
  }
  const rolagem = document.documentElement.scrollWidth - vw;
  if (rolagem > 1) problemas.unshift(`página rola na horizontal (${rolagem} px a mais)`);
  return [...new Set(problemas)].slice(0, 15);
}

const servidor = spawn(process.execPath, [path.join(raiz, 'tools', 'preview.mjs'), '--port', String(PORTA)], { cwd: raiz, stdio: ['ignore', 'pipe', 'inherit'] });
await new Promise((ok, falha) => { servidor.stdout.on('data', (d) => /ready/.test(d) && ok()); servidor.on('exit', () => falha(new Error('preview não subiu'))); });

const navegador = await chromium.launch();
const problemas = [];
let testados = 0;
const registrar = (onde, largura, lista) => { testados++; for (const p of lista) problemas.push({ onde, largura, problema: p }); if (lista.length) console.log(`✗ ${onde} @ ${largura}px\n    ${lista.join('\n    ')}`); };

async function novaPagina(largura, { cupom = false } = {}) {
  const ctx = await navegador.newContext({ viewport: { width: largura, height: largura < 700 ? 800 : 900 }, reducedMotion: 'reduce', serviceWorkers: 'block', locale: 'pt-BR' });
  // consentimento já respondido: o aviso de cookies não cobre o conteúdo nas fotos
  await ctx.addInitScript((versao) => { try { const agora = Date.now(); localStorage.setItem('cogit_consent_v2', JSON.stringify({ version: versao, analytics: false, decidedAt: agora, expiresAt: agora + 30 * 864e5 })); } catch (_) {} }, VERSAO_CONSENTIMENTO);
  // cupom já aplicado (o painel do Resumo fica maior): mesma forma que o site guarda depois de conferir
  if (cupom) await ctx.addInitScript(() => { try { localStorage.setItem('cogit_cupom_v1', JSON.stringify({ codigo: 'CUPOMEXEMPLO', percentual: 10, valor_faixa: 1000, percentual_faixa: 20, expira: Date.now() + 864e5 })); } catch (_) {} });
  const page = await ctx.newPage();
  // só o próprio site (nada de Analytics, fontes ou vídeos de fora)
  await page.route('**/*', (r) => (r.request().url().startsWith(BASE) || r.request().url().startsWith('data:') ? r.continue() : r.abort()));
  return { ctx, page };
}
async function foto(page, nome) {
  if (FOTOS) await page.screenshot({ path: path.join(pastaFotos, nome.replace(/[^a-z0-9.-]+/gi, '_') + '.png'), fullPage: true });
}

// ---------- 1. Todas as páginas, paradas ----------
const lista = paginas().filter((p) => SO === null || p.includes(SO));
console.log(`${lista.length} páginas × ${LARGURAS.length} larguras`);
for (const largura of LARGURAS) {
  const { ctx, page } = await novaPagina(largura);
  for (const p of lista) {
    await page.goto(`${BASE}/${p}`, { waitUntil: 'load' }).catch(() => {});
    await page.waitForTimeout(150);
    registrar(p, largura, await page.evaluate(medir));
    await foto(page, `${p}@${largura}`);
  }
  // menu do celular aberto
  if (largura < 1024) {
    await page.goto(`${BASE}/index.html`);
    const botao = page.locator('.mobile-menu-btn, .menu-toggle, [aria-controls="mobile-menu"], button[aria-label*="menu" i]').first();
    if (await botao.isVisible().catch(() => false)) { await botao.click(); await page.waitForTimeout(400); registrar('menu do celular aberto', largura, await page.evaluate(medir)); await foto(page, `menu@${largura}`); }
  }
  await ctx.close();
}

// ---------- 2. Monte sua solução: diagnóstico, cada solução até o Resumo ----------
async function solucoesDoDiagnostico() {
  const { ctx, page } = await novaPagina(1280);
  await page.goto(`${BASE}/monte-sua-solucao.html`);
  const nomes = await page.locator('#hero-interactive-container label').evaluateAll((ls) => ls.map((l) => (l.querySelector('strong, b, h3, .dx-svc-name') || l).textContent.trim().split('\n')[0].trim()).filter(Boolean));
  await ctx.close();
  return [...new Set(nomes)];
}
const solucoes = FLUXOS ? await solucoesDoDiagnostico() : [];
if (FLUXOS) console.log(`Monte sua solução: ${solucoes.length} soluções × ${LARGURAS_FLUXO.length} larguras, etapa por etapa`);
for (const largura of LARGURAS_FLUXO) {
  for (const [i, solucao] of solucoes.entries()) {
    const { ctx, page } = await novaPagina(largura, { cupom: i % 2 === 1 });
    const onde = `Monte sua solução › ${solucao}`;
    try {
      await page.goto(`${BASE}/monte-sua-solucao.html`);
      const c = page.locator('#hero-interactive-container');
      registrar(onde + ' › etapa 1', largura, await page.evaluate(medir));
      await c.locator('label', { hasText: solucao }).first().click();
      await c.getByRole('button', { name: /^Continuar$/ }).click();
      await page.waitForTimeout(350);
      for (let etapa = 2; etapa <= 9 && !(await page.locator('#hero-btn-plataforma').count()); etapa++) {
        registrar(`${onde} › etapa ${etapa}`, largura, await page.evaluate(medir));
        const opcoes = c.locator('label:visible');
        if (await opcoes.count()) await opcoes.first().click();
        const avancar = c.getByRole('button', { name: /^(Continuar|Ver resumo|Pular|Seguir sem complementos)/ }).last();
        if (!(await avancar.isEnabled().catch(() => false))) break;
        await avancar.click();
        await page.waitForTimeout(350);
      }
      if (await page.locator('#hero-btn-plataforma').count()) {
        registrar(`${onde} › Resumo`, largura, await page.evaluate(medir));
        await foto(page, `monte-${solucao}-resumo@${largura}`);
      } else {
        problemas.push({ onde, largura, problema: 'não chegou ao Resumo (o roteiro de teste não achou o botão de avançar)' });
      }
    } catch (e) {
      problemas.push({ onde, largura, problema: 'erro no roteiro: ' + e.message.split('\n')[0] });
    }
    await ctx.close();
  }
}

// ---------- 3. Configurador (rota ?problem=) até a etapa final ----------
for (const largura of FLUXOS ? LARGURAS_FLUXO : []) {
  const { ctx, page } = await novaPagina(largura);
  const onde = 'Configurador';
  try {
    await page.goto(`${BASE}/monte-sua-solucao.html?problem=vender-online`);
    for (let etapa = 1; etapa <= 8; etapa++) {
      registrar(`${onde} › etapa ${etapa}`, largura, await page.evaluate(medir));
      if (await page.locator('#cfg-submit').count()) { await foto(page, `configurador-final@${largura}`); break; }
      const proximo = page.locator('#cfg-next');
      if (!(await proximo.isEnabled().catch(() => false))) {
        const opcao = page.locator('#configurator-app [data-objective-id], #configurator-app [data-model-id], #configurator-app [data-level-id], #configurator-app [data-service-id]').first();
        if (await opcao.count()) await opcao.click();
      }
      if (!(await proximo.isEnabled().catch(() => false))) break;
      await proximo.click();
      await page.waitForTimeout(300);
    }
  } catch (e) {
    problemas.push({ onde, largura, problema: 'erro no roteiro: ' + e.message.split('\n')[0] });
  }
  await ctx.close();
}

await navegador.close();
servidor.kill();

if (SO === null) fs.writeFileSync(path.join(raiz, 'docs', 'responsividade.json'), JSON.stringify({ widths: LARGURAS, flowWidths: LARGURAS_FLUXO, tested: testados, issues: problemas }, null, 2) + '\n');
console.log(`\n${testados} telas conferidas. ${problemas.length ? problemas.length + ' problema(s) — veja docs/responsividade.json' : 'Nenhum problema de responsividade.'}`);
process.exit(problemas.length ? 1 : 0);
