#!/usr/bin/env python3
"""Gera os modelos prontos de SITE INSTITUCIONAL e PORTFÓLIO por nível (básico, intermediário e
profissional), editáveis pelo mesmo painel "Personalizar" das landing pages.

    python3 tools/templates/build-tiers.py            # gera os 6 modelos
    python3 tools/templates/build-tiers.py --check    # falha se algum arquivo gerado estiver desatualizado

Cada modelo é uma página única em templates/<pasta>/ com:
  index.html, privacidade.html, 404.html          (gerados aqui, a partir dos blocos abaixo)
  css/base.css, js/site.js, js/editor.js           (cópias de tools/templates/base/, ver sync-landing.mjs)
  css/styles.css                                   (identidade visual do nível; escrito à mão)
  fonts/, favicon.svg, site.webmanifest, robots.txt, site.config.json

O HTML usa as marcações do painel (ver o cabeçalho de tools/templates/base/landing-editor.js):
data-k (texto), data-href (link), data-img (imagem), data-section (seção), data-optional (seção que o
cliente adiciona), data-items/data-item (itens que o cliente oculta e reordena).
Edite o conteúdo aqui, não nos index.html gerados.
"""
import json
import shutil
import sys
from html import escape
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
CHECK = '--check' in sys.argv
stale = []


def e(s):
    return escape(str(s), quote=True)


# ── Ícones (traço 24×24) ─────────────────────────────────────────────
ICONS = {
    'sun': '<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/>',
    'bolt': '<path d="M13 2 4 14h7l-1 8 9-12h-7z"/>',
    'tool': '<path d="M14.7 6.3a4 4 0 0 0-5.4 5.4L3 18l3 3 6.3-6.3a4 4 0 0 0 5.4-5.4l-2.5 2.5-2.5-2.5z"/>',
    'chart': '<path d="M4 20V10M10 20V4M16 20v-7M22 20H2"/>',
    'shield': '<path d="M12 3l7 3v6c0 4.4-3 7.6-7 9-4-1.4-7-4.6-7-9V6z"/><path d="M9 12l2 2 4-4"/>',
    'clock': '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
    'wallet': '<path d="M4 7h16v12H4zM8 7V5h8v2M4 12h16"/>',
    'leaf': '<path d="M5 19c8 0 14-6 14-14-8 0-14 6-14 14zM5 19l7-7"/>',
    'heart': '<path d="M12 20s-7-4.4-7-10a4 4 0 0 1 7-2.6A4 4 0 0 1 19 10c0 5.6-7 10-7 10z"/>',
    'pulse': '<path d="M3 12h4l2-5 4 10 2-5h6"/>',
    'apple': '<path d="M12 7c-1-2-3-3-5-2-3 1-3 6-1 10 1 2 3 4 4 4s1.5-.5 2-.5 1 .5 2 .5 3-2 4-4c2-4 2-9-1-10-2-1-4 0-5 2zM12 7c0-2 1-4 3-4"/>',
    'mind': '<path d="M9 18h6M10 21h4M12 3a6 6 0 0 0-4 10.5c.7.7 1 1.5 1 2.5h6c0-1 .3-1.8 1-2.5A6 6 0 0 0 12 3z"/>',
    'body': '<circle cx="12" cy="5" r="2"/><path d="M5 9l7 1 7-1M12 10v5l-3 6M12 15l3 6"/>',
    'flask': '<path d="M9 3h6M10 3v6l-5 9a2 2 0 0 0 2 3h10a2 2 0 0 0 2-3l-5-9V3M7.5 15h9"/>',
    'users': '<circle cx="9" cy="8" r="3"/><path d="M3 20a6 6 0 0 1 12 0M16 5a3 3 0 0 1 0 6M18 14a5 5 0 0 1 3 6"/>',
    'star': '<path d="M12 3l2.7 5.6 6.1.9-4.4 4.3 1 6.1L12 17l-5.4 2.9 1-6.1L3.2 9.5l6.1-.9z"/>',
    'map': '<path d="M12 21s-7-6-7-11a7 7 0 0 1 14 0c0 5-7 11-7 11z"/><circle cx="12" cy="10" r="2.5"/>',
    'calendar': '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18M8 3v4M16 3v4"/>',
    'cloud': '<path d="M7 18a5 5 0 0 1-.6-10A6 6 0 0 1 18 9a4.5 4.5 0 0 1-1 9z"/>',
    'lock': '<rect x="4" y="10" width="16" height="11" rx="2"/><path d="M8 10V7a4 4 0 0 1 8 0v3"/>',
    'headset': '<path d="M4 14v-2a8 8 0 0 1 16 0v2M4 14h3v6H5a1 1 0 0 1-1-1zM20 14h-3v6h2a1 1 0 0 0 1-1z"/>',
    'cpu': '<rect x="6" y="6" width="12" height="12" rx="2"/><path d="M9 2v4M15 2v4M9 18v4M15 18v4M2 9h4M2 15h4M18 9h4M18 15h4"/>',
    'network': '<rect x="9" y="3" width="6" height="5" rx="1"/><rect x="3" y="16" width="6" height="5" rx="1"/><rect x="15" y="16" width="6" height="5" rx="1"/><path d="M12 8v4M6 16v-2h12v2"/>',
    'code': '<path d="M8 8l-4 4 4 4M16 8l4 4-4 4M14 4l-4 16"/>',
    'target': '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1"/>',
    'award': '<circle cx="12" cy="9" r="6"/><path d="M8.5 14L7 22l5-3 5 3-1.5-8"/>',
    'compass': '<circle cx="12" cy="12" r="9"/><path d="M15.5 8.5l-2 5-5 2 2-5z"/>',
    'pen': '<path d="M12 20h9M16.5 3.5a2.1 2.1 0 0 1 3 3L7 19l-4 1 1-4z"/>',
    'camera': '<path d="M4 8h3l2-3h6l2 3h3v11H4z"/><circle cx="12" cy="13" r="3.5"/>',
    'layers': '<path d="M12 3l9 5-9 5-9-5zM3 13l9 5 9-5"/>',
    'home': '<path d="M3 11l9-7 9 7M5 9.5V20h14V9.5M10 20v-6h4v6"/>',
    'ruler': '<path d="M3 17 17 3l4 4L7 21zM7 13l2 2M10 10l2 2M13 7l2 2"/>',
    'chat': '<path d="M21 12a8 8 0 0 1-11.6 7.1L4 20l1-4.6A8 8 0 1 1 21 12z"/>',
    'check': '<path d="M5 12.5l4.5 4.5L19 7.5"/>',
    'mail': '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3 7l9 6 9-6"/>',
    'phone': '<path d="M5 4h4l2 5-2.5 1.5a11 11 0 0 0 5 5L15 13l5 2v4a1 1 0 0 1-1 1A16 16 0 0 1 4 5a1 1 0 0 1 1-1"/>',
    'whatsapp': '<path d="M21 12a8 8 0 0 1-11.6 7.1L4 20l1-4.6A8 8 0 1 1 21 12z"/>',
    'pin': '<path d="M12 21s-7-6-7-11a7 7 0 0 1 14 0c0 5-7 11-7 11z"/><circle cx="12" cy="10" r="2.5"/>',
    'hours': '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
    'globe': '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3a14 14 0 0 1 0 18M12 3a14 14 0 0 0 0 18"/>',
}
SOCIAL = {
    'instagram': ('Instagram', '<rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.5" cy="6.5" r="1" fill="currentColor" stroke="none"/>'),
    'facebook': ('Facebook', '<path d="M14 8h3V4h-3a4 4 0 0 0-4 4v3H7v4h3v6h4v-6h3l1-4h-4V8z"/>'),
    'linkedin': ('LinkedIn', '<rect x="3" y="3" width="18" height="18" rx="3"/><path d="M8 10v7M8 7v.01M12 17v-4a2 2 0 0 1 4 0v4M12 10v7"/>'),
    'youtube': ('YouTube', '<rect x="2" y="5" width="20" height="14" rx="4"/><path d="M10 9l5 3-5 3z" fill="currentColor"/>'),
    'behance': ('Behance', '<path d="M3 6h5a3 3 0 0 1 0 6H3zM3 12h6a3 3 0 0 1 0 6H3zM14 14h7a3.5 3.5 0 0 0-7 0 3.5 3.5 0 0 0 6 2.5M15 7h5"/>'),
    'github': ('GitHub', '<path d="M9 19c-4 1.5-4-2-6-2.5M15 21v-3.5a3 3 0 0 0-1-2.5c3 0 6-1.5 6-6.5a5 5 0 0 0-1.3-3.5 4.6 4.6 0 0 0-.1-3.5s-1.1-.3-3.6 1.4a12 12 0 0 0-6.5 0C5.9 2.7 4.8 3 4.8 3a4.6 4.6 0 0 0-.1 3.5A5 5 0 0 0 3.4 10c0 5 3 6.5 6 6.5a3 3 0 0 0-1 2.5V21"/>'),
    'pinterest': ('Pinterest', '<circle cx="12" cy="12" r="9"/><path d="M10.5 9.5c0-1.7 1.3-2.8 2.8-2.8 1.8 0 2.7 1.2 2.7 2.8 0 2-1.1 3.8-2.6 3.8-.9 0-1.5-.7-1.3-1.6M11.5 12l-1.8 8"/>'),
}


def icon(name):
    return f'<svg viewBox="0 0 24 24" aria-hidden="true">{ICONS[name]}</svg>'


# ── Peças com as marcações do painel ─────────────────────────────────
def tx(tag, key, label, text, cls='', multi=False, extra=''):
    c = f' class="{cls}"' if cls else ''
    m = ' data-multi' if multi else ''
    return f'<{tag}{c} data-k="{key}" data-label="{e(label)}"{m}{extra}>{e(text)}</{tag}>'


def link(key, label, text, href, href_label, cls='btn', extra='', textkey=None):
    c = f' class="{cls}"' if cls else ''
    return f'<a{c} href="{e(href)}" data-href="{key}" data-label-href="{e(href_label)}" data-k="{textkey or key}" data-label="{e(label)}"{extra}>{e(text)}</a>'


class Page:
    """Uma página: numera os espaços de imagem (IMAGEM 1, 2, 3...) na ordem em que aparecem."""

    def __init__(self):
        self.n = 0

    def slot(self, label, ratio='r-wide', tag='figure', cls=''):
        self.n += 1
        c = ' '.join(x for x in ['slot', ratio, cls] if x)
        return f'<{tag} class="{c}" data-img="{self.n}" data-img-label="{e(label)}"></{tag}>'


def section(sid, key, label, inner, cls='section', optional=False, wrap=True):
    opt = ' data-optional' if optional else ''
    body = f'<div class="wrap">\n{inner}\n      </div>' if wrap else inner
    return (f'    <section class="{cls}" id="{sid}" data-section="{key}" data-section-label="{e(label)}"{opt} aria-labelledby="{sid}-t">\n'
            f'      {body}\n    </section>')


