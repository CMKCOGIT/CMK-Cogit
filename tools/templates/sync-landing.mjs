// Copia o script do site, o painel "Personalizar" e o CSS-base (fonte única em tools/templates/base/)
// para cada modelo pronto editável: landing pages, sites institucionais e portfólios por nível.
// Rode depois de editar landing-site.js, landing-editor.js ou model-base.css.
// Uso: node tools/templates/sync-landing.mjs           -> copia
//      node tools/templates/sync-landing.mjs --check   -> falha se alguma cópia estiver diferente
import fs from 'node:fs';
import path from 'node:path';

const repo = path.resolve(import.meta.dirname, '../..');
export const LANDING_MODELS = ['landing-basica', 'landing-profissional', 'landing-formal'];
// Site institucional e portfólio por nível (páginas geradas por tools/templates/build-tiers.py)
export const TIER_MODELS = ['institucional-basico', 'institucional-intermediario', 'institucional-profissional', 'portfolio-basico', 'portfolio-intermediario', 'portfolio-profissional'];
const FILES = [['landing-site.js', 'js/site.js'], ['landing-editor.js', 'js/editor.js']];
const TIER_FILES = [...FILES, ['model-base.css', 'css/base.css']];

let stale = 0;
for (const [models, files] of [[LANDING_MODELS, FILES], [TIER_MODELS, TIER_FILES]]) {
  for (const model of models) {
    for (const [src, dest] of files) {
      const from = fs.readFileSync(path.join(repo, 'tools/templates/base', src), 'utf8');
      const to = path.join(repo, 'templates', model, dest);
      const current = fs.existsSync(to) ? fs.readFileSync(to, 'utf8') : '';
      if (current === from) continue;
      if (process.argv.includes('--check')) { console.error(`${model}/${dest} desatualizado: rode node tools/templates/sync-landing.mjs`); stale += 1; }
      else { fs.mkdirSync(path.dirname(to), { recursive: true }); fs.writeFileSync(to, from); console.log(`${model}/${dest} atualizado`); }
    }
  }
}
if (stale) process.exit(1);
