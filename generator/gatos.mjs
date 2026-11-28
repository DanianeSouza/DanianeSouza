// =============================================================================
// Gatos siameses no gráfico de contribuições
// -----------------------------------------------------------------------------
// Lê o calendário de contribuições do GitHub (API GraphQL) e gera um SVG animado
// em que dois gatinhos siameses em pixel art correm um atrás do outro pela
// grelha. Cada quadrado com contribuições "salta" quando o primeiro gato passa.
//
// Uso:
//   GITHUB_TOKEN=... node generator/gatos.mjs <utilizador> [pasta-de-saida]
//   node generator/gatos.mjs --exemplo [pasta-de-saida]   (dados fictícios, sem rede)
//
// Gera: <saida>/gatos.svg (tema claro) e <saida>/gatos-dark.svg (tema escuro)
// Sem dependências: só Node.js 18+ (fetch nativo).
// =============================================================================

import { mkdirSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';

// ---------------------------------------------------------------- configuração
const CELL = 11;          // tamanho de cada quadrado (px)
const GAP = 3;            // espaço entre quadrados (px)
const PITCH = CELL + GAP;
const PAD_X = 40;         // margem lateral (os gatos entram e saem por aqui)
const PAD_TOP = 30;       // espaço por cima da 1.ª linha para as cabeças dos gatos
const PAD_BOTTOM = 12;
const PX = 2;             // tamanho de cada "pixel" do sprite
const SPEED = 170;        // velocidade dos gatos (px/s)
const HOP = 0.35;         // tempo do salto entre linhas (s)
const CHASE = 0.75;       // atraso do segundo gato (s)
const STEP = 0.22;        // duração de cada passo da animação das patas (s)

const TEMAS = {
  claro: {
    fundo: 'transparent',
    niveis: ['#ebedf0', '#c7d7ff', '#8fb0ff', '#4f8cff', '#1a27a8'],
    contorno: '#2b1d16',
  },
  escuro: {
    fundo: 'transparent',
    niveis: ['#161b22', '#0e2a6b', '#1a27a8', '#3a5bd9', '#4f8cff'],
    contorno: '#0d0906',
  },
};

// Cores do siamês: corpo creme, "pontos" castanho-escuros, olhos azuis.
const COR = {
  C: '#f4e8d2', // creme
  S: '#dcc6a2', // sombra do creme
  P: '#4a3428', // pontos (orelhas, máscara, patas, cauda)
  M: '#6e5242', // pontos mais claros (transição)
  E: '#5fb4ff', // olho azul
  N: '#e79aa0', // nariz rosa
};

// ---------------------------------------------------------------- dados
const NIVEL = { NONE: 0, FIRST_QUARTILE: 1, SECOND_QUARTILE: 2, THIRD_QUARTILE: 3, FOURTH_QUARTILE: 4 };

async function lerContribuicoes(login, token) {
  const query = `query($login:String!){user(login:$login){contributionsCollection{contributionCalendar{
    weeks{contributionDays{contributionCount weekday contributionLevel}}}}}}`;
  const res = await fetch('https://api.github.com/graphql', {
    method: 'POST',
    headers: { Authorization: `bearer ${token}`, 'Content-Type': 'application/json', 'User-Agent': 'gatos-contribuicoes' },
    body: JSON.stringify({ query, variables: { login } }),
  });
  if (!res.ok) throw new Error(`GitHub GraphQL respondeu ${res.status}`);
  const json = await res.json();
  if (json.errors) throw new Error(JSON.stringify(json.errors));
  const weeks = json.data.user.contributionsCollection.contributionCalendar.weeks;
  // grelha[semana][diaDaSemana] = nível 0..4 (dias que ainda não existem = null)
  return weeks.map(w => {
    const col = Array(7).fill(null);
    for (const d of w.contributionDays) col[d.weekday] = NIVEL[d.contributionLevel] ?? 0;
    return col;
  });
}

function dadosExemplo() {
  let s = 7;
  const rnd = () => ((s = (s * 9301 + 49297) % 233280) / 233280);
  return Array.from({ length: 53 }, () =>
    Array.from({ length: 7 }, () => { const r = rnd(); return r < 0.55 ? 0 : r < 0.75 ? 1 : r < 0.88 ? 2 : r < 0.96 ? 3 : 4; }));
}

// ---------------------------------------------------------------- sprite
// Desenha o gato (virado para a direita) numa matriz de letras e devolve
// os "pixels" já com contorno automático. Duas poses para a corrida.
const SW = 26, SH = 15;

function desenharGato(pose) {
  const m = Array.from({ length: SH }, () => Array(SW).fill('.'));
  const set = (x, y, c) => { if (x >= 0 && x < SW && y >= 0 && y < SH) m[y][x] = c; };
  const rect = (x0, y0, x1, y1, c) => { for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) set(x, y, c); };

  // cauda (escura, levantada em curva)
  const cauda = pose === 0
    ? [[1, 2], [2, 2], [1, 3], [2, 4], [3, 5], [4, 6], [3, 4], [4, 5], [5, 6], [5, 7]]
    : [[0, 4], [1, 4], [1, 5], [2, 5], [2, 6], [3, 6], [3, 7], [4, 7], [5, 7], [4, 6]];
  for (const [x, y] of cauda) set(x, y, 'P');

  // corpo
  rect(5, 6, 17, 10, 'C');
  rect(6, 5, 16, 5, 'C');
  rect(6, 10, 16, 11, 'S');
  rect(5, 7, 6, 9, 'M'); // traseiro um pouco mais escuro

  // cabeça
  rect(16, 2, 22, 8, 'C');
  rect(17, 1, 21, 1, 'C');
  // orelhas
  set(16, 0, 'P'); set(16, 1, 'P'); set(17, 0, 'P');
  set(21, 0, 'P'); set(22, 0, 'P'); set(22, 1, 'P');
  // máscara do siamês
  rect(18, 4, 23, 7, 'P');
  rect(19, 3, 22, 3, 'M');
  set(23, 5, 'P'); set(24, 6, 'P');
  // olho azul e nariz rosa
  set(20, 4, 'E'); set(21, 4, 'E');
  set(24, 5, 'N');
  // queixo claro
  rect(19, 8, 21, 8, 'S');

  // patas (escuras) — duas poses de corrida
  const patas = pose === 0
    ? [[17, 11], [18, 12], [19, 13], [20, 13], [15, 11], [16, 12], [16, 13], // frente esticada
       [7, 11], [6, 12], [5, 13], [4, 13], [9, 11], [9, 12], [9, 13]]       // trás esticada
    : [[14, 11], [14, 12], [15, 13], [16, 13], [12, 11], [12, 12], [12, 13], // frente recolhida
       [10, 11], [10, 12], [10, 13], [11, 13], [8, 11], [8, 12], [7, 13]];   // trás recolhida
  for (const [x, y] of patas) set(x, y, 'P');

  return m;
}