def head(sid, p, eyebrow, title, text=None, center=False, side=''):
    cls = 'section-head' + (' center' if center else '') + (' section-head-row' if side else '')
    parts = [tx('p', f'{p}.eyebrow', 'Chamada da seção', eyebrow, 'eyebrow'),
             tx('h2', f'{p}.title', 'Título da seção', title, multi=True, extra=f' id="{sid}-t"')]
    if text:
        parts.append(tx('p', f'{p}.text', 'Descrição da seção', text, multi=True))
    if side:
        return f'        <div class="{cls}">\n          <div>{"".join(parts)}</div>\n          {side}\n        </div>'
    return f'        <div class="{cls}">\n          ' + '\n          '.join(parts) + '\n        </div>'


def items(group, label, cls, children, tag='div'):
    return f'        <{tag} class="{cls}" data-items="{group}" data-items-label="{e(label)}">\n' + '\n'.join(children) + f'\n        </{tag}>'


# ── Blocos de seção reutilizados pelos modelos ───────────────────────
def header(d):
    nav = '\n'.join(f'        <a href="#{sid}" data-k="nav.{k}" data-label="Menu: {e(lb)}">{e(lb)}</a>' for sid, k, lb in d['nav'])
    tag = d.get('tagline')
    name = (f'<span class="brand-name"><span data-k="brand.name" data-label="Nome da empresa">{e(d["brand"])}</span>'
            + (tx('small', 'brand.tagline', 'Complemento do nome (ex.: área de atuação)', tag) if tag else '') + '</span>')
    if not tag:
        name = f'<span class="brand-name" data-k="brand.name" data-label="Nome da empresa">{e(d["brand"])}</span>'
    cta = link('nav.cta', 'Botão do menu', d['cta'][0], d['cta'][1], 'Link do botão do menu', 'btn btn-sm')
    return f'''  <header class="header" data-header>
    <div class="wrap header-in">
      <a class="brand" href="#inicio" aria-label="Início">
        <span class="brand-logo" data-logo hidden><img alt="" data-logo-img></span>
        <span class="brand-mark" data-brand-mark aria-hidden="true">{e(d["brand"][0])}</span>
        {name}
      </a>
      <nav class="nav" id="menu" aria-label="Principal" data-nav>
{nav}
        {cta}
      </nav>
      <button class="menu-btn" type="button" aria-expanded="false" aria-controls="menu" data-menu-btn>
        <span class="sr-only">Abrir menu</span><span class="menu-bars" aria-hidden="true"></span>
      </button>
    </div>
  </header>'''


def hero_actions(h):
    out = [link('hero.cta1', 'Botão principal', h['cta1'][0], h['cta1'][1], 'Link do botão principal')]
    if h.get('cta2'):
        out.append(link('hero.cta2', 'Botão secundário', h['cta2'][0], h['cta2'][1], 'Link do botão secundário', h.get('cta2_cls', 'btn btn-line')))
    return '<div class="hero-actions">' + ''.join(out) + '</div>'


def hero_points(points):
    lis = ''.join(f'<li>{icon("check")}{tx("span", f"hero.p{i}", f"Destaque {i}", p)}</li>' for i, p in enumerate(points, 1))
    return f'<ul class="hero-points">{lis}</ul>'


def hero_copy(h):
    parts = [tx('p', 'hero.eyebrow', 'Chamada acima do título', h['eyebrow'], 'eyebrow'),
             tx('h1', 'hero.title', 'Título principal', h['title'], multi=True),
             tx('p', 'hero.subtitle', 'Descrição', h['subtitle'], 'lead', multi=True),
             hero_actions(h)]
    if h.get('points'):
        parts.append(hero_points(h['points']))
    return '\n          '.join(parts)


def hero_split(pg, h, cls='hero', ratio='r-hero', rev=False):
    img = pg.slot(h['img'], ratio)
    copy = f'<div class="hero-copy">\n          {hero_copy(h)}\n        </div>'
    a, b = (img, copy) if rev else (copy, img)
    return f'''    <section class="{cls}" id="inicio" data-section="hero" data-section-label="Início (apresentação)">
      <div class="wrap hero-grid">
        {a}
        {b}
      </div>
    </section>'''


def hero_center(pg, h, cls='hero hero-center', ratio='r-banner'):
    img = pg.slot(h['img'], ratio, cls='hero-banner') if h.get('img') else ''
    return f'''    <section class="{cls}" id="inicio" data-section="hero" data-section-label="Início (apresentação)">
      <div class="wrap">
        <div class="hero-copy">
          {hero_copy(h)}
        </div>
        {img}
      </div>
    </section>'''


def about(pg, sid, d, cls='section', rev=False, optional=False, label='Sobre'):
    extra = []
    for t in d.get('texts', []):
        extra.append(tx('p', t[0], t[1], t[2], multi=True))
    if d.get('mvv'):
        lis = ''.join(f'<li><strong data-k="about.{k}.t" data-label="{e(n)}: título">{e(n)}</strong>{tx("span", f"about.{k}.d", f"{n}: texto", v, multi=True)}</li>'
                      for k, n, v in d['mvv'])
        extra.append(f'<ul class="mvv">{lis}</ul>')
    if d.get('facts'):
        lis = ''.join(f'<li>{tx("strong", f"about.f{i}.n", f"Destaque {i}: número", n)}{tx("span", f"about.f{i}.t", f"Destaque {i}: descrição", t)}</li>'
                      for i, (n, t) in enumerate(d['facts'], 1))
        extra.append(f'<ul class="facts">{lis}</ul>')
    if d.get('cta'):
        extra.append(link('about.cta', 'Botão da seção', d['cta'][0], d['cta'][1], 'Link do botão da seção', 'link-arrow'))
    img = pg.slot(d['img'], d.get('ratio', 'r-portrait'), cls='slot-about')
    copy = ('<div class="about-copy">\n          '
            + tx('p', 'about.eyebrow', 'Chamada da seção', d['eyebrow'], 'eyebrow') + '\n          '
            + tx('h2', 'about.title', 'Título da seção', d['title'], multi=True, extra=f' id="{sid}-t"') + '\n          '
            + '\n          '.join(extra) + '\n        </div>')
    inner = f'''        <div class="split{' split-rev' if rev else ''}">
        {img}
        {copy}
        </div>'''
    return section(sid, 'sobre', d.get('label', label), inner, cls, optional)


def services(pg, sid, d, cls='section', grid='grid-3', with_img=False, optional=False):
    cards = []
    for i, s in enumerate(d['items'], 1):
        p = f'svc{i}'
        top = pg.slot(f'Serviço {i}: {s["title"]}', 'r-wide') if with_img else f'<span class="card-icon" aria-hidden="true">{icon(s["icon"])}</span>'
        feats = ''
        if s.get('feats'):
            feats = '<ul class="feats">' + ''.join(tx('li', f'{p}.f{j}', f'Serviço {i}: característica {j}', f) for j, f in enumerate(s['feats'], 1)) + '</ul>'
        more = link(f'{p}.link', f'Serviço {i}: texto do link', s.get('link', 'Saiba mais'), '#contato', f'Serviço {i}: link (vazio oculta)', 'link-arrow') if d.get('links', True) else ''
        cards.append(f'''          <article class="card" data-item="{p}" data-item-label="Serviço {i}">
            {top}
            {tx('h3', f'{p}.title', f'Serviço {i}: nome', s['title'])}
            {tx('p', f'{p}.text', f'Serviço {i}: descrição', s['text'], multi=True)}
            {feats}{more}
          </article>''')
    inner = head(sid, 'services', d['eyebrow'], d['title'], d.get('text'), d.get('center', False)) + '\n' + items('servicos', 'Serviços', grid, cards)
    return section(sid, 'servicos', d.get('label', 'Serviços'), inner, cls, optional)


def benefits(sid, d, cls='section', cols='', optional=False):
    lis = []
    for i, b in enumerate(d['items'], 1):
        lis.append(f'''          <li class="benefit" data-item="ben{i}" data-item-label="Diferencial {i}">
            <span class="benefit-icon" aria-hidden="true">{icon(b["icon"])}</span>
            <div>{tx('h3', f'ben{i}.title', f'Diferencial {i}: título', b['title'])}{tx('p', f'ben{i}.text', f'Diferencial {i}: descrição', b['text'], multi=True)}</div>
          </li>''')
    inner = head(sid, 'benefits', d['eyebrow'], d['title'], d.get('text'), d.get('center', False)) + '\n' + items('diferenciais', 'Diferenciais', f'benefits {cols}'.strip(), lis, 'ul')
    return section(sid, 'diferenciais', d.get('label', 'Diferenciais'), inner, cls, optional)


def stats_list(prefix, data, group='numeros'):
    lis = ''.join(f'<li class="stat" data-item="{prefix}{i}" data-item-label="Número {i}">{tx("strong", f"{prefix}{i}.n", f"Número {i}", n)}{tx("span", f"{prefix}{i}.t", f"Número {i}: descrição", t)}</li>'
                  for i, (n, t) in enumerate(data, 1))
    return f'<ul class="stats" data-items="{group}" data-items-label="Números">{lis}</ul>'


def stats(sid, d, cls='section', optional=False):
    inner = head(sid, 'stats', d['eyebrow'], d['title'], d.get('text')) + '\n        ' + stats_list('num', d['items'])
    return section(sid, 'numeros', d.get('label', 'Números e resultados'), inner, cls, optional)


def steps(sid, d, cls='section', optional=False):
    lis = ''.join(f'''
          <li class="step" data-item="st{i}" data-item-label="Etapa {i}">{tx('h3', f'st{i}.title', f'Etapa {i}: título', s[0])}{tx('p', f'st{i}.text', f'Etapa {i}: descrição', s[1], multi=True)}</li>''' for i, s in enumerate(d['items'], 1))
    inner = head(sid, 'steps', d['eyebrow'], d['title'], d.get('text')) + f'\n        <ol class="steps" data-items="etapas" data-items-label="Etapas">{lis}\n        </ol>'
    return section(sid, 'processo', d.get('label', 'Como trabalhamos'), inner, cls, optional)


def gallery(pg, sid, d, cls='section', key='galeria', optional=False):
    figs = []
    for i, g in enumerate(d['items'], 1):
        wide = ' class="wide"' if g.get('wide') else ''
        figs.append(f'''          <figure{wide} data-item="gal{i}" data-item-label="Foto {i}">
            {pg.slot(f'Galeria: foto {i}', g.get('ratio', 'r-square'), tag='div')}
            {tx('figcaption', f'gal{i}.cap', f'Foto {i}: legenda', g['cap'])}
          </figure>''')
    inner = head(sid, 'gallery', d['eyebrow'], d['title'], d.get('text')) + '\n' + items('galeria', 'Fotos', 'gallery', figs)
    return section(sid, key, d.get('label', 'Galeria'), inner, cls, optional)


