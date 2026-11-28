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

import { mkdirSync, readFileSync, writeFileSync } from 'node:fs';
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
// Guarda só os blocos de imagem do PNG (tira metadados), para o SVG ficar leve.
function limparPNG(buf) {
  const manter = new Set(['IHDR', 'PLTE', 'tRNS', 'IDAT', 'IEND']);
  const partes = [buf.subarray(0, 8)];
  for (let i = 8; i < buf.length;) {
    const len = buf.readUInt32BE(i), tipo = buf.toString('ascii', i + 4, i + 8);
    if (manter.has(tipo)) partes.push(buf.subarray(i, i + 12 + len));
    i += 12 + len;
  }
  return Buffer.concat(partes);
}
function img(nome) {
  const buf = limparPNG(readFileSync(join(ASSETS, `${nome}.png`)));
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

  const sprite = pose => {
    const href = img(pose);
    const { w, h } = tamanhos[pose];
    const baixo = pose === 'flutuar' ? CHAO - 10 : CHAO;
    return `<g class="pose" style="animation-name:v-${pose}"><g class="${pose === 'flutuar' ? 'boia' : pose === 'dormir' ? 'respira' : ''}">
      <image href="${href}" x="${(-w / 2).toFixed(1)}" y="${baixo - h}" width="${w}" height="${h}"/></g></g>`;
  };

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

  return `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}" role="img" aria-label="Uma menina de pijama passeia pelo jardim das minhas contribuições no GitHub">
<style>
.anda{animation:mover ${ciclo.toFixed(2)}s linear infinite}
@keyframes mover{${kfMove}}
.pose{opacity:0;animation-duration:${ciclo.toFixed(2)}s;animation-timing-function:step-end;animation-iteration-count:infinite}
${poses.map(kfPose).join('\n')}
.boia{animation:boia 2.4s ease-in-out infinite}
@keyframes boia{0%,100%{transform:translateY(0)}50%{transform:translateY(-5px)}}
.respira{transform-box:fill-box;transform-origin:bottom center;animation:respira 3s ease-in-out infinite}
@keyframes respira{0%,100%{transform:scaleY(1)}50%{transform:scaleY(1.025)}}
.planta{transform-box:fill-box;transform-origin:bottom center;animation:abana 4s ease-in-out infinite}
@keyframes abana{0%,100%{transform:rotate(-3deg)}50%{transform:rotate(3deg)}}
.luz{animation-name:pisca;animation-timing-function:ease-in-out;animation-iteration-count:infinite}
@keyframes pisca{0%,100%{opacity:.15}50%{opacity:.95}}
@media (prefers-reduced-motion:reduce){.anda,.pose,.boia,.respira,.planta,.luz{animation:none}.pose{opacity:0}.pose:first-child{opacity:1}}
</style>
<defs><clipPath id="cantos"><rect width="${W}" height="${H}" rx="14"/></clipPath></defs>
<g clip-path="url(#cantos)">
<image href="${fundo}" x="0" y="0" width="${W}" height="${H}"/>
${pirilampos}
${plantas}
<g class="anda">${poses.map(sprite).join('')}</g>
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