function spriteSVG(pose, contorno) {
  const m = desenharGato(pose);
  const cheio = (x, y) => y >= 0 && y < SH && x >= 0 && x < SW && m[y][x] !== '.';
  const partes = [];
  // contorno: cada pixel vazio que toca num pixel cheio
  for (let y = -1; y <= SH; y++) for (let x = -1; x <= SW; x++) {
    if (cheio(x, y)) continue;
    if (cheio(x + 1, y) || cheio(x - 1, y) || cheio(x, y + 1) || cheio(x, y - 1))
      partes.push(`<rect x="${x * PX}" y="${y * PX}" width="${PX}" height="${PX}" fill="${contorno}"/>`);
  }
  for (let y = 0; y < SH; y++) for (let x = 0; x < SW; x++) {
    const c = m[y][x];
    if (c !== '.') partes.push(`<rect x="${x * PX}" y="${y * PX}" width="${PX}" height="${PX}" fill="${COR[c]}"/>`);
  }
  return partes.join('');
}

// ---------------------------------------------------------------- percurso
// Os gatos percorrem as 7 linhas em ziguezague (esquerda→direita, depois
// direita→esquerda) e saltam de uma linha para a seguinte no fim de cada uma.
function percurso(cols) {
  const largura = cols * PITCH - GAP;
  const xIni = PAD_X - 30, xFim = PAD_X + largura + 30;
  const dur = (xFim - xIni) / SPEED;
  const segs = [];
  let t = 0;
  for (let r = 0; r < 7; r++) {
    const dir = r % 2 === 0 ? 1 : -1;
    const y = PAD_TOP + r * PITCH + CELL; // patas apoiadas na base da linha
    const a = dir === 1 ? xIni : xFim, b = dir === 1 ? xFim : xIni;
    segs.push({ r, dir, y, xa: a, xb: b, t0: t, t1: t + dur });
    t += dur + HOP;
  }
  // regresso ao início (sobe em salto longo)
  return { segs, ciclo: t + 0.6, largura };
}