def projects(pg, sid, d, cls='section', key='projetos', grid='projects', cats=None, optional=False, prefix='prj', head_html=None):
    arts = []
    for i, p in enumerate(d['items'], 1):
        k = f'{prefix}{i}'
        cat_attr = f' data-cat="{p["cat"]}"' if cats else ''
        if cats:
            cname = dict((c[0], c[1]) for c in cats)[p['cat']]
            cat = f'<span class="project-cat" data-k="cat.{p["cat"]}" data-label="Categoria: {e(cname)}">{e(cname)}</span>'
        else:
            cat = tx('span', f'{k}.cat', f'Projeto {i}: categoria', p['cat'], 'project-cat') if p.get('cat') else ''
        tags = ''
        if p.get('tags'):
            tags = '<ul class="tags">' + ''.join(tx('li', f'{k}.tag{j}', f'Projeto {i}: tag {j}', t) for j, t in enumerate(p['tags'], 1)) + '</ul>'
        result = tx('p', f'{k}.result', f'Projeto {i}: resultado', p['result'], 'result') if p.get('result') else ''
        more = ''
        if p.get('link'):
            more = link(f'{k}.link', f'Projeto {i}: texto do link', p['link'][0], p['link'][1], f'Projeto {i}: link (vazio oculta)', 'link-arrow')
        text = tx('p', f'{k}.text', f'Projeto {i}: descrição', p['text'], multi=True) if p.get('text') else ''
        arts.append(f'''          <article class="project" data-item="{k}" data-item-label="Projeto {i}"{cat_attr}>
            {pg.slot(f'Projeto {i}: {p["title"]}', p.get('ratio', 'r-wide'), tag='div')}
            {cat}{tx('h3', f'{k}.title', f'Projeto {i}: nome', p['title'])}
            {text}{tags}{result}{more}
          </article>''')
    hd = head_html if head_html is not None else head(sid, key, d['eyebrow'], d['title'], d.get('text'))
    filters = ''
    if cats:
        btns = '<button type="button" class="filter" data-filter="todos" aria-pressed="true" data-k="cat.todos" data-label="Filtro: todos os trabalhos">Todos</button>' + ''.join(
            f'<button type="button" class="filter" data-filter="{c[0]}" aria-pressed="false" data-k="cat.{c[0]}" data-label="Categoria: {e(c[1])}">{e(c[1])}</button>' for c in cats)
        filters = f'\n        <div class="filters" data-filters="{sid}-lista" role="group" aria-label="Filtrar por categoria" hidden>{btns}</div>'
    lst = items(key, 'Projetos', grid, arts).replace(f'<div class="{grid}"', f'<div class="{grid}" id="{sid}-lista"', 1) if cats else items(key, 'Projetos', grid, arts)
    inner = hd + filters + '\n' + lst
    return section(sid, key, d.get('label', 'Projetos'), inner, cls, optional)


def testimonials(sid, d, cls='section section-alt', cols='', optional=False, stars=False):
    figs = []
    for i, q in enumerate(d['items'], 1):
        st = '<p class="stars" aria-label="Avaliação 5 de 5"><span aria-hidden="true">★★★★★</span></p>' if stars else ''
        figs.append(f'''          <figure class="quote" data-item="dep{i}" data-item-label="Depoimento {i}">
            {st}<blockquote>{tx('p', f't{i}.text', f'Depoimento {i}: texto', q[0], multi=True)}</blockquote>
            <figcaption><span class="quote-avatar" aria-hidden="true" data-initial-of="t{i}.name">{e(q[1][0])}</span><span>{tx('strong', f't{i}.name', f'Depoimento {i}: nome', q[1])}{tx('small', f't{i}.role', f'Depoimento {i}: descrição', q[2])}</span></figcaption>
          </figure>''')
    inner = head(sid, 'testi', d['eyebrow'], d['title'], d.get('text')) + '\n' + items('depoimentos', 'Depoimentos', f'quotes {cols}'.strip(), figs)
    return section(sid, 'depoimentos', d.get('label', 'Depoimentos'), inner, cls, optional)


def faq(sid, d, cls='section', optional=False):
    dets = ''.join(f'''
          <details data-item="faq{i}" data-item-label="Pergunta {i}">{tx('summary', f'faq{i}.q', f'Pergunta {i}', q)}{tx('p', f'faq{i}.a', f'Resposta {i}', a, multi=True)}</details>''' for i, (q, a) in enumerate(d['items'], 1))
    inner = head(sid, 'faq', d['eyebrow'], d['title'], d.get('text')) + f'\n        <div class="faq" data-items="perguntas" data-items-label="Perguntas">{dets}\n        </div>'
    return section(sid, 'faq', d.get('label', 'Perguntas frequentes'), inner, cls, optional)


def logos(pg, sid, d, cls='section', optional=False):
    slots = '\n'.join(f'          <div data-item="logo{i}" data-item-label="Logotipo {i}">{pg.slot(f"Logotipo {i} (cliente ou parceiro)", "r-logo", tag="div")}</div>' for i in range(1, d['n'] + 1))
    inner = head(sid, 'logos', d['eyebrow'], d['title'], d.get('text'), center=True) + '\n' + items('logos', 'Logotipos', 'logos', [slots])
    return section(sid, 'clientes', d.get('label', 'Clientes e parceiros'), inner, cls, optional)


def team(pg, sid, d, cls='section', optional=False):
    figs = '\n'.join(f'''          <figure class="person" data-item="eq{i}" data-item-label="Pessoa {i}">
            {pg.slot(f'Equipe: pessoa {i}', 'r-portrait', tag='div')}
            {tx('strong', f'eq{i}.name', f'Pessoa {i}: nome', n)}{tx('span', f'eq{i}.role', f'Pessoa {i}: cargo', r)}
          </figure>''' for i, (n, r) in enumerate(d['items'], 1))
    inner = head(sid, 'team', d['eyebrow'], d['title'], d.get('text')) + '\n' + items('equipe', 'Pessoas', 'team', [figs])
    return section(sid, 'equipe', d.get('label', 'Equipe'), inner, cls, optional)


def skills(sid, d, cls='section', optional=False):
    groups = []
    for i, g in enumerate(d['items'], 1):
        chips = ''.join(tx('li', f'sk{i}.c{j}', f'Grupo {i}: habilidade {j}', c) for j, c in enumerate(g['chips'], 1))
        desc = tx('p', f'sk{i}.text', f'Grupo {i}: descrição', g['text'], multi=True) if g.get('text') else ''
        groups.append(f'''          <div class="skill-group" data-item="sk{i}" data-item-label="Grupo de habilidades {i}">
            {tx('h3', f'sk{i}.title', f'Grupo {i}: título', g['title'])}{desc}
            <ul class="chips">{chips}</ul>
          </div>''')
    inner = head(sid, 'skills', d['eyebrow'], d['title'], d.get('text')) + '\n' + items('habilidades', 'Grupos de habilidades', 'skills', groups)
    return section(sid, 'habilidades', d.get('label', 'Habilidades'), inner, cls, optional)


def timeline(sid, d, cls='section', key='experiencias', optional=False, prefix='xp'):
    lis = '\n'.join(f'''          <li class="xp" data-item="{prefix}{i}" data-item-label="Experiência {i}">
            {tx('span', f'{prefix}{i}.when', f'Experiência {i}: período', x[0], 'xp-when')}
            <div>{tx('h3', f'{prefix}{i}.role', f'Experiência {i}: cargo ou título', x[1])}{tx('span', f'{prefix}{i}.where', f'Experiência {i}: empresa ou local', x[2], 'xp-where')}{tx('p', f'{prefix}{i}.text', f'Experiência {i}: descrição', x[3], multi=True)}</div>
          </li>''' for i, x in enumerate(d['items'], 1))
    inner = head(sid, key, d['eyebrow'], d['title'], d.get('text')) + f'\n        <ol class="timeline" data-items="{key}" data-items-label="Experiências">\n{lis}\n        </ol>'
    return section(sid, key, d.get('label', 'Experiências'), inner, cls, optional)


def cta_band(sid, d, cls='section', optional=False):
    inner = f'''        <div class="cta-band">
          <div>{tx('h2', 'cta.title', 'Chamada final: título', d['title'], multi=True, extra=f' id="{sid}-t"')}{tx('p', 'cta.text', 'Chamada final: texto', d['text'], multi=True)}</div>
          {link('cta.button', 'Chamada final: botão', d['button'][0], d['button'][1], 'Chamada final: link do botão')}
        </div>'''
    return section(sid, 'chamada', d.get('label', 'Chamada para ação'), inner, cls, optional)


def contact_items(c, prefix='contact'):
    out = []
    if c.get('whatsapp'):
        out.append(f'<li>{icon("whatsapp")}' + link(f'{prefix}.whatsapp', 'WhatsApp (texto)', c['whatsapp'][0], c['whatsapp'][1], 'WhatsApp (link)', '', textkey=f'{prefix}.whatsappText') + '</li>')
    if c.get('email'):
        out.append(f'<li>{icon("mail")}' + link(f'{prefix}.email', 'E-mail (texto)', c['email'], 'mailto:' + c['email'], 'E-mail (link)', '', textkey=f'{prefix}.emailText') + '</li>')
    if c.get('phone'):
        out.append(f'<li>{icon("phone")}' + link(f'{prefix}.phone', 'Telefone (texto)', c['phone'][0], c['phone'][1], 'Telefone (link)', '', textkey=f'{prefix}.phoneText') + '</li>')
    if c.get('address'):
        out.append(f'<li>{icon("pin")}' + tx('span', f'{prefix}.address', 'Endereço', c['address'], multi=True) + '</li>')
    if c.get('hours'):
        out.append(f'<li>{icon("hours")}' + tx('span', f'{prefix}.hours', 'Horário de atendimento', c['hours']) + '</li>')
    return out


def socials(names):
    lis = []
    for n in names:
        label, path = SOCIAL[n]
        href = f'https://{n}.com/'
        lis.append(f'<li><a href="{href}" data-href="social.{n}" data-label-href="{label} (vazio oculta)" aria-label="{label}"><svg viewBox="0 0 24 24" aria-hidden="true">{path}</svg></a></li>')
    return '<ul class="social" aria-label="Redes sociais">' + ''.join(lis) + '</ul>'


def contact(sid, d, c, cls='section', label='Contato'):
    fields = [('nome', 'name', 'Nome', 'text', 'name', True)]
    fields += [('email', 'email', 'E-mail', 'email', 'email', True)]
    if d.get('phone_field'):
        fields.append(('telefone', 'phone', 'Telefone ou WhatsApp', 'tel', 'tel', False))
    if d.get('company_field'):
        fields.append(('empresa', 'company', d.get('company_label', 'Empresa'), 'text', 'organization', False))
    rows = []
    for name, k, lb, typ, ac, req in fields:
        rows.append(f'''          <div class="field">
            <label for="f-{name}" data-k="form.{k}" data-label="Formulário: rótulo do campo {e(lb.lower())}">{e(lb)}</label>
            <input id="f-{name}" name="{name}" type="{typ}" autocomplete="{ac}"{' required' if req else ''}>
          </div>''')
    pairs = []
    for i in range(0, len(rows), 2):
        chunk = rows[i:i + 2]
        pairs.append(f'          <div class="form-row">\n' + '\n'.join(chunk) + '\n          </div>' if len(chunk) == 2 else chunk[0])
    form = f'''        <form class="form" data-form novalidate>
{chr(10).join(pairs)}
          <div class="field">
            <label for="f-msg" data-k="form.message" data-label="Formulário: rótulo da mensagem">{e(d.get('message_label', 'Mensagem'))}</label>
            <textarea id="f-msg" name="mensagem" rows="5" required></textarea>
          </div>
          <label class="consent"><input type="checkbox" name="consentimento" value="sim" required><span data-k="form.consent" data-label="Formulário: consentimento (LGPD)" data-multi>Concordo em ser contatado e com o uso dos meus dados para responder esta mensagem.</span></label>
          <button class="btn btn-block" type="submit" data-k="form.submit" data-label="Formulário: botão de envio">{e(d.get('submit', 'Enviar mensagem'))}</button>
          <p class="form-status" data-form-status role="status" hidden></p>
        </form>'''
    lis = '\n            '.join(contact_items(c))
    inner = f'''        <div class="contact-grid">
        <div class="contact-copy" data-reveal>
          {tx('p', 'contact.eyebrow', 'Chamada da seção', d['eyebrow'], 'eyebrow')}
          {tx('h2', 'contact.title', 'Título convidativo', d['title'], multi=True, extra=f' id="{sid}-t"')}
          {tx('p', 'contact.text', 'Mensagem de incentivo', d['text'], multi=True)}
          <ul class="contact-list">
            {lis}
          </ul>
          {socials(c.get('social', []))}
        </div>
{form}
        </div>'''
    return section(sid, 'contato', d.get('label', label), inner, cls)


