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

  // Registo de frames: cada imagem entra uma vez em <defs> e é reutilizada com <use>.
  const defs = [];
  const registo = {};
  const framesUsados = new Set();
  const regFrames = nome => {
    if (registo[nome]) return registo[nome];
    const pasta = join(ASSETS, 'anim', nome);
    const ficheiros = readdirSync(pasta).filter(f => f.endsWith('.png')).sort().slice(1); // o 0 é a imagem original
    const ids = ficheiros.map((f, i) => {
      const id = `${nome}-${i}`;
      defs.push(`<image id="${id}" href="${img(join('anim', nome, f.replace('.png', '')))}"/>`);
      return id;
    });
    const t = tamanhos[join('anim', nome, ficheiros[0].replace('.png', ''))];
    return (registo[nome] = { ids, w: t.w, h: t.h });
  };
  // Grupo animado: frames do PixelLab a trocar (com ida-e-volta opcional) centrados em x, com a base em y.
  const animado = (nome, x, baseY, esc, dt, { vaivem = false, classe = '', estilo = '' } = {}) => {
    const { ids, w, h } = regFrames(nome);
    const seq = vaivem ? [...ids, ...ids.slice(1, -1).reverse()] : ids;
    const n = seq.length; framesUsados.add(n);
    const fw = w * esc, fh = h * esc;
    const usos = seq.map((id, i) => `<use href="#${id}" class="f" style="animation:fr${n} ${(n * dt).toFixed(2)}s step-end ${(i * dt).toFixed(2)}s infinite" transform="translate(${(x - fw / 2).toFixed(1)},${(baseY - fh).toFixed(1)}) scale(${esc})"/>`).join('');
    return `<g class="${classe}" style="${estilo}">${usos}</g>`;
  };

  // Cada pose: animação do PixelLab (assets/mundo/anim/<pose>/*.png) se existir,
  // senão a imagem parada (assets/mundo/<pose>.png).
  const ESCALA = 0.8;         // os frames têm 128 px; mostram-se a ~102 px
  const FRAME = { flutuar: 0.13, dormir: 0.28, comer: 0.17, regar: 0.15, gato: 0.14, cao: 0.14 };
  const sprite = pose => {
    const pasta = join(ASSETS, 'anim', pose);
    const baixo = pose === 'flutuar' ? CHAO - 8 : CHAO;
    const classe = pose === 'flutuar' ? 'boia' : '';
    if (existsSync(pasta)) {
      return `<g class="pose" style="animation-name:v-${pose}"><g class="${classe}">${animado(pose, 0, baixo + 2, ESCALA, FRAME[pose] || 0.15)}</g></g>`;
    }
    const href = img(pose);
    const { w, h } = tamanhos[pose];
    return `<g class="pose" style="animation-name:v-${pose}"><g class="${classe || (pose === 'dormir' ? 'respira' : '')}">
      <image href="${href}" x="${(-w / 2).toFixed(1)}" y="${baixo - h}" width="${w}" height="${h}"/></g></g>`;
  };
  const corpoPoses = poses.map(sprite).join('');
  let kfFrames = '';
  const fazKfFrames = () => [...framesUsados].map(n => `@keyframes fr${n}{0%{opacity:1}${(100 / n).toFixed(3)}%{opacity:0}100%{opacity:0}}`).join('');

  // Cenário vivo (frames do PixelLab): casinha com fumo, moinho, candeeiros, mocho,
  // coelhinho, borboletas (dia) e o gatinho e o cãozinho a passear.
  const tem = n => existsSync(join(ASSETS, 'anim', n));
  let cenario = '', bichos = '';
  if (tem('casinha')) cenario += animado('casinha', 120, 238, 0.85, 0.22);
  if (tem('moinho')) cenario += animado('moinho', 850, 236, 0.85, 0.12);
  if (tem('lanterna')) cenario += [300, 640].map(x => animado('lanterna', x, 252, 0.9, 0.16, { classe: noite ? 'brilhoLuz' : '' })).join('');
  if (tem('mocho') && noite) cenario += animado('mocho', 700, 246, 0.8, 0.25);
  if (tem('coelhinho')) bichos += animado('coelhinho', 0, 262, 0.75, 0.11, { classe: 'coelho' });
  if (tem('borboleta') && !noite) bichos += [[180, 150, 0], [520, 120, -7], [760, 170, -3]].map(([x, y, d]) =>
    `<g class="voa" style="animation-delay:${d}s"><g transform="translate(${x},${y})">${animado('borboleta', 0, 0, 0.7, 0.07)}</g></g>`).join('');
  if (tem('gatinho')) bichos += `<g class="passeio" style="animation-duration:46s;animation-delay:-12s">${animado('gatinho', 0, 312, 0.75, 0.16, { vaivem: true })}</g>`;
  if (tem('cao_solo')) bichos += `<g class="passeio" style="animation-duration:58s;animation-delay:-35s">${animado('cao_solo', 0, 314, 0.8, 0.16, { vaivem: true })}</g>`;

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
${fazKfFrames()}
.coelho{animation:coelho 26s ease-in-out infinite}
@keyframes coelho{0%,100%{transform:translateX(230px)}45%{transform:translateX(420px)}55%{transform:translateX(420px)}}
.voa{animation:voa 14s ease-in-out infinite}
@keyframes voa{0%,100%{transform:translate(0,0)}25%{transform:translate(60px,-25px)}50%{transform:translate(120px,10px)}75%{transform:translate(50px,30px)}}
.passeio{animation-name:passeio;animation-timing-function:linear;animation-iteration-count:infinite}
@keyframes passeio{from{transform:translateX(-60px)}to{transform:translateX(${W + 60}px)}}
.brilhoLuz{filter:drop-shadow(0 0 6px #ffe9a8)}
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
@media (prefers-reduced-motion:reduce){.anda,.pose,.boia,.respira,.planta,.luz,.f,.nuvem,.brilha,.lua,.petala,.coelho,.voa,.passeio{animation:none}.pose{opacity:0}.pose:first-child{opacity:1}}
</style>
<defs>${defs.join('')}<radialGradient id="brilho"><stop offset="0" stop-color="#fff4c4" stop-opacity=".55"/><stop offset="1" stop-color="#fff4c4" stop-opacity="0"/></radialGradient><clipPath id="cantos"><rect width="${W}" height="${H}" rx="14"/></clipPath></defs>
<g clip-path="url(#cantos)">
<image href="${fundo}" x="0" y="0" width="${W}" height="${H}"/>
${nuvens}
${extras}
${pirilampos}
${cenario}
${plantas}
<g class="anda">${corpoPoses}</g>
${bichos}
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