function keyframesGato(segs, ciclo) {
  const pct = t => ((t / ciclo) * 100).toFixed(3);
  const tf = (x, y, dir) => `transform:translate(${x.toFixed(1)}px,${(y - SH * PX).toFixed(1)}px) scaleX(${dir})`;
  const k = [];
  segs.forEach((s, i) => {
    k.push(`${pct(s.t0)}%{${tf(s.xa, s.y, s.dir)}}`);
    k.push(`${pct(s.t1)}%{${tf(s.xb, s.y, s.dir)}}`);
    const prox = segs[i + 1];
    if (prox) k.push(`${pct(s.t1 + HOP / 2)}%{${tf(s.xb, s.y + (prox.y - s.y) / 2 - 10, prox.dir)}}`);
  });
  const ult = segs[segs.length - 1], prim = segs[0];
  k.push(`${pct(ciclo - 0.001)}%{${tf(ult.xb, ult.y, ult.dir)};opacity:0}`);
  k.push(`100%{${tf(prim.xa, prim.y, prim.dir)};opacity:0}`);
  return k.join('');
}

// ---------------------------------------------------------------- SVG
function gerarSVG(grelha, tema) {
  const cols = grelha.length;
  const { segs, ciclo, largura } = percurso(cols);
  const W = PAD_X * 2 + largura;
  const H = PAD_TOP + 7 * PITCH - GAP + PAD_BOTTOM;

  // quadrados (os que têm contribuições saltam quando o 1.º gato passa)
  const celulas = [];
  for (let c = 0; c < cols; c++) for (let r = 0; r < 7; r++) {
    const nivel = grelha[c][r];
    if (nivel === null) continue;
    const x = PAD_X + c * PITCH, y = PAD_TOP + r * PITCH;
    let estilo = '';
    if (nivel > 0) {
      const s = segs[r];
      const cx = x + CELL / 2 - 22 * s.dir; // quando a cabeça do gato chega ao quadrado
      const t = s.t0 + ((cx - s.xa) / (s.xb - s.xa)) * (s.t1 - s.t0);
      estilo = ` class="p" style="animation-delay:${(t - CHASE).toFixed(2)}s"`;
    }
    celulas.push(`<rect x="${x}" y="${y}" width="${CELL}" height="${CELL}" rx="2" fill="${tema.niveis[nivel]}"${estilo}/>`);
  }

  const poseA = spriteSVG(0, tema.contorno), poseB = spriteSVG(1, tema.contorno);
  const meio = (SW * PX) / 2;
  const gato = (id, atraso) => `
  <g class="gato" style="animation-delay:${atraso}s">
    <g transform="translate(${-meio},0)">
      <g class="pa">${poseA}</g><g class="pb">${poseB}</g>
    </g>
  </g>`;

  return `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}" role="img" aria-label="Dois gatinhos siameses a correr pelo gráfico de contribuições">
<style>
.gato{animation:corre ${ciclo.toFixed(2)}s linear infinite;transform-box:view-box;shape-rendering:crispEdges}
@keyframes corre{${keyframesGato(segs, ciclo)}}
.pa{animation:pa ${STEP * 2}s steps(1) infinite}.pb{animation:pb ${STEP * 2}s steps(1) infinite}
@keyframes pa{0%{opacity:1}50%{opacity:0}}@keyframes pb{0%{opacity:0}50%{opacity:1}}
.p{transform-box:fill-box;transform-origin:center;animation:salta ${ciclo.toFixed(2)}s ease-out infinite}
@keyframes salta{0%{transform:scale(1.55) translateY(-3px);filter:brightness(1.35)}1.6%{transform:scale(1) translateY(0);filter:none}100%{transform:scale(1)}}
@media (prefers-reduced-motion:reduce){.gato,.pa,.pb,.p{animation:none}}
</style>
<rect width="${W}" height="${H}" fill="${tema.fundo}"/>
<g>${celulas.join('')}</g>
${gato('lider', -CHASE)}
${gato('perseguidor', 0)}
</svg>`;
}

// ---------------------------------------------------------------- main
const args = process.argv.slice(2);
const exemplo = args.includes('--exemplo');
const resto = args.filter(a => a !== '--exemplo');
const login = exemplo ? null : (resto[0] || process.env.GITHUB_REPOSITORY_OWNER);
const saida = (exemplo ? resto[0] : resto[1]) || 'dist';

let grelha;
if (exemplo) {
  grelha = dadosExemplo();
} else {
  const token = process.env.GITHUB_TOKEN;
  if (!login || !token) {
    console.error('Falta o utilizador ou a variável GITHUB_TOKEN (usa --exemplo para testar sem rede).');
    process.exit(1);
  }
  grelha = await lerContribuicoes(login, token);
}

mkdirSync(saida, { recursive: true });
writeFileSync(join(saida, 'gatos.svg'), gerarSVG(grelha, TEMAS.claro));
writeFileSync(join(saida, 'gatos-dark.svg'), gerarSVG(grelha, TEMAS.escuro));
console.log(`Gerado em ${saida}/ (${grelha.length} semanas)`);