def footer(d, c):
    nav = '\n'.join(f'          <li><a href="#{sid}" data-k="nav.{k}" data-label="Menu: {e(lb)}">{e(lb)}</a></li>' for sid, k, lb in d['nav'])
    cl = []
    if c.get('whatsapp'):
        cl.append(f'<li><a href="{e(c["whatsapp"][1])}" data-href="contact.whatsapp" data-label-href="WhatsApp (link)" data-k="contact.whatsappText" data-label="WhatsApp (texto)">{e(c["whatsapp"][0])}</a></li>')
    if c.get('email'):
        cl.append(f'<li><a href="mailto:{e(c["email"])}" data-href="contact.email" data-label-href="E-mail (link)" data-k="contact.emailText" data-label="E-mail (texto)">{e(c["email"])}</a></li>')
    if c.get('address'):
        cl.append(f'<li><span data-k="contact.address" data-label="Endereço" data-multi>{e(c["address"])}</span></li>')
    if c.get('hours'):
        cl.append(f'<li><span data-k="contact.hours" data-label="Horário de atendimento">{e(c["hours"])}</span></li>')
    return f'''  <footer class="footer" data-section="footer" data-section-label="Rodapé">
    <div class="wrap footer-grid">
      <div class="footer-brand">
        <p class="footer-name"><span class="brand-mark" data-brand-mark aria-hidden="true">{e(d['brand'][0])}</span><span data-k="brand.name" data-label="Nome da empresa">{e(d['brand'])}</span></p>
        {tx('p', 'footer.text', 'Rodapé: descrição', d['footer_text'], multi=True)}
        {socials(c.get('social', []))}
      </div>
      <nav aria-label="Seções">
        {tx('p', 'footer.navTitle', 'Rodapé: título da navegação', 'Navegação', 'footer-title')}
        <ul class="footer-list" data-nav-links>
{nav}
          <li><a href="#contato" data-k="nav.contato" data-label="Menu: Contato">Contato</a></li>
        </ul>
      </nav>
      <div>
        {tx('p', 'footer.contactTitle', 'Rodapé: título dos contatos', 'Contato', 'footer-title')}
        <ul class="footer-list">
          {''.join(cl)}
        </ul>
      </div>
    </div>
    <div class="wrap footer-bottom">
      <p>© <span data-year>2026</span> {tx('span', 'footer.copy', 'Rodapé: direitos autorais', d['brand'] + '. Todos os direitos reservados.')}</p>
      <ul class="footer-legal">
        <li><a href="privacidade.html" data-href="footer.privacy" data-label-href="Política de privacidade: link (vazio oculta)" data-k="footer.privacyText" data-label="Rodapé: texto da política de privacidade">Política de privacidade</a></li>
      </ul>
    </div>
  </footer>'''


# ── Página completa ──────────────────────────────────────────────────
def page_html(m, body_sections):
    fonts = ''.join(f'\n  <link rel="preload" href="fonts/{f}" as="font" type="font/woff2" crossorigin>' for f in m['preload'])
    c = m['colors']
    theme = ':root{' + ';'.join(f'--c-{k}:{v}' for k, v in c.items()) + '}'
    title = f"{m['brand']} — {m['seo_title']}"
    return f'''<!doctype html>
<html lang="pt-BR" data-mode="demo">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{e(title)}</title>
  <meta name="description" content="{e(m['description'])}">
  <!-- cmk:seo:start — gerado por tools/templates/configure.mjs; não edite à mão -->
  <meta name="robots" content="noindex, nofollow">
  <meta property="og:type" content="website">
  <meta property="og:locale" content="pt_BR">
  <meta property="og:site_name" content="{e(m['brand'])}">
  <meta property="og:title" content="{e(title)}">
  <meta property="og:description" content="{e(m['description'])}">
  <meta name="twitter:card" content="summary">
  <!-- cmk:seo:end -->
  <link rel="manifest" href="site.webmanifest">
  <meta name="theme-color" content="{c['bg']}">
  <link rel="icon" href="favicon.svg" type="image/svg+xml">{fonts}
  <link rel="stylesheet" href="css/base.css">
  <link rel="stylesheet" href="css/styles.css">
  <style id="lp-theme">{theme}</style>
  <script>document.documentElement.classList.add('js')</script>
  <script src="js/site.js" defer></script>
  <script src="js/editor.js" defer data-lp-editor data-model="{m['folder']}" data-model-name="{e(m['name'])}" data-service="{m['service']}" data-variant="{m['variant']}"></script>
</head>
<body class="{m['folder']}">
  <a class="skip" href="#inicio">Pular para o conteúdo</a>

  <p class="demo-note" data-demo-note>Modelo pronto CMKCOGIT · demonstração com marca fictícia. Clique em <strong>Personalizar</strong> para trocar cores, fontes, imagens, textos e seções.</p>

{header(m)}

  <main>
{chr(10).join(body_sections)}
  </main>

{footer(m, m['contact'])}
</body>
</html>
'''


def privacy_html(m):
    email = m['contact'].get('email', '')
    return f'''<!doctype html>
<html lang="pt-BR" data-mode="demo">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Política de privacidade — {e(m['brand'])}</title>
  <meta name="description" content="Como {e(m['brand'])} trata os dados enviados pelo formulário de contato.">
  <!-- cmk:seo:start — gerado por tools/templates/configure.mjs; não edite à mão -->
  <meta name="robots" content="noindex, nofollow">
  <meta property="og:type" content="website">
  <meta property="og:locale" content="pt_BR">
  <meta property="og:title" content="Política de privacidade — {e(m['brand'])}">
  <!-- cmk:seo:end -->
  <link rel="icon" href="favicon.svg" type="image/svg+xml">
  <link rel="stylesheet" href="css/base.css">
  <link rel="stylesheet" href="css/styles.css">
</head>
<body class="{m['folder']}">
  <p class="demo-note" data-demo-note>Modelo pronto CMKCOGIT · texto-base de política de privacidade. Revise com a sua assessoria jurídica antes de publicar.</p>
  <main class="section">
    <div class="wrap" style="max-width:44rem">
      <p class="eyebrow">Privacidade</p>
      <h1>Política de privacidade</h1>
      <p class="lead">Esta política explica quais dados coletamos neste site, para que os usamos e como você pode exercer seus direitos previstos na Lei Geral de Proteção de Dados (Lei 13.709/2018).</p>
      <h2>Dados coletados</h2>
      <p>Coletamos apenas o que você informa no formulário de contato: nome, e-mail, telefone (quando informado) e a mensagem. Não usamos cookies de publicidade nem vendemos seus dados.</p>
      <h2>Para que usamos</h2>
      <p>Para responder ao seu contato, enviar propostas e agendar conversas. A base legal é o seu consentimento, dado ao marcar a caixa do formulário.</p>
      <h2>Por quanto tempo guardamos</h2>
      <p>Pelo tempo necessário para atender sua solicitação e cumprir obrigações legais. Depois disso, os dados são excluídos.</p>
      <h2>Seus direitos</h2>
      <p>Você pode pedir acesso, correção ou exclusão dos seus dados, ou revogar o consentimento a qualquer momento, escrevendo para o e-mail de contato informado no site.</p>
      <h2>Contato do responsável</h2>
      <p>{e(m['brand'])} · {e(email)}</p>
      <p><a class="btn btn-line" href="./">Voltar para o início</a></p>
    </div>
  </main>
</body>
</html>
'''


NOT_FOUND = '''<!doctype html>
<html lang="pt-BR" data-mode="production">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Página não encontrada</title>
  <meta name="robots" content="noindex">
  <link rel="icon" href="/favicon.svg" type="image/svg+xml">
  <link rel="stylesheet" href="/css/base.css">
  <link rel="stylesheet" href="/css/styles.css">
</head>
<body>
  <main class="section">
    <div class="wrap" style="max-width:40rem">
      <p class="eyebrow">Erro 404</p>
      <h1>Esta página não foi encontrada.</h1>
      <p class="lead">O endereço pode ter mudado. Volte para a página inicial para continuar.</p>
      <a class="btn" href="/">Voltar para o início</a>
    </div>
  </main>
</body>
</html>
'''

ROBOTS = '# Ambiente de demonstração: as páginas usam <meta name="robots" content="noindex">.\n# O rastreamento continua liberado para que essa diretiva seja lida.\nUser-agent: *\nAllow: /\n'


def static_files(m):
    c = m['colors']
    letter = e(m['brand'][0])
    return {
        'index.html': page_html(m, m['build'](Page(), m)),
        'privacidade.html': privacy_html(m),
        '404.html': NOT_FOUND,
        'favicon.svg': f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 28 28"><rect width="28" height="28" rx="7" fill="{c["primary"]}"/><text x="14" y="19.5" text-anchor="middle" font-family="Arial, sans-serif" font-size="15" font-weight="700" fill="#fff">{letter}</text></svg>\n',
        'site.webmanifest': json.dumps({'name': m['brand'], 'short_name': m['brand'].split(' ')[0], 'start_url': './', 'display': 'standalone',
                                        'background_color': c['bg'], 'theme_color': c['primary'],
                                        'icons': [{'src': 'favicon.svg', 'sizes': 'any', 'type': 'image/svg+xml'}]}, ensure_ascii=False) + '\n',
        'site.config.json': json.dumps({'$comment': f'Pontos de publicação. Depois de editar, rode: node tools/templates/configure.mjs {m["folder"]}',
                                        'mode': 'demo', 'siteUrl': None, 'host': None, 'allowEmbedFrom': 'https://cmkcogit.com.br', 'formEndpoint': '',
                                        'pages': ['index.html', 'privacidade.html'], 'indexable': ['index.html', 'privacidade.html']}, ensure_ascii=False, indent=2) + '\n',
    }


FONT_SRC = {
    'public-sans': 'templates/institucional/fonts/public-sans',
    'newsreader': 'templates/institucional/fonts/newsreader',
    'bricolage-grotesque': 'templates/landing/fonts/bricolage-grotesque',
    'figtree': 'templates/landing/fonts/figtree',
    'instrument-sans': 'templates/portfolio/fonts/instrument-sans',
    'instrument-serif': 'templates/portfolio/fonts/instrument-serif',
}


