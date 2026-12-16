/* COGIT — leva a solução montada no site para a plataforma (app.cmkcogit.com.br).
 *
 * - Nenhum dado é enviado a servidor por aqui: a seleção vai no fragmento (#cfg=...) do link,
 *   que o navegador não envia em requisições. A plataforma guarda a seleção até o cliente entrar
 *   ou criar a conta, e o servidor dela recalcula o preço pelo catálogo (o valor exibido aqui
 *   nunca é usado para cobrar).
 * - Guarda neste navegador, por 7 dias, só a seleção do configurador (objetivos, soluções,
 *   complementos e etapa). Textos livres e dados pessoais não são guardados.
 * - Cupom de desconto (fim do "Monte sua solução"): o código é conferido na plataforma
 *   (GET /api/solicitacoes?cupom=), fica guardado neste navegador por 7 dias e vai no link
 *   (campo "cupom"). A plataforma confere de novo e aplica o desconto no pagamento, sobre o
 *   valor aprovado pela equipe (o desconto mostrado aqui é só uma prévia).
 */
window.CogitHandoff = (() => {
  'use strict';

  // Testando o site no computador (localhost)? Usa o app local (npm run dev no projeto do app).
  const LOCAL = /^(localhost|127\.0\.0\.1)$/.test(window.location.hostname);
  const APP_URL = LOCAL ? 'http://localhost:3000' : 'https://app.cmkcogit.com.br';

  const KEY_SESSAO = 'cogit_cfg_sessao_v1';
  const KEY_REF = 'cogit_cfg_ref_v1';
  const KEY_CUPOM = 'cogit_cupom_v1';
  const TTL = 7 * 24 * 60 * 60 * 1000;

  function base64url(texto) {
    const bytes = new TextEncoder().encode(texto);
    let bin = '';
    bytes.forEach(b => { bin += String.fromCharCode(b); });
    return btoa(bin).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
  }

  function novoRef() {
    const bytes = new Uint8Array(18);
    crypto.getRandomValues(bytes);
    let bin = '';
    bytes.forEach(b => { bin += String.fromCharCode(b); });
    return btoa(bin).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
  }

  // Mesma seleção => mesmo ref (clicar de novo não cria solicitação duplicada na plataforma).
  function refPara(assinatura) {
    try {
      const salvo = JSON.parse(localStorage.getItem(KEY_REF));
      if (salvo && salvo.assinatura === assinatura && typeof salvo.ref === 'string' && salvo.expira > Date.now()) return salvo.ref;
    } catch (_) { /* armazenamento indisponível */ }
    const ref = novoRef();
    try { localStorage.setItem(KEY_REF, JSON.stringify({ assinatura, ref, expira: Date.now() + TTL })); } catch (_) {}
    return ref;
  }

  // cfg: { origem, objetivos, servicos: [{id, modelo, nome}], complementos: [{id, qtd, nome}], notas, diagnostico, estimativa }
  function montar(cfg) {
    // variante: qual modelo pronto foi escolhido quando o serviço tem níveis (ex.: landing-page-basica).
    const servicos = (cfg.servicos || []).map(s => {
      const item = { id: s.id, modelo: s.modelo || null, plano: s.plano || null, nome: s.nome || '' };
      if (s.variante && s.modelo === 'modelos-prontos') item.variante = s.variante;
      return item;
    });
    const complementos = (cfg.complementos || []).map(c => ({ id: c.id, qtd: c.qtd || 1, nome: c.nome || '' }));
    // Com site personalizado no editor, cada envio é uma solicitação nova (ref próprio).
    const assinatura = JSON.stringify([cfg.origem, servicos.map(s => s.id + ':' + s.modelo + ':' + s.plano + ':' + (s.variante || '')), complementos.map(c => c.id + ':' + c.qtd), cfg.personalizacao ? novoRef() : '']);
    return {
      v: 1,
      ...(cfg.personalizacao ? { personalizacao: true } : {}),
      ref: refPara(assinatura),
      origem: cfg.origem === 'diagnostico' ? 'diagnostico' : 'configurador',
      objetivos: (cfg.objetivos || []).slice(0, 8),
      servicos,
      complementos,
      notas: String(cfg.notas || '').slice(0, 2000),
      diagnostico: cfg.diagnostico || null,
      estimativa: cfg.estimativa || '',
      // Black da Cogit: só a marca (o servidor confere a data e calcula o preço)
      ...(cfg.promo === 'black-2026' ? { promo: 'black-2026' } : {}),
      // cupom conferido e guardado neste navegador: só o código (a plataforma confere e calcula)
      ...(cupomSalvo() ? { cupom: cupomSalvo().codigo } : {})
    };
  }

  // ?volta= diz à plataforma para qual página do site o botão "Voltar para o site" leva
  function volta() {
    // do site em inglês (/en/), a plataforma abre em inglês
    const lang = typeof document !== 'undefined' && document.documentElement && document.documentElement.lang === 'en' ? '&lang=en' : '';
    try { return /^https?:$/.test(window.location.protocol) ? '?volta=' + encodeURIComponent(window.location.href) + lang : ''; } catch (_) { return ''; }
  }

  function link(cfg) {
    return APP_URL + '/continuar.html' + volta() + '#cfg=' + base64url(JSON.stringify(montar(cfg)));
  }

  function irParaPlataforma(cfg) {
    window.location.href = link(cfg);
  }

  // Envia a solução + o site personalizado no editor do modelo. A plataforma abre em uma aba
  // nova (esta página precisa continuar aberta para entregar os dados por postMessage).
  // aoMudar(estado, mensagem): 'enviando' | 'recebido' | 'erro'.
  function enviarComPersonalizacao(cfg, dados, aoMudar) {
    const payload = montar(Object.assign({}, cfg, { personalizacao: true }));
    const origemApp = new URL(APP_URL).origin;
    const url = APP_URL + '/continuar.html' + volta() + '#cfg=' + base64url(JSON.stringify(payload));
    const aba = window.open(url, '_blank');
    if (!aba) { aoMudar('erro', 'O navegador bloqueou a nova aba. Permita pop-ups para este site e clique de novo.'); return; }
    aoMudar('enviando', 'Abrindo a plataforma e enviando o seu site...');
    const fim = () => { clearTimeout(prazo); window.removeEventListener('message', aoReceber); };
    const prazo = setTimeout(() => { fim(); aoMudar('erro', 'Não conseguimos falar com a plataforma. Verifique se a nova aba abriu e clique de novo.'); }, 30000);
    function aoReceber(e) {
      const m = e.data;
      if (e.origin !== origemApp || e.source !== aba || !m || m.ref !== payload.ref) return;
      if (m.type === 'cmk:personalizacao:pronto') aba.postMessage({ type: 'cmk:personalizacao', ref: payload.ref, dados }, origemApp);
      else if (m.type === 'cmk:personalizacao:recebida') { fim(); aoMudar('recebido', 'Enviado! Continue na aba da plataforma: entre ou crie sua conta para concluir.'); }
      else if (m.type === 'cmk:personalizacao:erro') { fim(); aoMudar('erro', 'A plataforma não aceitou o envio. Tente de novo ou fale com a gente pelo WhatsApp.'); }
    }
    window.addEventListener('message', aoReceber);
  }

  function salvarSessao(snapshot) {
    try {
      const agora = Date.now();
      localStorage.setItem(KEY_SESSAO, JSON.stringify(Object.assign({ v: 1, expira: agora + TTL }, snapshot)));
    } catch (_) { /* segue sem salvar */ }
  }

  function lerSessao() {
    try {
      const s = JSON.parse(localStorage.getItem(KEY_SESSAO));
      if (s && s.v === 1 && s.expira > Date.now()) return s;
    } catch (_) { /* inválido */ }
    limparSessao();
    return null;
  }

  function limparSessao() {
    try { localStorage.removeItem(KEY_SESSAO); } catch (_) {}
  }

  // ---------------- Cupom de desconto ----------------
  const FORMATO_CUPOM = /^[A-Z0-9_-]{3,40}$/;
  const normalizarCupom = codigo => String(codigo || '').replace(/\s+/g, '').toUpperCase();
  const tr = texto => (typeof window.cogitT === 'function' ? window.cogitT(texto) : texto);
  const brl = valor => Number(valor).toLocaleString('pt-BR', { style: 'currency', currency: 'BRL' }).replace(/ /g, ' ');
  const pct = valor => Number(valor).toLocaleString('pt-BR') + '%';
  const esc = texto => String(texto).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

  function cupomSalvo() {
    try {
      const c = JSON.parse(localStorage.getItem(KEY_CUPOM));
      if (c && c.expira > Date.now() && FORMATO_CUPOM.test(c.codigo) && Number(c.percentual) > 0) return c;
    } catch (_) { /* inválido */ }
    return null;
  }
  function salvarCupom(cupom) {
    try { localStorage.setItem(KEY_CUPOM, JSON.stringify(Object.assign({}, cupom, { expira: Date.now() + TTL }))); } catch (_) {}
  }
  function removerCupom() {
    try { localStorage.removeItem(KEY_CUPOM); } catch (_) {}
  }

  // % do cupom para um serviço deste valor (mesma regra da plataforma: a faixa é inclusiva)
  function percentualDoCupom(cupom, base) {
    const temFaixa = cupom.valor_faixa != null && cupom.percentual_faixa != null;
    return Number(temFaixa && Math.round(base * 100) >= Math.round(cupom.valor_faixa * 100) ? cupom.percentual_faixa : cupom.percentual);
  }
  function regraDoCupom(cupom) {
    if (cupom.valor_faixa == null || cupom.percentual_faixa == null) return tr(pct(cupom.percentual) + ' de desconto sobre o valor do serviço.');
    return tr(pct(cupom.percentual) + ' de desconto em serviços abaixo de ' + brl(cupom.valor_faixa) + ' e ' + pct(cupom.percentual_faixa) + ' a partir de ' + brl(cupom.valor_faixa) + '.');
  }

  // Confere o código na plataforma. { valido, cupom?, erro? }. Válido: já fica guardado.
  async function conferirCupom(codigoDigitado) {
    const codigo = normalizarCupom(codigoDigitado);
    if (!codigo) return { valido: false, erro: tr('Digite o código do cupom.') };
    if (!FORMATO_CUPOM.test(codigo)) return { valido: false, erro: tr('Cupom inválido ou indisponível. Confira o código.') };
    let r;
    try {
      const resp = await fetch(APP_URL + '/api/solicitacoes?cupom=' + encodeURIComponent(codigo), { method: 'GET', credentials: 'omit', cache: 'no-store' });
      r = await resp.json();
    } catch (_) {
      return { valido: false, falhou: true, erro: tr('Não foi possível conferir o cupom agora. Verifique a conexão e tente de novo.') };
    }
    if (!r || !r.ok) return { valido: false, falhou: true, erro: tr('Não foi possível conferir o cupom agora. Tente de novo em instantes.') };
    if (!r.valido || !r.cupom) return { valido: false, erro: tr('Cupom inválido ou indisponível. Confira o código.') };
    const cupom = {
      codigo: String(r.cupom.codigo), percentual: Number(r.cupom.percentual),
      valor_faixa: r.cupom.valor_faixa == null ? null : Number(r.cupom.valor_faixa),
      percentual_faixa: r.cupom.percentual_faixa == null ? null : Number(r.cupom.percentual_faixa)
    };
    if (!FORMATO_CUPOM.test(cupom.codigo) || !(cupom.percentual > 0)) return { valido: false, erro: tr('Cupom inválido ou indisponível. Confira o código.') };
    salvarCupom(cupom);
    return { valido: true, cupom };
  }

  // Campo "Cupom de desconto" no fim do Monte sua solução.
  // alvo: elemento vazio; opcoes.valor(): { valor: número | null, aPartirDe: boolean } do investimento mostrado.
  function campoCupom(alvo, opcoes) {
    if (!alvo) return;
    const valorAtual = () => (opcoes && typeof opcoes.valor === 'function' ? opcoes.valor() : null) || { valor: null };
    const id = 'cupom-' + Math.random().toString(36).slice(2, 8);
    alvo.classList.add('cogit-cupom');
    function render(mensagem, tipo) {
      const cupom = cupomSalvo();
      const msg = mensagem ? '<p class="cogit-cupom-msg" data-tipo="' + (tipo || '') + '" role="status">' + esc(mensagem) + '</p>' : '<p class="cogit-cupom-msg" role="status"></p>';
      if (!cupom) {
        alvo.innerHTML = '<label class="cogit-cupom-rotulo" for="' + id + '">' + esc(tr('Tem um cupom de desconto?')) + '</label>'
          + '<div class="cogit-cupom-linha"><input type="text" id="' + id + '" maxlength="40" autocomplete="off" autocapitalize="characters" spellcheck="false" placeholder="' + esc(tr('Digite o código')) + '">'
          + '<button type="button" class="cogit-cupom-aplicar">' + esc(tr('Aplicar cupom')) + '</button></div>' + msg;
        const campo = alvo.querySelector('input');
        const botao = alvo.querySelector('.cogit-cupom-aplicar');
        const aplicar = async () => {
          botao.disabled = true;
          botao.textContent = tr('Conferindo...');
          const r = await conferirCupom(campo.value);
          if (r.valido) { render(tr('Cupom ' + r.cupom.codigo + ' aplicado com sucesso!'), 'ok'); alvo.querySelector('.cogit-cupom-remover').focus(); return; }
          botao.disabled = false;
          botao.textContent = tr('Aplicar cupom');
          const el = alvo.querySelector('.cogit-cupom-msg');
          el.textContent = r.erro;
          el.dataset.tipo = 'erro';
          campo.focus();
        };
        botao.addEventListener('click', aplicar);
        // Enter no campo aplica o cupom (e não envia o formulário em volta)
        campo.addEventListener('keydown', e => { if (e.key === 'Enter') { e.preventDefault(); aplicar(); } });
        return;
      }
      const v = valorAtual();
      let resumo;
      if (v.valor > 0) {
        const p = percentualDoCupom(cupom, v.valor);
        const desconto = Math.round(v.valor * p) / 100;
        resumo = v.aPartirDe
          ? tr(pct(p) + ' de desconto: − ' + brl(desconto) + ' sobre a estimativa (a partir de ' + brl(v.valor - desconto) + ').')
          : tr(pct(p) + ' de desconto: − ' + brl(desconto) + '. Novo total: ' + brl(v.valor - desconto) + '.');
      } else {
        resumo = regraDoCupom(cupom);
      }
      alvo.innerHTML = '<div class="cogit-cupom-aplicado"><p><strong>' + esc(tr('Cupom ' + cupom.codigo + ' aplicado')) + '</strong>'
        + '<span class="cogit-cupom-desconto">' + esc(resumo) + '</span>'
        + '<small>' + esc(regraDoCupom(cupom) + ' ' + tr('O cupom vai junto para a plataforma e o desconto entra no pagamento, sobre o valor aprovado pela equipe.')) + '</small></p>'
        + '<button type="button" class="cogit-cupom-remover">' + esc(tr('Remover cupom')) + '</button></div>' + msg;
      alvo.querySelector('.cogit-cupom-remover').addEventListener('click', () => {
        removerCupom();
        render(tr('Cupom removido.'), 'ok');
        alvo.querySelector('input').focus();
      });
    }
    render();
    return { atualizar: () => render() };
  }

  return { appUrl: APP_URL, montar, link, irParaPlataforma, enviarComPersonalizacao, salvarSessao, lerSessao, limparSessao,
    cupomSalvo, conferirCupom, removerCupom, percentualDoCupom, campoCupom };
})();
