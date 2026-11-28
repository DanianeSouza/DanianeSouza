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
// Cenário de dia (07:00–19:00, hora de Lisboa) ou de noite. O mapa (casinha, cerejeira, fonte,
// candeeiros, moinho) ganha vida: pás a rodar, fumo, água, luzes, pétalas, nuvens e estrelas.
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
const PLANTAS_Y = 284;            // base da fila de plantas (na relva, por baixo do caminho)
const MARGEM = 34;
const VEL = 40;                   // velocidade a flutuar (px/s)
const PARAGEM = 6;                // tempo de cada paragem (s)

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

  // linha do tempo: flutua da esquerda para a direita parando em cada atividade,
  // descansa na ponta, vira-se e volta a flutuar devagar até ao início (sem saltos).
  const xIni = 46, xFim = W - 46, DESCANSO = 2.4;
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
  t += (xFim - x) / VEL; x = xFim;
  eventos.push({ t, x, pose: 'flutuar' });
  t += DESCANSO;
  eventos.push({ t, x, pose: 'flutuar' });
  const tVira1 = t;
  t += (xFim - xIni) / VEL;
  eventos.push({ t, x: xIni, pose: 'flutuar' });
  const tVira2 = t;
  t += DESCANSO;
  eventos.push({ t, x: xIni, pose: 'flutuar' });
  const ciclo = t;
  const pct = v => `${((v / ciclo) * 100).toFixed(3)}%`;

  // movimento horizontal e viragem
  const kfMove = eventos.map(e => `${pct(e.t)}{transform:translateX(${e.x.toFixed(1)}px)}`).join('');
  const kfVira = `0%{transform:scaleX(1)}${pct(tVira1)}{transform:scaleX(-1)}${pct(tVira2)}{transform:scaleX(1)}100%{transform:scaleX(1)}`;

  // visibilidade de cada pose (só uma visível de cada vez)
  const poses = ['flutuar', ...new Set(paragens.map(p => p.acao))];
  const kfPose = pose => {
    const k = [];
    let anterior = null;
    for (const e of eventos) {
      const v = e.pose === pose ? 1 : 0;
      if (v !== anterior) { k.push(`${pct(e.t)}{opacity:${v}}`); anterior = v; }
    }
    return `@keyframes v-${pose}{0%{opacity:${pose === 'flutuar' ? 1 : 0}}${k.join('')}100%{opacity:${pose === 'flutuar' ? 1 : 0}}}`;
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
  // os desenhos do PixelLab vêm com tamanhos diferentes; este fator iguala o tamanho da menina em todas as poses
  const FATOR = { flutuar: 1.12, dormir: 1.0, comer: 0.97, regar: 0.97, gato: 0.84, cao: 0.8 };
  const FRAME = { flutuar: 0.17, dormir: 0.38, comer: 0.24, regar: 0.21, gato: 0.22, cao: 0.22 };
  const sprite = pose => {
    const pasta = join(ASSETS, 'anim', pose);
    const baixo = pose === 'flutuar' ? CHAO - 8 : CHAO;
    const classe = pose === 'flutuar' ? 'boia' : '';
    if (existsSync(pasta)) {
      return `<g class="pose" style="animation-name:v-${pose}"><g class="${classe}">${animado(pose, 0, baixo + 2, ESCALA * (FATOR[pose] || 1), FRAME[pose] || 0.15)}</g></g>`;
    }
    const href = img(pose);
    const { w, h } = tamanhos[pose];
    return `<g class="pose" style="animation-name:v-${pose}"><g class="${classe || (pose === 'dormir' ? 'respira' : '')}">
      <image href="${href}" x="${(-w / 2).toFixed(1)}" y="${baixo - h}" width="${w}" height="${h}"/></g></g>`;
  };
  const corpoPoses = poses.map(sprite).join('');
  let kfFrames = '';
  const fazKfFrames = () => [...framesUsados].map(n => `@keyframes fr${n}{0%{opacity:1}${(100 / n).toFixed(3)}%{opacity:0}100%{opacity:0}}`).join('');

  // ---------------------------------------------------------------- mapa vivo
  // O fundo é o mapa desenhado (casinha, cerejeira, fonte, candeeiros, morangos, placa e moinho).
  // Por cima animam-se as coisas do próprio mapa e os bichinhos do PixelLab.
  const tem = n => existsSync(join(ASSETS, 'anim', n));
  let s1 = 7;
  const r = () => ((s1 = (s1 * 9301 + 49297) % 233280) / 233280);
  let mapa = '', bichos = '';

  // pás do moinho a rodar (recortadas do próprio desenho)
  const pas = img(`pas-${cena}`), tp = tamanhos[`pas-${cena}`].w;
  mapa += `<g transform="translate(886.6 129.1)"><g class="roda"><image href="${pas}" x="${-tp / 2}" y="${-tp / 2}" width="${tp}" height="${tp}"/></g></g>`;

  // fumo da chaminé da casinha
  const corFumo = noite ? '#c9bde8' : '#ffffff';
  mapa += [0, 1, 2, 3].map(i => `<g class="fumo" style="animation-delay:${(-i * 1.1).toFixed(1)}s"><rect x="${48 + (i % 2) * 3}" y="94" width="${5 + (i % 2)}" height="${5 + (i % 2)}" fill="${corFumo}"/></g>`).join('');

  // fonte: gotas a cair dos dois lados e brilhos na água
  mapa += [0, 1, 2].map(i => [
    `<rect class="gota ge" style="animation-delay:${(-i * 0.4).toFixed(1)}s" x="375" y="202" width="2" height="3" fill="#e9fbff"/>`,
    `<rect class="gota gd" style="animation-delay:${(-i * 0.4 - 0.2).toFixed(1)}s" x="424" y="202" width="2" height="3" fill="#e9fbff"/>`,
    `<rect class="gota gt" style="animation-delay:${(-i * 0.5).toFixed(1)}s" x="399" y="190" width="2" height="2" fill="#e9fbff"/>`]).flat().join('');
  mapa += [[360, 217], [372, 216], [386, 218], [414, 217], [430, 216], [442, 218], [392, 201], [410, 201]].map(([x, y], i) =>
    `<rect class="luz" style="animation-delay:${(-i * 0.37).toFixed(2)}s;animation-duration:${(1.6 + (i % 3) * 0.5).toFixed(1)}s" x="${x}" y="${y}" width="2" height="2" fill="#ffffff"/>`).join('');

  // candeeiros e janelas: luz a pulsar (forte de noite, suave de dia)
  const luzes = [[289, 219, 16, 1], [622, 220, 16, 1], [290, 250, 26, 0.6], [623, 251, 26, 0.6]];
  const janelas = noite ? [[113, 154, 7], [45, 196, 10], [112, 198, 5], [887, 167, 7], [914, 190, 7]] : [];
  mapa += luzes.map(([x, y, rr, f], i) => `<circle class="pulsa" style="animation-delay:${(-i * 0.7).toFixed(1)}s;--max:${((noite ? 0.95 : 0.35) * f).toFixed(2)}" cx="${x}" cy="${y}" r="${rr}" fill="url(#luzCandeeiro)"/>`).join('');
  mapa += janelas.map(([x, y, rr], i) => `<circle class="pulsa" style="animation-delay:${(-i * 1.3).toFixed(1)}s;animation-duration:3.4s;--max:.8" cx="${x}" cy="${y}" r="${rr}" fill="url(#luzCandeeiro)"/>`).join('');

  // pétalas a cair da cerejeira
  mapa += Array.from({ length: noite ? 6 : 10 }, (_, i) =>
    `<g class="petala2" style="animation-delay:${(-r() * 9).toFixed(2)}s;animation-duration:${(6 + r() * 4).toFixed(1)}s"><rect x="${(152 + r() * 60).toFixed(0)}" y="${(148 + r() * 20).toFixed(0)}" width="3" height="2" fill="${['#ffc1d9', '#ffe0ee', '#f7a8cf'][i % 3]}"/></g>`).join('');

  // bichinhos: borboletas nas flores (dia), mocho na placa (noite), coelhinho na relva,
  
  if (tem('borboleta') && !noite) bichos += [[100, 200, 0], [680, 188, -5], [840, 205, -9]].map(([x, y, d]) =>
    `<g class="voa" style="animation-delay:${d}s"><g transform="translate(${x},${y})">${animado('borboleta', 0, 0, 0.6, 0.07)}</g></g>`).join('');
  if (tem('mocho') && noite) bichos += animado('mocho', 786, 201, 0.7, 0.25);
  let frente = '';
  if (tem('coelhinho')) frente += animado('coelhinho', 0, 300, 0.7, 0.11, { classe: 'coelho' });

  // jardim das contribuições: uma planta por semana, na relva por baixo do caminho
  const passo = (W - 2 * MARGEM) / semanas.length;
  const plantaHref = [0, 1, 2, 3, 4].map(n => img(`planta${n}`));
  const plantas = semanas.map((nivel, i) => {
    const { w, h } = tamanhos[`planta${nivel}`];
    const cx = MARGEM + (i + 0.5) * passo;
    return `<image class="planta" style="animation-delay:${(-i * 0.37).toFixed(2)}s" href="${plantaHref[nivel]}" x="${(cx - w / 2).toFixed(1)}" y="${PLANTAS_Y - h}" width="${w}" height="${h}"/>`;
  }).join('');

  // pirilampos (noite) na relva
  let s = 3;
  const rnd = () => ((s = (s * 9301 + 49297) % 233280) / 233280);
  const pirilampos = noite ? Array.from({ length: 20 }, () =>
    `<circle cx="${(rnd() * W).toFixed(0)}" cy="${(185 + rnd() * 110).toFixed(0)}" r="${(1.1 + rnd() * 1.1).toFixed(1)}" fill="#fff6b0" class="luz" style="animation-delay:${(-rnd() * 4).toFixed(2)}s;animation-duration:${(3 + rnd() * 3).toFixed(1)}s"/>`).join('') : '';

  const fundo = img(`fundo-${cena}`);

  // nuvens pequenas do mapa a atravessar o céu devagar (começam onde estavam no desenho)
  const nuvens = [[0, 312, 77, 170], [1, 396, 135, 210], [2, 546, 72, 150], [3, 608, 107, 190]].map(([n, x0, y, dur]) => {
    const nome = `nuvem-${cena}-${n}`, href = img(nome), { w, h } = tamanhos[nome];
    const atraso = -dur * (x0 + 80) / (W + 80);
    return `<image class="nuvem" style="animation-duration:${dur}s;animation-delay:${atraso.toFixed(1)}s" href="${href}" x="-80" y="${y}" width="${w}" height="${h}"/>`;
  }).join('');

  // estrelas do próprio desenho a cintilar e brilho da lua (noite)
  let extras = '';
  if (noite) {
    const estrelas = JSON.parse(readFileSync(join(ASSETS, 'estrelas.json'), 'utf8'));
    extras += `<circle class="lua" cx="488" cy="53" r="52" fill="url(#brilho)"/>`;
    extras += estrelas.map(([x, y], i) =>
      `<path class="brilha" style="animation-delay:${(-(i * 0.53) % 4).toFixed(2)}s;animation-duration:${(2.5 + (i % 5) * 0.6).toFixed(1)}s" d="M${x} ${y - 4}L${x + 1} ${y - 1}L${x + 4} ${y}L${x + 1} ${y + 1}L${x} ${y + 4}L${x - 1} ${y + 1}L${x - 4} ${y}L${x - 1} ${y - 1}Z" fill="#fffbe6"/>`).join('');
  }

  return `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}" role="img" aria-label="Uma menina de pijama passeia pelo jardim das minhas contribuições no GitHub">
<style>
.anda{animation:mover ${ciclo.toFixed(2)}s linear infinite}
@keyframes mover{${kfMove}}
.vira{animation:vira ${ciclo.toFixed(2)}s step-end infinite}
@keyframes vira{${kfVira}}
.pose{opacity:0;animation-duration:${ciclo.toFixed(2)}s;animation-timing-function:step-end;animation-iteration-count:infinite}
${poses.map(kfPose).join('\n')}
.boia{animation:boia 2.4s ease-in-out infinite}
@keyframes boia{0%,100%{transform:translateY(0)}50%{transform:translateY(-3px)}}
.f{opacity:0}
${fazKfFrames()}
.coelho{animation:coelho 30s ease-in-out infinite}
@keyframes coelho{0%,100%{transform:translateX(470px)}45%{transform:translateX(700px)}55%{transform:translateX(700px)}}
.voa{animation:voa 14s ease-in-out infinite}
@keyframes voa{0%,100%{transform:translate(0,0)}25%{transform:translate(60px,-25px)}50%{transform:translate(120px,10px)}75%{transform:translate(50px,30px)}}
.passeio{animation-name:passeio;animation-timing-function:linear;animation-iteration-count:infinite}
@keyframes passeio{from{transform:translateX(-60px)}to{transform:translateX(${W + 60}px)}}
.roda{transform-origin:0 0;animation:roda 16s linear infinite}
@keyframes roda{to{transform:rotate(360deg)}}
.fumo{animation:fumo 4.4s ease-out infinite;opacity:0}
@keyframes fumo{0%{transform:translate(0,0) scale(.6);opacity:0}15%{opacity:.85}100%{transform:translate(14px,-34px) scale(1.6);opacity:0}}
.gota{opacity:0;animation:1.2s linear infinite}
.ge{animation-name:ge}.gd{animation-name:gd}.gt{animation-name:gt}
@keyframes ge{0%{transform:translate(0,0);opacity:1}100%{transform:translate(-3px,13px);opacity:.2}}
@keyframes gd{0%{transform:translate(0,0);opacity:1}100%{transform:translate(3px,13px);opacity:.2}}
@keyframes gt{0%{transform:translate(0,0);opacity:1}100%{transform:translate(0,9px);opacity:0}}
.pulsa{animation:pulsa 2.6s ease-in-out infinite}
@keyframes pulsa{0%,100%{opacity:calc(var(--max) * .55)}50%{opacity:var(--max)}}
.petala2{animation-name:petala2;animation-timing-function:linear;animation-iteration-count:infinite;opacity:0}
@keyframes petala2{0%{transform:translate(0,0);opacity:0}10%{opacity:1}40%{transform:translate(14px,30px)}70%{transform:translate(4px,55px)}90%{opacity:1}100%{transform:translate(18px,80px);opacity:0}}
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
@media (prefers-reduced-motion:reduce){.anda,.pose,.boia,.respira,.planta,.luz,.f,.nuvem,.brilha,.lua,.petala,.coelho,.voa,.passeio,.vira,.roda,.fumo,.gota,.pulsa,.petala2{animation:none}.pose{opacity:0}.pose:first-child{opacity:1}}
</style>
<defs>${defs.join('')}<radialGradient id="luzCandeeiro"><stop offset="0" stop-color="#ffe9a0" stop-opacity=".9"/><stop offset=".45" stop-color="#ffd36b" stop-opacity=".45"/><stop offset="1" stop-color="#ffd36b" stop-opacity="0"/></radialGradient><radialGradient id="brilho"><stop offset="0" stop-color="#fff4c4" stop-opacity=".55"/><stop offset="1" stop-color="#fff4c4" stop-opacity="0"/></radialGradient><clipPath id="cantos"><rect width="${W}" height="${H}" rx="14"/></clipPath></defs>
<g clip-path="url(#cantos)">
<image href="${fundo}" x="0" y="0" width="${W}" height="${H}"/>
${nuvens}
${extras}
${mapa}
${bichos}
${plantas}
${pirilampos}
<g class="anda"><g class="vira">${corpoPoses}</g></g>
${frente}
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