def font_files(m):
    out = {}
    for fam in m['fonts']:
        base = REPO / FONT_SRC[fam]
        for f in sorted(base.parent.glob(base.name + '-*')):
            out['fonts/' + f.name] = f.read_bytes()
    return out


def write(path, content):
    data = content.encode() if isinstance(content, str) else content
    if path.exists() and path.read_bytes() == data:
        return
    if CHECK:
        stale.append(str(path.relative_to(REPO)))
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    print('gerado', path.relative_to(REPO))


# ═════════════════════════════════════════════════════════════════════
# SITE INSTITUCIONAL
# ═════════════════════════════════════════════════════════════════════
def inst_basico(pg, m):
    c = m['contact']
    return [
        hero_split(pg, m['hero'], 'hero hero-soft'),
        about(pg, 'sobre', {
            'label': 'Sobre nós', 'eyebrow': 'Sobre nós', 'title': 'Energia limpa instalada por quem entende do assunto',
            'img': 'Sobre nós (equipe ou instalação)', 'ratio': 'r-portrait',
            'texts': [('about.text1', 'Apresentação', 'A Solaris nasceu em 2016 em Campinas com uma ideia simples: tornar a energia solar acessível para casas e pequenos negócios, com projeto claro e instalação bem feita.'),
                      ('about.text2', 'História e propósito', 'Hoje somos uma equipe de 14 pessoas, com engenheiros e instaladores certificados, e mais de 600 sistemas em funcionamento na região.')],
            'mvv': [('m', 'Missão', 'Reduzir a conta de luz de quem confia na gente.'), ('v', 'Visão', 'Ser a referência em energia solar da região.'), ('va', 'Valores', 'Clareza, segurança e compromisso com o prazo.')],
        }, 'section'),
        services(pg, 'servicos', {
            'eyebrow': 'Serviços', 'title': 'O que fazemos por você', 'text': 'Do projeto à manutenção, cuidamos de cada etapa do seu sistema de energia solar.',
            'items': [
                {'icon': 'sun', 'title': 'Energia solar residencial', 'text': 'Projeto sob medida para o consumo da sua casa, com economia de até 95% na conta de luz.'},
                {'icon': 'bolt', 'title': 'Sistemas para empresas', 'text': 'Usinas para comércios, indústrias e propriedades rurais, com análise de retorno do investimento.'},
                {'icon': 'tool', 'title': 'Manutenção e limpeza', 'text': 'Revisão periódica, limpeza dos painéis e monitoramento para o sistema render o máximo.'},
            ]}, 'section section-alt'),
        testimonials('depoimentos', {
            'eyebrow': 'Depoimentos', 'title': 'Quem já economiza com a Solaris',
            'items': [('“A conta de luz caiu de R$ 480 para R$ 60 no primeiro mês. Atendimento impecável do começo ao fim.”', 'Cláudia Ribeiro', 'Residência em Valinhos'),
                      ('“Instalaram o sistema da nossa padaria em dois dias, sem atrapalhar o funcionamento.”', 'Jorge Almeida', 'Padaria Pão de Casa')]},
            'section', 'cols-2', optional=True),
        faq('duvidas', {
            'eyebrow': 'Dúvidas', 'title': 'Perguntas frequentes',
            'items': [('Quanto tempo leva a instalação?', 'Em média de 1 a 3 dias, depois da aprovação do projeto pela distribuidora de energia.'),
                      ('Funciona em dias nublados?', 'Sim. A geração diminui, mas continua. O sistema é dimensionado pela média do ano.'),
                      ('Vocês ajudam com o financiamento?', 'Sim. Indicamos linhas de crédito para energia solar e ajudamos com a documentação.')]},
            'section', optional=True),
        contact('contato', {'eyebrow': 'Contato', 'title': 'Peça um orçamento sem compromisso',
                            'text': 'Envie sua mensagem ou fale pelo WhatsApp. Respondemos em até um dia útil com uma simulação de economia.',
                            'phone_field': True, 'submit': 'Pedir orçamento'}, c, 'section section-alt'),
    ]


def inst_intermediario(pg, m):
    c = m['contact']
    return [
        hero_center(pg, m['hero']),
        services(pg, 'servicos', {
            'eyebrow': 'Especialidades', 'title': 'Cuidado completo em um só lugar', 'text': 'Profissionais de diferentes áreas trabalhando juntos pelo seu bem-estar.', 'center': True,
            'items': [
                {'icon': 'pulse', 'title': 'Clínica geral', 'text': 'Consultas, check-up e acompanhamento contínuo da sua saúde.'},
                {'icon': 'body', 'title': 'Fisioterapia', 'text': 'Reabilitação, dores crônicas e recuperação pós-cirúrgica.'},
                {'icon': 'apple', 'title': 'Nutrição', 'text': 'Planos alimentares para emagrecimento, performance e saúde.'},
                {'icon': 'mind', 'title': 'Psicologia', 'text': 'Terapia individual e de casal, presencial ou on-line.'},
                {'icon': 'heart', 'title': 'Pilates', 'text': 'Aulas em turmas pequenas para postura, força e flexibilidade.'},
                {'icon': 'flask', 'title': 'Exames', 'text': 'Coleta de exames laboratoriais com resultado on-line.'},
            ]}, 'section'),
        benefits('diferenciais', {
            'eyebrow': 'Diferenciais', 'title': 'Por que escolher a Bem Viver',
            'items': [
                {'icon': 'users', 'title': 'Equipe integrada', 'text': 'Os profissionais conversam entre si para cuidar de você como um todo.'},
                {'icon': 'calendar', 'title': 'Agenda flexível', 'text': 'Atendimento de segunda a sábado, com horários no início da manhã e à noite.'},
                {'icon': 'shield', 'title': 'Convênios e particular', 'text': 'Aceitamos os principais planos de saúde e oferecemos valores acessíveis.'},
                {'icon': 'map', 'title': 'Fácil de chegar', 'text': 'Perto do metrô, com estacionamento conveniado e acessibilidade completa.'},
            ]}, 'section section-alt'),
        about(pg, 'sobre', {
            'label': 'Sobre nós', 'eyebrow': 'Sobre nós', 'title': 'Saúde com tempo, escuta e cuidado',
            'img': 'Sobre nós (recepção ou equipe)', 'ratio': 'r-portrait',
            'texts': [('about.text1', 'Apresentação', 'A Bem Viver foi criada em 2012 por um grupo de profissionais que acreditava em um atendimento mais humano, sem pressa e com acompanhamento de verdade.'),
                      ('about.text2', 'História e propósito', 'Hoje reunimos 22 especialistas em um espaço pensado para o conforto de quem chega, do primeiro contato ao retorno.')],
            'facts': [('12 anos', 'cuidando de famílias'), ('22', 'especialistas'), ('15 mil', 'pacientes atendidos')],
        }, 'section', rev=True),
        gallery(pg, 'galeria', {
            'eyebrow': 'Nosso espaço', 'title': 'Conheça a clínica', 'text': 'Ambientes claros, acolhedores e preparados para cada tipo de atendimento.',
            'items': [{'cap': 'Recepção', 'wide': True}, {'cap': 'Consultório'}, {'cap': 'Sala de fisioterapia'}, {'cap': 'Estúdio de pilates'}, {'cap': 'Sala de espera'}]}, 'section section-alt'),
        testimonials('depoimentos', {
            'eyebrow': 'Depoimentos', 'title': 'O que nossos pacientes dizem',
            'items': [('“Fui ouvida de verdade. A nutricionista e o fisioterapeuta montaram um plano juntos para mim.”', 'Renata Duarte', 'Paciente desde 2021'),
                      ('“Ambiente impecável e equipe muito atenciosa. Recomendo para toda a família.”', 'Paulo Henrique', 'Paciente desde 2019'),
                      ('“O pilates resolveu minha dor nas costas em poucos meses.”', 'Luciana Prado', 'Aluna de pilates')]},
            'section', optional=True, stars=True),
        contact('contato', {'eyebrow': 'Agende sua consulta', 'title': 'Estamos prontos para receber você',
                            'text': 'Mande uma mensagem ou ligue. Nossa recepção responde em até 2 horas no horário de atendimento.',
                            'phone_field': True, 'submit': 'Enviar mensagem'}, c, 'section'),
    ]


