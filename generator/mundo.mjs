// =============================================================================
// Mundo de sonho — o gráfico de contribuições como um jardim
// -----------------------------------------------------------------------------
// Lê o calendário de contribuições do GitHub (API GraphQL) e gera um SVG
// animado: uma menina de pijama flutua pelo jardim e para para fazer coisas
// conforme a atividade dessa semana. Cada semana é uma planta no chão.
//
//   nível 0 → dorme na almofada      nível 1 → come uma bolacha
//   nível 2 → rega as flores         nível 3 → faz festas ao gatinho siamês
//   nível 4 → faz festas ao cãozinho Groenendael
//
// Cenário de dia (07:00–19:00, hora de Lisboa) ou de noite, com pirilampos.
//
// Uso:
//   GITHUB_TOKEN=... node generator/mundo.mjs <utilizador> [pasta-de-saida]
//   node generator/mundo.mjs --exemplo [pasta-de-saida]     (sem rede)
// Gera: mundo.svg (cena da hora atual), mundo-dia.svg e mundo-noite.svg
// Sem dependências: Node.js 18+.
// =============================================================================

import { existsSync, mkdirSync, readdirSync, readFileSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const AQUI = dirname(fileURLToPath(import.meta.url));
const ASSETS = join(AQUI, '..', 'assets', 'mundo');

const W = 960, H = 320;           // tamanho da cena (igual ao fundo)
const CHAO = 282;                 // linha onde a menina "assenta"
const PLANTAS_Y = 256;            // base da fila de plantas (canteiro na relva, atrás da menina)
const MARGEM = 34;
const VEL = 62;                   // velocidade a flutuar (px/s)
const PARAGEM = 3.2;              // tempo de cada paragem (s)
const FADE = 0.8;

const ACOES = ['dormir', 'comer', 'regar', 'gato', 'cao'];

// ------------------------------------------------------------------ imagens
const tamanhos = {};
function img(nome) {
  const buf = readFileSync(join(ASSETS, `${nome}.png`));
  tamanhos[nome] = { w: buf.readUInt32BE(16), h: buf.readUInt32BE(20) };
  return `data:image/png;base64,${buf.toString('base64')}`;
}

// ------------------------------------------------------------------ dados
const NIVEL = { NONE: 0, FIRST_QUARTILE: 1, SECOND_QUARTILE: 2, THIRD_QUARTILE: 3, FOURTH_QUARTILE: 4 };

async function lerSemanas(login, token) {
  const query = `query($login:String!){user(login:$login){contributionsCollection{contributionCalendar{
    weeks{contributionDays{contributionLevel}}}}}}`;
  const res = await fetch('https://api.github.com/graphql', {
    method: 'POST',
    headers: { Authorization: `bearer ${token}`, 'Content-Type': 'application/json', 'User-Agent': 'mundo-contribuicoes' },
    body: JSON.stringify({ query, variables: { login } }),
  });
  if (!res.ok) throw new Error(`GitHub GraphQL respondeu ${res.status}`);
  const json = await res.json();
  if (json.errors) throw new Error(JSON.stringify(json.errors));
  // nível da semana = o dia mais ativo dessa semana
  return json.data.user.contributionsCollection.contributionCalendar.weeks
    .map(w => Math.max(0, ...w.contributionDays.map(d => NIVEL[d.contributionLevel] ?? 0)));
}

function semanasExemplo() {
  let s = 11;
  const rnd = () => ((s = (s * 9301 + 49297) % 233280) / 233280);
  return Array.from({ length: 53 }, () => Math.floor(rnd() * 5));
}

// ------------------------------------------------------------------ paragens
// Uma paragem por cada tipo de atividade que existe nos dados (a semana mais
// recente desse nível), ordenadas da esquerda para a direita. Se houver poucas,
// junta sestas nas semanas paradas.
function escolherParagens(semanas) {
  const xSemana = i => MARGEM + (i + 0.5) * ((W - 2 * MARGEM) / semanas.length);
  const escolhidas = new Map();
  for (let nivel = 4; nivel >= 0; nivel--) {
    for (let i = semanas.length - 1; i >= 0; i--) {
      if (semanas[i] === nivel && ![...escolhidas.keys()].some(j => Math.abs(j - i) < 6)) { escolhidas.set(i, nivel); break; }
    }
  }
  for (let i = 4; escolhidas.size < 4 && i < semanas.length - 4; i += 9) {
    if (![...escolhidas.keys()].some(j => Math.abs(j - i) < 6)) escolhidas.set(i, 0);
  }
  return [...escolhidas.entries()].sort((a, b) => a[0] - b[0])
    .map(([i, nivel]) => ({ x: xSemana(i), acao: ACOES[nivel] }));
}

// ------------------------------------------------------------------ SVG
function gerarSVG(semanas, cena) {
  const noite = cena === 'noite';
  const paragens = escolherParagens(semanas);

  // linha do tempo: flutua até cada paragem, faz a ação, segue; no fim desaparece
  const xIni = -30, xFim = W + 30;
  const eventos = []; // {t, x, pose}
  let t = 0, x = xIni;
  eventos.push({ t, x, pose: 'flutuar' });
  for (const p of paragens) {
    t += (p.x - x) / VEL; x = p.x;
    eventos.push({ t, x, pose: 'flutuar' });
    eventos.push({ t: t + 0.01, x, pose: p.acao });
    t += PARAGEM;
    eventos.push({ t, x, pose: p.acao });
    eventos.push({ t: t + 0.01, x, pose: 'flutuar' });
  }
  t += (xFim - x) / VEL;
  eventos.push({ t, x: xFim, pose: 'flutuar' });
  const ciclo = t + FADE;
  const pct = v => `${((v / ciclo) * 100).toFixed(3)}%`;

  // movimento horizontal
  const kfMove = eventos.map(e => `${pct(e.t)}{transform:translateX(${e.x.toFixed(1)}px)}`).join('')
    + `100%{transform:translateX(${xIni}px)}`;

  // visibilidade de cada pose (só uma visível de cada vez)
  const poses = ['flutuar', ...new Set(paragens.map(p => p.acao))];
  const kfPose = pose => {
    const k = [];
    let anterior = null;
    for (const e of eventos) {
      const v = e.pose === pose ? 1 : 0;
      if (v !== anterior) { k.push(`${pct(e.t)}{opacity:${v}}`); anterior = v; }
    }
    k.push(`${pct(ciclo - FADE)}{opacity:${pose === 'flutuar' ? 1 : 0}}100%{opacity:0}`);
    return `@keyframes v-${pose}{0%{opacity:${pose === 'flutuar' ? 1 : 0}}${k.join('')}}`;
  };

  // Cada pose: animação do PixelLab (assets/mundo/anim/<pose>/*.png) se existir,
  // senão a imagem parada (assets/mundo/<pose>.png).
  const ESCALA = 0.8;         // os frames têm 128 px; mostram-se a ~102 px
  const FRAME = { flutuar: 0.13, dormir: 0.28, comer: 0.17, regar: 0.15, gato: 0.17, cao: 0.17 };
  const sprite = pose => {
    const pasta = join(ASSETS, 'anim', pose);
    const baixo = pose === 'flutuar' ? CHAO - 8 : CHAO;
    const classe = pose === 'flutuar' ? 'boia' : '';
    if (existsSync(pasta)) {
      const ficheiros = readdirSync(pasta).filter(f => f.endsWith('.png')).sort().slice(1); // o 0 é a imagem original
      const n = ficheiros.length, dt = FRAME[pose] || 0.15, tam = 128 * ESCALA;
      const frames = ficheiros.map((f, i) => {
        const href = img(join('anim', pose, f.replace('.png', '')));
        return `<image class="f" style="animation:fr${n} ${(n * dt).toFixed(2)}s step-end ${(i * dt).toFixed(2)}s infinite" href="${href}" x="${(-tam / 2).toFixed(1)}" y="${(baixo - tam).toFixed(1)}" width="${tam.toFixed(1)}" height="${tam.toFixed(1)}"/>`;
      }).join('');
      framesUsados.add(n);
      return `<g class="pose" style="animation-name:v-${pose}"><g class="${classe}">${frames}</g></g>`;
    }
    const href = img(pose);
    const { w, h } = tamanhos[pose];
    return `<g class="pose" style="animation-name:v-${pose}"><g class="${classe || (pose === 'dormir' ? 'respira' : '')}">
      <image href="${href}" x="${(-w / 2).toFixed(1)}" y="${baixo - h}" width="${w}" height="${h}"/></g></g>`;
  };
  const framesUsados = new Set();
  const corpoPoses = poses.map(sprite).join('');
  const kfFrames = [...framesUsados].map(n => `@keyframes fr${n}{0%{opacity:1}${(100 / n).toFixed(3)}%{opacity:0}100%{opacity:0}}`).join('');

  // jardim: uma planta por semana
  const passo = (W - 2 * MARGEM) / semanas.length;
  const plantaHref = [0, 1, 2, 3, 4].map(n => img(`planta${n}`));
  const plantas = semanas.map((nivel, i) => {
    const { w, h } = tamanhos[`planta${nivel}`];
    const cx = MARGEM + (i + 0.5) * passo;
    return `<image class="planta" style="animation-delay:${(-i * 0.37).toFixed(2)}s" href="${plantaHref[nivel]}" x="${(cx - w / 2).toFixed(1)}" y="${PLANTAS_Y - h}" width="${w}" height="${h}"/>`;
  }).join('');

  // pirilampos (só de noite)
  let s = 3;
  const rnd = () => ((s = (s * 9301 + 49297) % 233280) / 233280);
  const pirilampos = noite ? Array.from({ length: 22 }, () =>
    `<circle cx="${(rnd() * W).toFixed(0)}" cy="${(150 + rnd() * 120).toFixed(0)}" r="${(1.2 + rnd() * 1.2).toFixed(1)}" fill="#fff6b0" class="luz" style="animation-delay:${(-rnd() * 4).toFixed(2)}s;animation-duration:${(3 + rnd() * 3).toFixed(1)}s"/>`).join('') : '';

  const fundo = img(`fundo-${cena}`);

  // nuvens extra a passar devagar (recortadas do próprio fundo)
  const nuvens = [[0, 30, 0.55, 150, 0], [2, 70, 0.9, 110, -60], [0, 8, 0.4, 190, -120], [2, 100, 0.7, 130, -30]]
    .map(([n, y, esc, dur, atraso]) => {
      const nome = `nuvem-${cena}-${n}`, href = img(nome), { w, h } = tamanhos[nome];
      return `<image class="nuvem" style="animation-duration:${dur}s;animation-delay:${atraso}s" href="${href}" x="${-w * esc}" y="${y}" width="${(w * esc).toFixed(0)}" height="${(h * esc).toFixed(0)}" opacity="${noite ? 0.75 : 0.85}"/>`;
    }).join('');

  // estrelas a cintilar e brilho da lua (noite) / pétalas a voar (dia)
  let extras = '';
  if (noite) {
    const estrelas = JSON.parse(readFileSync(join(ASSETS, 'estrelas.json'), 'utf8'));
    extras += `<circle class="lua" cx="520" cy="42" r="46" fill="url(#brilho)"/>`;
    extras += estrelas.map(([x, y], i) =>
      `<path class="brilha" style="animation-delay:${(-(i * 0.53) % 4).toFixed(2)}s;animation-duration:${(2.5 + (i % 5) * 0.6).toFixed(1)}s" d="M${x} ${y - 4}L${x + 1} ${y - 1}L${x + 4} ${y}L${x + 1} ${y + 1}L${x} ${y + 4}L${x - 1} ${y + 1}L${x - 4} ${y}L${x - 1} ${y - 1}Z" fill="#fffbe6"/>`).join('');
  } else {
    let p = 5;
    const r = () => ((p = (p * 9301 + 49297) % 233280) / 233280);
    extras += Array.from({ length: 16 }, (_, i) =>
      `<g class="petala" style="animation-delay:${(-r() * 14).toFixed(2)}s;animation-duration:${(10 + r() * 6).toFixed(1)}s"><rect x="${(r() * W).toFixed(0)}" y="-8" width="3" height="2" fill="${['#ffc1d9', '#ffe0ee', '#ffd1e6'][i % 3]}"/></g>`).join('');
  }

  return `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}" role="img" aria-label="Uma menina de pijama passeia pelo jardim das minhas contribuições no GitHub">
<style>
.anda{animation:mover ${ciclo.toFixed(2)}s linear infinite}
@keyframes mover{${kfMove}}
.pose{opacity:0;animation-duration:${ciclo.toFixed(2)}s;animation-timing-function:step-end;animation-iteration-count:infinite}
${poses.map(kfPose).join('\n')}
.boia{animation:boia 2.4s ease-in-out infinite}
@keyframes boia{0%,100%{transform:translateY(0)}50%{transform:translateY(-3px)}}
.f{opacity:0}
${kfFrames}
.respira{transform-box:fill-box;transform-origin:bottom center;animation:respira 3s ease-in-out infinite}
@keyframes respira{0%,100%{transform:scaleY(1)}50%{transform:scaleY(1.025)}}
.nuvem{animation-name:nuvem;animation-timing-function:linear;animation-iteration-count:infinite}
@keyframes nuvem{from{transform:translateX(0)}to{transform:translateX(${W + 320}px)}}
.brilha{transform-box:fill-box;transform-origin:center;animation-name:brilha;animation-timing-function:ease-in-out;animation-iteration-count:infinite}
@keyframes brilha{0%,100%{opacity:.25;transform:scale(.6)}50%{opacity:1;transform:scale(1.15)}}
.lua{transform-box:fill-box;transform-origin:center;animation:lua 5s ease-in-out infinite}
@keyframes lua{0%,100%{opacity:.55;transform:scale(.92)}50%{opacity:1;transform:scale(1.08)}}
.petala{animation-name:petala;animation-timing-function:linear;animation-iteration-count:infinite}
@keyframes petala{0%{transform:translate(0,0) rotate(0)}25%{transform:translate(-30px,70px)}50%{transform:translate(10px,150px)}75%{transform:translate(-25px,230px)}100%{transform:translate(5px,330px)}}
.planta{transform-box:fill-box;transform-origin:bottom center;animation:abana 4s ease-in-out infinite}
@keyframes abana{0%,100%{transform:rotate(-3deg)}50%{transform:rotate(3deg)}}
.luz{animation-name:pisca;animation-timing-function:ease-in-out;animation-iteration-count:infinite}
@keyframes pisca{0%,100%{opacity:.15}50%{opacity:.95}}
@media (prefers-reduced-motion:reduce){.anda,.pose,.boia,.respira,.planta,.luz,.f,.nuvem,.brilha,.lua,.petala{animation:none}.pose{opacity:0}.pose:first-child{opacity:1}}
</style>
<defs><radialGradient id="brilho"><stop offset="0" stop-color="#fff4c4" stop-opacity=".55"/><stop offset="1" stop-color="#fff4c4" stop-opacity="0"/></radialGradient><clipPath id="cantos"><rect width="${W}" height="${H}" rx="14"/></clipPath></defs>
<g clip-path="url(#cantos)">
<image href="${fundo}" x="0" y="0" width="${W}" height="${H}"/>
${nuvens}
${extras}
${pirilampos}
${plantas}
<g class="anda">${corpoPoses}</g>
</g>
</svg>`;
}

// ------------------------------------------------------------------ main
function cenaAgora() {
  const hora = Number(new Intl.DateTimeFormat('en-GB', { hour: 'numeric', hour12: false, timeZone: 'Europe/Lisbon' }).format(new Date()));
  return hora >= 7 && hora < 19 ? 'dia' : 'noite';
}

const args = process.argv.slice(2);
const exemplo = args.includes('--exemplo');
const resto = args.filter(a => a !== '--exemplo');
const login = exemplo ? null : (resto[0] || process.env.GITHUB_REPOSITORY_OWNER);
const saida = (exemplo ? resto[0] : resto[1]) || 'dist';

let semanas;
if (exemplo) semanas = semanasExemplo();
else {
  const token = process.env.GITHUB_TOKEN;
  if (!login || !token) { console.error('Falta o utilizador ou GITHUB_TOKEN (usa --exemplo para testar).'); process.exit(1); }
  semanas = await lerSemanas(login, token);
}

mkdirSync(saida, { recursive: true });
const dia = gerarSVG(semanas, 'dia'), noite = gerarSVG(semanas, 'noite');
writeFileSync(join(saida, 'mundo-dia.svg'), dia);
writeFileSync(join(saida, 'mundo-noite.svg'), noite);
writeFileSync(join(saida, 'mundo.svg'), cenaAgora() === 'dia' ? dia : noite);
console.log(`Gerado em ${saida}/ (${semanas.length} semanas, cena atual: ${cenaAgora()})`);