def inst_profissional(pg, m):
    c = m['contact']
    h = m['hero']
    hero = hero_split(pg, h, 'hero hero-dark')
    hero = hero.replace('      </div>\n    </section>', f'      </div>\n      <div class="wrap hero-stats">{stats_list("hs", h["stats"], "destaques")}</div>\n    </section>', 1)
    return [
        hero,
        logos(pg, 'clientes', {'eyebrow': 'Clientes', 'title': 'Empresas que confiam na Nexo', 'n': 5, 'label': 'Clientes e parceiros'}, 'section section-logos'),
        about(pg, 'sobre', {
            'label': 'A empresa', 'eyebrow': 'A empresa', 'title': 'Tecnologia que sustenta o crescimento de empresas',
            'img': 'A empresa (equipe ou escritório)', 'ratio': 'r-portrait',
            'texts': [('about.text1', 'História', 'Fundada em 2009, a Nexo começou cuidando da rede de pequenos escritórios em São Paulo. Hoje atende mais de 180 empresas em todo o Brasil, de clínicas a indústrias.'),
                      ('about.text2', 'Atuação', 'Somos 60 especialistas em infraestrutura, segurança da informação e desenvolvimento, com atendimento próximo e indicadores claros.')],
            'mvv': [('m', 'Missão', 'Manter a tecnologia dos clientes funcionando, segura e a favor do negócio.'), ('v', 'Visão', 'Ser o parceiro de TI mais confiável das empresas brasileiras.'), ('va', 'Valores', 'Transparência, responsabilidade e melhoria contínua.')],
            'cta': ('Fale com um especialista', '#contato'),
        }, 'section'),
        services(pg, 'servicos', {
            'eyebrow': 'Soluções', 'title': 'Serviços para cada etapa da sua operação', 'text': 'Contrate um serviço ou combine vários em um contrato único, com um gestor dedicado.',
            'items': [
                {'icon': 'headset', 'title': 'Suporte e service desk', 'text': 'Atendimento remoto e presencial para a sua equipe, com prazos definidos em contrato.', 'feats': ['Atendimento em até 30 minutos', 'Relatórios mensais']},
                {'icon': 'cloud', 'title': 'Nuvem e servidores', 'text': 'Migração, gestão e monitoramento de servidores e ambientes em nuvem.', 'feats': ['Monitoramento 24 horas', 'Custos otimizados']},
                {'icon': 'lock', 'title': 'Segurança da informação', 'text': 'Proteção contra ataques, backup e adequação à LGPD.', 'feats': ['Backup testado', 'Plano de resposta a incidentes']},
                {'icon': 'network', 'title': 'Redes e infraestrutura', 'text': 'Projeto e instalação de redes, Wi-Fi corporativo e cabeamento.', 'feats': ['Projeto documentado', 'Equipamentos homologados']},
                {'icon': 'code', 'title': 'Sistemas e integrações', 'text': 'Desenvolvimento de sistemas internos e integração entre ferramentas.', 'feats': ['Entregas a cada 15 dias', 'Código documentado']},
                {'icon': 'chart', 'title': 'Consultoria em TI', 'text': 'Diagnóstico do ambiente atual e plano de investimentos em tecnologia.', 'feats': ['Diagnóstico em 10 dias', 'Plano com prioridades']},
            ]}, 'section section-alt'),
        benefits('diferenciais', {
            'eyebrow': 'Diferenciais', 'title': 'O que faz a Nexo ser diferente', 'text': 'Atendimento de empresa grande, com a proximidade de quem conhece o seu negócio.',
            'items': [
                {'icon': 'clock', 'title': 'Prazos em contrato', 'text': 'Tempo de resposta e de solução definidos e medidos todo mês.'},
                {'icon': 'users', 'title': 'Gestor dedicado', 'text': 'Uma pessoa responsável pela sua conta, que conhece o seu ambiente.'},
                {'icon': 'shield', 'title': 'Segurança em primeiro lugar', 'text': 'Processos alinhados às boas práticas e à LGPD.'},
                {'icon': 'chart', 'title': 'Indicadores claros', 'text': 'Painel com chamados, disponibilidade e custos sempre à vista.'},
                {'icon': 'award', 'title': 'Equipe certificada', 'text': 'Profissionais com certificações dos principais fabricantes.'},
                {'icon': 'target', 'title': 'Foco no resultado', 'text': 'Tecnologia escolhida pelo que entrega ao negócio, não pela moda.'},
            ]}, 'section section-dark', cols='cols-3'),
        steps('processo', {
            'eyebrow': 'Como trabalhamos', 'title': 'Do diagnóstico ao acompanhamento contínuo',
            'items': [('Diagnóstico', 'Levantamos o ambiente, os riscos e as prioridades da empresa.'),
                      ('Plano de ação', 'Apresentamos as soluções, os prazos e os investimentos.'),
                      ('Implantação', 'Executamos com cronograma e sem parar a sua operação.'),
                      ('Acompanhamento', 'Monitoramos, medimos e melhoramos todos os meses.')]}, 'section'),
        projects(pg, 'projetos', {
            'eyebrow': 'Projetos', 'title': 'Resultados que entregamos', 'text': 'Alguns projetos recentes e o que eles mudaram para os nossos clientes.',
            'items': [
                {'cat': 'Saúde', 'title': 'Rede de clínicas na nuvem', 'text': 'Migração de 8 unidades para a nuvem, com prontuário acessível de qualquer lugar.', 'result': '99,9% de disponibilidade no ano'},
                {'cat': 'Indústria', 'title': 'Segurança para a fábrica', 'text': 'Segmentação da rede industrial e backup das máquinas de produção.', 'result': 'Zero paradas por incidente em 2025'},
                {'cat': 'Varejo', 'title': 'Integração de 40 lojas', 'text': 'Estoque e vendas das lojas conectados ao sistema de gestão em tempo real.', 'result': '12 horas por semana economizadas'},
            ]}, 'section section-alt'),
        stats('numeros', {'eyebrow': 'Números', 'title': 'A Nexo em números',
                          'items': [('180+', 'empresas atendidas'), ('15 anos', 'de mercado'), ('98%', 'de clientes satisfeitos'), ('24 h', 'de monitoramento')]}, 'section'),
        gallery(pg, 'galeria', {
            'eyebrow': 'Estrutura', 'title': 'Nossa estrutura', 'text': 'Centro de operações, laboratório e escritório preparados para atender com agilidade.',
            'items': [{'cap': 'Centro de operações', 'wide': True}, {'cap': 'Laboratório técnico'}, {'cap': 'Sala de treinamento'}, {'cap': 'Escritório', 'wide': True}]}, 'section section-alt'),
        testimonials('depoimentos', {
            'eyebrow': 'Depoimentos', 'title': 'O que dizem nossos clientes',
            'items': [('“Desde que a Nexo assumiu, os chamados são resolvidos no mesmo dia e temos clareza de tudo o que é feito.”', 'Fernanda Lopes', 'Diretora administrativa · Clínica Vida'),
                      ('“A migração para a nuvem foi feita sem parar a operação. Equipe muito organizada.”', 'Ricardo Matos', 'Gerente de operações · Grupo Alfa'),
                      ('“Ganhamos segurança e previsibilidade de custos. Recomendo sem ressalvas.”', 'Ana Paula Reis', 'CFO · Rede Mais Varejo')]},
            'section', stars=True),
        team(pg, 'equipe', {'eyebrow': 'Equipe', 'title': 'Quem cuida da sua tecnologia',
                            'items': [('Marcelo Nunes', 'Diretor executivo'), ('Juliana Castro', 'Diretora de operações'), ('Diego Ferreira', 'Gerente de segurança'), ('Patrícia Lima', 'Gerente de projetos')]},
             'section section-alt', optional=True),
        faq('duvidas', {
            'eyebrow': 'Dúvidas', 'title': 'Perguntas frequentes',
            'items': [('Vocês atendem empresas de qualquer tamanho?', 'Sim. Atendemos de escritórios com 5 computadores a empresas com centenas de usuários.'),
                      ('Como funciona o contrato?', 'Contrato mensal com escopo, prazos de atendimento e indicadores definidos. Sem fidelidade longa.'),
                      ('Atendem fora de São Paulo?', 'Sim. O suporte remoto atende todo o Brasil, e temos parceiros para visitas presenciais.'),
                      ('Em quanto tempo começam?', 'Depois da assinatura, a implantação começa em até 5 dias úteis.')]}, 'section'),
        cta_band('chamada', {'title': 'Vamos conversar sobre a tecnologia da sua empresa?', 'text': 'Agende um diagnóstico gratuito e receba um plano com prioridades em até 10 dias.',
                             'button': ('Agendar diagnóstico', '#contato')}, 'section section-cta'),
        contact('contato', {'eyebrow': 'Contato', 'title': 'Fale com um especialista',
                            'text': 'Conte o que a sua empresa precisa. Um especialista responde em até 4 horas úteis.',
                            'phone_field': True, 'company_field': True, 'submit': 'Solicitar contato'}, c, 'section section-alt'),
    ]


# ═════════════════════════════════════════════════════════════════════
# PORTFÓLIO
# ═════════════════════════════════════════════════════════════════════
def port_basico(pg, m):
    c = m['contact']
    return [
        hero_split(pg, m['hero'], 'hero', ratio='r-portrait'),
        about(pg, 'sobre', {
            'label': 'Descrição profissional', 'eyebrow': 'Sobre o meu trabalho', 'title': 'Fotografia com luz natural e sem poses forçadas',
            'img': 'Sobre (foto trabalhando ou retrato)', 'ratio': 'r-wide',
            'texts': [('about.text1', 'Descrição profissional', 'Sou fotógrafa há 9 anos e trabalho com retratos, famílias e pequenas marcas. Gosto de fotos que parecem de verdade, com gente à vontade e luz bonita.'),
                      ('about.text2', 'Como trabalho', 'Cada ensaio começa com uma conversa para entender o que você quer contar. As fotos são entregues editadas em uma galeria on-line, em até 10 dias.')],
            'facts': [('9 anos', 'de experiência'), ('400+', 'ensaios realizados'), ('10 dias', 'para a entrega')],
        }, 'section section-alt', rev=True),
        projects(pg, 'projetos', {
            'eyebrow': 'Projetos', 'title': 'Trabalhos recentes',
            'items': [{'cat': 'Retrato', 'title': 'Ensaio Ana e Luiza', 'ratio': 'r-portrait'},
                      {'cat': 'Família', 'title': 'Família Souza em casa', 'ratio': 'r-portrait'},
                      {'cat': 'Marca', 'title': 'Café Grão Fino', 'ratio': 'r-portrait'},
                      {'cat': 'Retrato', 'title': 'Retratos corporativos', 'ratio': 'r-portrait'},
                      {'cat': 'Evento', 'title': 'Aniversário de 1 ano', 'ratio': 'r-portrait'},
                      {'cat': 'Marca', 'title': 'Ateliê Linha Fina', 'ratio': 'r-portrait'}]}, 'section'),
        testimonials('depoimentos', {
            'eyebrow': 'Depoimentos', 'title': 'Quem já fotografou comigo',
            'items': [('“A Marina deixou todo mundo à vontade. As fotos ficaram lindas e muito naturais.”', 'Patrícia Souza', 'Ensaio de família'),
                      ('“As fotos da nossa marca mudaram a cara do nosso Instagram.”', 'Bruno Teixeira', 'Café Grão Fino')]},
            'section section-alt', 'cols-2', optional=True),
        contact('contato', {'eyebrow': 'Contato', 'title': 'Vamos marcar o seu ensaio?',
                            'text': 'Conte qual tipo de ensaio você procura e a data desejada. Respondo em até um dia útil.',
                            'submit': 'Enviar mensagem'}, c, 'section'),
    ]


def port_intermediario(pg, m):
    c = m['contact']
    return [
        hero_split(pg, m['hero'], 'hero', ratio='r-square'),
        about(pg, 'sobre', {
            'label': 'Sobre mim', 'eyebrow': 'Sobre mim', 'title': 'Interfaces rápidas, acessíveis e fáceis de manter',
            'img': 'Sobre mim (foto trabalhando)', 'ratio': 'r-portrait',
            'texts': [('about.text1', 'Apresentação', 'Sou desenvolvedor front-end há 7 anos. Já trabalhei em agências, startups e no time de produto de uma fintech, sempre perto de design e de quem usa o produto.'),
                      ('about.text2', 'O que busco', 'Gosto de transformar layouts em interfaces que carregam rápido, funcionam para todo mundo e são simples de evoluir pela equipe.')],
            'facts': [('7 anos', 'de experiência'), ('40+', 'projetos entregues'), ('100', 'no Lighthouse em média')],
            'cta': ('Baixar currículo', '#contato'),
        }, 'section section-alt'),
        skills('habilidades', {
            'eyebrow': 'Habilidades', 'title': 'Ferramentas e competências',
            'items': [{'title': 'Front-end', 'text': 'Base sólida e foco em qualidade.', 'chips': ['HTML semântico', 'CSS moderno', 'JavaScript', 'TypeScript', 'React']},
                      {'title': 'Qualidade', 'text': 'Produto que funciona para todos.', 'chips': ['Acessibilidade', 'Performance', 'Testes', 'SEO técnico']},
                      {'title': 'Colaboração', 'text': 'Do design ao deploy, com o time.', 'chips': ['Figma', 'Design systems', 'Git', 'Scrum']}]}, 'section'),
        timeline('experiencias', {
            'eyebrow': 'Experiências', 'title': 'Trajetória profissional',
            'items': [('2022 — hoje', 'Desenvolvedor front-end sênior', 'Fintech Pago Fácil', 'Lidero o design system usado por 6 equipes e a melhoria de performance do aplicativo web.'),
                      ('2019 — 2022', 'Desenvolvedor front-end', 'Startup Rota Viva', 'Construí o painel de logística do zero, usado por mais de 300 transportadoras.'),
                      ('2017 — 2019', 'Desenvolvedor web', 'Agência Ponto Digital', 'Desenvolvi sites e landing pages para marcas de varejo e educação.'),
                      ('2016', 'Formação', 'Análise e Desenvolvimento de Sistemas · Fatec', 'Graduação com projeto final em acessibilidade na web.')]}, 'section section-alt'),
        projects(pg, 'projetos', {
            'eyebrow': 'Projetos', 'title': 'Projetos selecionados', 'text': 'Uma seleção de trabalhos com o desafio, a solução e as tecnologias usadas.',
            'items': [{'cat': 'Produto', 'title': 'Design system Pago Fácil', 'text': 'Biblioteca de componentes acessíveis usada por 6 equipes.', 'tags': ['React', 'TypeScript', 'Storybook'], 'link': ('Ver projeto', 'https://example.com/')},
                      {'cat': 'Painel', 'title': 'Painel de logística', 'text': 'Rastreamento de entregas em tempo real com mapas e alertas.', 'tags': ['React', 'Mapas', 'WebSocket'], 'link': ('Ver projeto', 'https://example.com/')},
                      {'cat': 'Site', 'title': 'Site da Escola Aurora', 'text': 'Novo site com matrículas on-line e nota máxima de acessibilidade.', 'tags': ['HTML', 'CSS', 'Acessibilidade'], 'link': ('Ver projeto', 'https://example.com/')},
                      {'cat': 'Open source', 'title': 'Biblioteca de formulários', 'text': 'Validação de formulários leve e acessível, com 2 mil downloads por mês.', 'tags': ['JavaScript', 'npm'], 'link': ('Ver código', 'https://github.com/')}]},
                 'section', grid='projects cols-2'),
        testimonials('depoimentos', {
            'eyebrow': 'Recomendações', 'title': 'O que dizem sobre o meu trabalho',
            'items': [('“O Rafael eleva o nível técnico de qualquer time e ainda explica tudo com paciência.”', 'Carla Mendes', 'Head de produto · Pago Fácil'),
                      ('“Entregas consistentes e muita atenção aos detalhes de acessibilidade.”', 'Thiago Rocha', 'Designer · Rota Viva')]},
            'section section-alt', 'cols-2', optional=True),
        contact('contato', {'eyebrow': 'Contato', 'title': 'Vamos construir algo juntos?',
                            'text': 'Estou aberto a novos projetos e oportunidades. Mande uma mensagem e respondo em até 48 horas.',
                            'company_field': True, 'company_label': 'Empresa (opcional)', 'submit': 'Enviar mensagem'}, c, 'section'),
    ]


PORT_PRO_CATS = [('c1', 'Residencial'), ('c2', 'Comercial'), ('c3', 'Interiores')]


def port_profissional(pg, m):
    c = m['contact']
    h = m['hero']
    hero = hero_center(pg, h, 'hero hero-statement', 'r-banner')
    # Projetos em destaque: composição grande, com duas imagens por projeto
    feats = []
    for i, f in enumerate([
        {'cat': 'Residencial', 'title': 'Casa Jabuticabeiras', 'text': 'Casa de 320 m² em meio ao jardim, com luz natural em todos os ambientes e materiais da região.', 'result': 'Prêmio Casa Brasileira 2025', 'place': 'Atibaia, SP · 2025'},
        {'cat': 'Comercial', 'title': 'Café Terraço', 'text': 'Reforma de um sobrado dos anos 1950 em café com terraço, mantendo os tijolos e os pisos originais.', 'result': 'Movimento 40% maior no primeiro ano', 'place': 'São Paulo, SP · 2024'},
    ], 1):
        k = f'dst{i}'
        feats.append(f'''          <article class="featured" data-item="{k}" data-item-label="Projeto em destaque {i}">
            <div class="featured-media">{pg.slot(f'Destaque {i}: foto principal', 'r-wide', tag='div')}{pg.slot(f'Destaque {i}: detalhe', 'r-portrait', tag='div', cls='featured-detail')}</div>
            <div class="featured-copy">
              {tx('span', f'{k}.cat', f'Destaque {i}: categoria', f['cat'], 'project-cat')}
              {tx('h3', f'{k}.title', f'Destaque {i}: nome', f['title'])}
              {tx('p', f'{k}.text', f'Destaque {i}: descrição', f['text'], multi=True)}
              {tx('p', f'{k}.result', f'Destaque {i}: resultado ou reconhecimento', f['result'], 'result')}
              {tx('p', f'{k}.place', f'Destaque {i}: local e ano', f['place'], 'featured-place')}
            </div>
          </article>''')
    destaques = section('destaques', 'destaques', 'Projetos em destaque',
                        head('destaques', 'featured', 'Projetos em destaque', 'Obras que contam como eu trabalho') + '\n' + items('destaques', 'Projetos em destaque', 'featured-list', feats))
    return [
        hero,
        destaques,
        projects(pg, 'trabalhos', {
            'label': 'Categorias de trabalhos', 'eyebrow': 'Trabalhos', 'title': 'Todos os trabalhos por categoria', 'text': 'Use os filtros para ver os projetos de cada área.',
            'items': [{'cat': 'c1', 'title': 'Apartamento Pinheiros', 'text': 'Integração de sala e cozinha em 85 m².'},
                      {'cat': 'c2', 'title': 'Escritório Lumen', 'text': 'Sede para 40 pessoas com salas flexíveis.'},
                      {'cat': 'c3', 'title': 'Quarto infantil Tom', 'text': 'Marcenaria que cresce junto com a criança.'},
                      {'cat': 'c1', 'title': 'Casa de campo Itaipava', 'text': 'Varandas amplas e lareira central.'},
                      {'cat': 'c2', 'title': 'Loja Raiz', 'text': 'Loja de cosméticos naturais com vitrine viva.'},
                      {'cat': 'c3', 'title': 'Home office Vila Madalena', 'text': 'Escritório em casa com acústica tratada.'}]},
                 'section section-alt', key='trabalhos', cats=PORT_PRO_CATS, prefix='trb'),
        about(pg, 'sobre', {
            'label': 'Sobre', 'eyebrow': 'Sobre', 'title': 'Arquitetura que acolhe e dura',
            'img': 'Sobre (retrato da profissional)', 'ratio': 'r-portrait',
            'texts': [('about.text1', 'Apresentação', 'Sou arquiteta e urbanista formada pela FAU-USP, com 14 anos de experiência em projetos residenciais, comerciais e de interiores.'),
                      ('about.text2', 'Abordagem', 'Acredito em projetos que respeitam o lugar, usam bem a luz e são feitos para a vida real de quem vai usar. Acompanho cada obra do primeiro esboço à entrega das chaves.')],
            'facts': [('14 anos', 'de experiência'), ('120+', 'projetos entregues'), ('6', 'prêmios de arquitetura')],
        }, 'section'),
        services(pg, 'servicos', {
            'eyebrow': 'Serviços', 'title': 'Como posso ajudar',
            'items': [{'icon': 'home', 'title': 'Projeto de arquitetura', 'text': 'Casas e edifícios do estudo inicial ao projeto executivo.'},
                      {'icon': 'layers', 'title': 'Design de interiores', 'text': 'Layout, marcenaria, iluminação e escolha de materiais e móveis.'},
                      {'icon': 'ruler', 'title': 'Acompanhamento de obra', 'text': 'Visitas, compatibilização e gestão de fornecedores até a entrega.'}],
            'links': False}, 'section section-alt'),
        timeline('experiencias', {
            'eyebrow': 'Trajetória', 'title': 'Experiências e formação',
            'items': [('2016 — hoje', 'Fundadora e arquiteta', 'Helena Prado Arquitetura', 'Escritório próprio com equipe de 6 pessoas e projetos em 4 estados.'),
                      ('2012 — 2016', 'Arquiteta sênior', 'Estúdio MK27 Parceiros', 'Coordenação de projetos residenciais de alto padrão.'),
                      ('2010 — 2012', 'Arquiteta', 'Escritório Forma Urbana', 'Projetos de habitação e espaços públicos.'),
                      ('2009', 'Formação', 'Arquitetura e Urbanismo · FAU-USP', 'Graduação com trabalho final premiado sobre moradia.')]}, 'section'),
        skills('especialidades', {
            'label': 'Habilidades', 'eyebrow': 'Especialidades', 'title': 'Habilidades e ferramentas',
            'items': [{'title': 'Projeto', 'chips': ['Arquitetura residencial', 'Retrofit', 'Paisagismo', 'Iluminação']},
                      {'title': 'Ferramentas', 'chips': ['Revit', 'SketchUp', 'AutoCAD', 'V-Ray']},
                      {'title': 'Sustentabilidade', 'chips': ['Conforto térmico', 'Materiais locais', 'Reúso de água']}]}, 'section section-alt'),
        testimonials('depoimentos', {
            'eyebrow': 'Depoimentos', 'title': 'O que dizem os clientes',
            'items': [('“A Helena entendeu nossa família antes de desenhar uma linha. A casa ficou exatamente como sonhamos.”', 'Mariana e Felipe', 'Casa Jabuticabeiras'),
                      ('“Projeto lindo, obra organizada e prazo cumprido. Raro de encontrar.”', 'Otávio Lins', 'Café Terraço'),
                      ('“Nosso escritório ficou mais bonito e muito mais produtivo.”', 'Sofia Martins', 'Escritório Lumen')]}, 'section'),
        logos(pg, 'imprensa', {'eyebrow': 'Imprensa e prêmios', 'title': 'Publicações e reconhecimentos', 'n': 5, 'label': 'Imprensa e prêmios'}, 'section section-alt', optional=True),
        contact('contato', {'eyebrow': 'Contato', 'title': 'Vamos conversar sobre o seu projeto?',
                            'text': 'Conte um pouco sobre o imóvel, a cidade e o que você imagina. Respondo em até 2 dias úteis para marcarmos uma conversa.',
                            'phone_field': True, 'submit': 'Enviar mensagem', 'message_label': 'Conte sobre o seu projeto'}, c, 'section'),
    ]


DEMO_WA = ('(11) 90000-0000', 'https://wa.me/5511900000000')
DEMO_TEL = ('(11) 3000-0000', 'tel:+551130000000')

MODELS = [
    {
        'folder': 'institucional-basico', 'variant': 'site-institucional-basico', 'service': 'site-institucional', 'name': 'Site Institucional Básico',
        'brand': 'Solaris Energia Solar', 'seo_title': 'Energia solar em Campinas', 'tagline': None, 'fonts': ['public-sans'], 'preload': ['public-sans-latin-wght-normal.woff2'],
        'description': 'Energia solar para casas e empresas em Campinas e região: projeto, instalação e manutenção com economia de até 95% na conta de luz.',
        'colors': {'primary': '#0b6e4f', 'secondary': '#e7f2ec', 'accent': '#f5b301', 'bg': '#ffffff', 'heading': '#0d1f17', 'text': '#4a5a52'},
        'nav': [('sobre', 'sobre', 'Sobre nós'), ('servicos', 'servicos', 'Serviços')],
        'cta': ('Pedir orçamento', '#contato'),
        'hero': {'eyebrow': 'Energia solar em Campinas e região', 'title': 'Economize até 95% na conta de luz com energia solar.',
                 'subtitle': 'Projeto, instalação e manutenção de sistemas de energia solar para casas e empresas, com equipe própria e garantia por escrito.',
                 'cta1': ('Pedir orçamento', '#contato'), 'cta2': ('Conheça os serviços', '#servicos'),
                 'points': ['Simulação de economia gratuita', 'Instalação em até 3 dias'], 'img': 'Início (instalação ou painéis solares)'},
        'contact': {'whatsapp': DEMO_WA, 'email': 'contato@solarisenergia.com.br', 'phone': DEMO_TEL, 'address': 'Av. Norte-Sul, 1200 · Campinas – SP', 'hours': 'Seg. a sex., 8h às 18h',
                    'social': ['instagram', 'facebook', 'linkedin']},
        'footer_text': 'Projeto, instalação e manutenção de energia solar para casas e empresas em Campinas e região.',
        'build': inst_basico,
    },
    {
        'folder': 'institucional-intermediario', 'variant': 'site-institucional-intermediario', 'service': 'site-institucional', 'name': 'Site Institucional Intermediário',
        'brand': 'Bem Viver Clínica', 'seo_title': 'Clínica integrada em BH', 'tagline': 'Saúde integrada', 'fonts': ['newsreader', 'public-sans'],
        'preload': ['newsreader-latin-opsz-normal.woff2', 'public-sans-latin-wght-normal.woff2'],
        'description': 'Clínica integrada em Belo Horizonte: clínica geral, fisioterapia, nutrição, psicologia, pilates e exames em um só lugar.',
        'colors': {'primary': '#2f6f73', 'secondary': '#e6f0ef', 'accent': '#e07a5f', 'bg': '#fbfaf7', 'heading': '#13292b', 'text': '#4b5d5f'},
        'nav': [('servicos', 'servicos', 'Especialidades'), ('diferenciais', 'diferenciais', 'Diferenciais'), ('sobre', 'sobre', 'Sobre nós'), ('galeria', 'galeria', 'Nosso espaço')],
        'cta': ('Agendar consulta', '#contato'),
        'hero': {'eyebrow': 'Clínica integrada em Belo Horizonte', 'title': 'Cuidar da saúde fica mais simples quando tudo está no mesmo lugar.',
                 'subtitle': 'Médicos, fisioterapeutas, nutricionistas e psicólogos trabalhando juntos, com agenda flexível e atendimento acolhedor.',
                 'cta1': ('Agendar consulta', '#contato'), 'cta2': ('Ver especialidades', '#servicos'), 'img': 'Início (fachada ou recepção da clínica)'},
        'contact': {'whatsapp': DEMO_WA, 'email': 'contato@bemviverclinica.com.br', 'phone': DEMO_TEL, 'address': 'Rua da Bahia, 900 · Centro · Belo Horizonte – MG', 'hours': 'Seg. a sáb., 7h às 21h',
                    'social': ['instagram', 'facebook', 'youtube']},
        'footer_text': 'Clínica integrada com especialistas em saúde física e emocional, no centro de Belo Horizonte.',
        'build': inst_intermediario,
    },
    {
        'folder': 'institucional-profissional', 'variant': 'site-institucional-profissional', 'service': 'site-institucional', 'name': 'Site Institucional Profissional',
        'brand': 'Nexo Soluções em TI', 'seo_title': 'TI para empresas', 'tagline': None, 'fonts': ['bricolage-grotesque', 'public-sans'],
        'preload': ['bricolage-grotesque-latin-opsz-normal.woff2', 'public-sans-latin-wght-normal.woff2'],
        'description': 'Suporte, nuvem, segurança da informação e sistemas para empresas. Atendimento com prazos em contrato e gestor dedicado.',
        'colors': {'primary': '#3a5bd9', 'secondary': '#eaeefb', 'accent': '#19c39c', 'bg': '#ffffff', 'heading': '#0b1430', 'text': '#4a5270'},
        'nav': [('sobre', 'sobre', 'A empresa'), ('servicos', 'servicos', 'Soluções'), ('projetos', 'projetos', 'Projetos'), ('depoimentos', 'depoimentos', 'Clientes')],
        'cta': ('Falar com especialista', '#contato'),
        'hero': {'eyebrow': 'Tecnologia para empresas desde 2009', 'title': 'A TI da sua empresa funcionando, segura e sem surpresas.',
                 'subtitle': 'Suporte, nuvem, segurança e sistemas em um só parceiro, com prazos definidos em contrato e um gestor dedicado à sua conta.',
                 'cta1': ('Agendar diagnóstico gratuito', '#contato'), 'cta2': ('Conhecer as soluções', '#servicos'), 'cta2_cls': 'btn btn-light',
                 'img': 'Início (equipe, escritório ou centro de operações)',
                 'stats': [('180+', 'empresas atendidas'), ('30 min', 'para o primeiro atendimento'), ('99,9%', 'de disponibilidade')]},
        'contact': {'whatsapp': DEMO_WA, 'email': 'contato@nexoti.com.br', 'phone': DEMO_TEL, 'address': 'Av. Paulista, 2000 · 12º andar · São Paulo – SP', 'hours': 'Seg. a sex., 8h às 19h · plantão 24 h',
                    'social': ['linkedin', 'instagram', 'youtube']},
        'footer_text': 'Suporte, nuvem, segurança da informação e sistemas para empresas de todo o Brasil.',
        'build': inst_profissional,
    },
    {
        'folder': 'portfolio-basico', 'variant': 'portfolio-basico', 'service': 'portfolio', 'name': 'Portfólio Básico',
        'brand': 'Marina Costa', 'seo_title': 'Fotografia em Curitiba', 'tagline': 'Fotografia', 'fonts': ['instrument-sans'], 'preload': ['instrument-sans-latin-wght-normal.woff2'],
        'description': 'Marina Costa, fotógrafa em Curitiba: retratos, ensaios de família e fotos para pequenas marcas com luz natural.',
        'colors': {'primary': '#1c1917', 'secondary': '#f1ece4', 'accent': '#c2410c', 'bg': '#fbf9f6', 'heading': '#1c1917', 'text': '#57534e'},
        'nav': [('sobre', 'sobre', 'Sobre'), ('projetos', 'projetos', 'Projetos')],
        'cta': ('Fale comigo', '#contato'),
        'hero': {'eyebrow': 'Fotógrafa em Curitiba', 'title': 'Olá, eu sou a Marina. Fotografo pessoas e histórias reais.',
                 'subtitle': 'Retratos, ensaios de família e fotos para pequenas marcas, com luz natural e um jeito leve de conduzir cada sessão.',
                 'cta1': ('Ver projetos', '#projetos'), 'cta2': ('Agendar ensaio', '#contato'), 'img': 'Início (seu retrato ou foto de destaque)'},
        'contact': {'whatsapp': DEMO_WA, 'email': 'ola@marinacosta.com.br', 'address': 'Curitiba – PR · atendo em todo o Paraná',
                    'social': ['instagram', 'pinterest', 'facebook']},
        'footer_text': 'Fotografia de retratos, famílias e pequenas marcas em Curitiba e região.',
        'build': port_basico,
    },
    {
        'folder': 'portfolio-intermediario', 'variant': 'portfolio-intermediario', 'service': 'portfolio', 'name': 'Portfólio Intermediário',
        'brand': 'Rafael Moreira', 'seo_title': 'Desenvolvedor front-end', 'tagline': 'Desenvolvedor front-end', 'fonts': ['instrument-serif', 'instrument-sans'],
        'preload': ['instrument-serif-latin-400-normal.woff2', 'instrument-sans-latin-wght-normal.woff2'],
        'description': 'Rafael Moreira, desenvolvedor front-end: interfaces rápidas, acessíveis e fáceis de manter para produtos digitais.',
        'colors': {'primary': '#4f46e5', 'secondary': '#eceafd', 'accent': '#f59e0b', 'bg': '#ffffff', 'heading': '#0f1222', 'text': '#4b5063'},
        'nav': [('sobre', 'sobre', 'Sobre mim'), ('habilidades', 'habilidades', 'Habilidades'), ('experiencias', 'experiencias', 'Experiências'), ('projetos', 'projetos', 'Projetos')],
        'cta': ('Vamos conversar', '#contato'),
        'hero': {'eyebrow': 'Disponível para novos projetos', 'title': 'Crio interfaces que as pessoas gostam de usar.',
                 'subtitle': 'Sou o Rafael, desenvolvedor front-end com 7 anos de experiência em produtos digitais, design systems e acessibilidade.',
                 'cta1': ('Ver projetos', '#projetos'), 'cta2': ('Entrar em contato', '#contato'), 'img': 'Início (seu retrato)'},
        'contact': {'whatsapp': DEMO_WA, 'email': 'contato@rafaelmoreira.dev', 'address': 'São Paulo – SP · trabalho remoto',
                    'social': ['linkedin', 'github', 'instagram']},
        'footer_text': 'Desenvolvimento front-end de interfaces rápidas, acessíveis e fáceis de manter.',
        'build': port_intermediario,
    },
    {
        'folder': 'portfolio-profissional', 'variant': 'portfolio-profissional', 'service': 'portfolio', 'name': 'Portfólio Profissional',
        'brand': 'Helena Prado', 'seo_title': 'Arquitetura e interiores', 'tagline': 'Arquitetura e interiores', 'fonts': ['bricolage-grotesque', 'figtree'],
        'preload': ['bricolage-grotesque-latin-opsz-normal.woff2', 'figtree-latin-wght-normal.woff2'],
        'description': 'Helena Prado, arquiteta: projetos residenciais, comerciais e de interiores, do primeiro esboço à entrega da obra.',
        'colors': {'primary': '#8a4b2f', 'secondary': '#f1e8de', 'accent': '#2f5d50', 'bg': '#faf7f2', 'heading': '#1c1714', 'text': '#5a4f47'},
        'nav': [('destaques', 'destaques', 'Destaques'), ('trabalhos', 'trabalhos', 'Trabalhos'), ('sobre', 'sobre', 'Sobre'), ('servicos', 'servicos', 'Serviços')],
        'cta': ('Iniciar um projeto', '#contato'),
        'hero': {'eyebrow': 'Arquiteta e designer de interiores', 'title': 'Espaços pensados para a vida que acontece dentro deles.',
                 'subtitle': 'Projetos residenciais, comerciais e de interiores com luz natural, materiais honestos e acompanhamento do início ao fim.',
                 'cta1': ('Ver projetos', '#destaques'), 'cta2': ('Iniciar um projeto', '#contato'), 'img': 'Início (foto de destaque de um projeto)'},
        'contact': {'whatsapp': DEMO_WA, 'email': 'contato@helenaprado.arq.br', 'phone': DEMO_TEL, 'address': 'Rua Harmonia, 300 · Vila Madalena · São Paulo – SP',
                    'social': ['instagram', 'pinterest', 'linkedin']},
        'footer_text': 'Arquitetura e design de interiores com luz natural, materiais honestos e acompanhamento do início ao fim.',
        'build': port_profissional,
    },
]


def main():
    for m in MODELS:
        root = REPO / 'templates' / m['folder']
        for name, content in {**static_files(m), **font_files(m)}.items():
            write(root / name, content)
        write(root / 'robots.txt', ROBOTS)
        if not (root / 'css' / 'styles.css').exists():
            print(f'atenção: crie {root.relative_to(REPO)}/css/styles.css (identidade visual do nível)')
    if stale:
        print('Desatualizado (rode python3 tools/templates/build-tiers.py):\n  ' + '\n  '.join(stale))
        sys.exit(1)


if __name__ == '__main__':
    main()
