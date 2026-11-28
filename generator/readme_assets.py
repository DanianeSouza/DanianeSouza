"""Gera as imagens SVG do README do perfil com a paleta e a fonte em pixel do mundo.

Uso: python generator/readme_assets.py  (a partir da raiz do repositório)
Precisa de: fonttools e brotli (pip install fonttools brotli) e da fonte em generator/fonte/.
"""
import base64, io, re
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
from fontTools import subset

RAIZ = Path(__file__).resolve().parent.parent
FONTE = RAIZ / 'generator' / 'fonte' / 'PixelifySans.ttf'
SAIDA = RAIZ / 'assets' / 'readme'
SAIDA.mkdir(parents=True, exist_ok=True)

# Paleta tirada do mundo animado
C = dict(
    ceu='#bfe3ff', ceu2='#e3f2ff', rosa='#f7c6d9', rosa2='#fde6ef', rosaF='#e86fa3',
    menta='#a8e6cb', menta2='#e2f7ec', verde='#6cc79a', lilas='#c9b6f0', lilas2='#efe8fc',
    roxo='#6b55b5', tinta='#3d2f6e', suave='#7a6aa8', lua='#ffe9a8', lua2='#fff6d6',
    branco='#fffafc', noite='#2e2466', noite2='#4b3a8f',
)
CARACTERES = ''.join(chr(c) for c in range(32, 127)) + 'ÀÁÂÃÇÉÊÍÓÔÕÚàáâãçéêíóôõú·–—→«»“”’…•'

# ---------- fonte: instâncias regular/negrito, métricas e woff2 embutido ----------
def instancia(peso):
    f = TTFont(str(FONTE))
    return instancer.instantiateVariableFont(f, {'wght': peso})

def woff2(peso):
    f = instancia(peso)
    o = subset.Options(); o.flavor = 'woff2'; o.layout_features = ['*']
    s = subset.Subsetter(o); s.populate(text=CARACTERES); s.subset(f)
    f.flavor = 'woff2'; b = io.BytesIO(); f.save(b)
    return base64.b64encode(b.getvalue()).decode()

METRICAS = {}
for peso in (400, 700):
    f = instancia(peso)
    cmap, hmtx, upm = f.getBestCmap(), f['hmtx'], f['head'].unitsPerEm
    METRICAS[peso] = (cmap, hmtx, upm)

def largura(txt, tam, peso=400):
    cmap, hmtx, upm = METRICAS[peso]
    return sum(hmtx[cmap.get(ord(ch), cmap[ord('?')])][0] for ch in txt) * tam / upm

def quebrar(txt, tam, maxw, peso=400):
    linhas, atual = [], ''
    for p in txt.split():
        t = (atual + ' ' + p).strip()
        if largura(t, tam, peso) <= maxw: atual = t
        else: linhas.append(atual); atual = p
    return linhas + [atual]

F400, F700 = woff2(400), woff2(700)
def estilo(extra=''):
    return (f"<style>@font-face{{font-family:P;font-weight:400;src:url(data:font/woff2;base64,{F400}) format('woff2')}}"
            f"@font-face{{font-family:P;font-weight:700;src:url(data:font/woff2;base64,{F700}) format('woff2')}}"
            f"text{{font-family:P,monospace}}{extra}</style>")

def esc(t):
    return t.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')

def guardar(nome, svg):
    (SAIDA / nome).write_text(svg, encoding='utf-8')
    print(f'{nome}: {len(svg)//1024} KB')

# ---------- pequenos desenhos em pixel ----------
def nuvem(x, y, s, cor):
    # nuvem feita de retângulos, em grelha de s px
    blocos = [(2,0,4,1),(1,1,7,1),(0,2,10,2),(1,4,8,1)]
    return ''.join(f'<rect x="{x+a*s}" y="{y+b*s}" width="{w*s}" height="{h*s}" fill="{cor}"/>' for a,b,w,h in blocos)

def estrela(x, y, s, cor):
    return (f'<rect x="{x}" y="{y-s}" width="{s}" height="{3*s}" fill="{cor}"/>'
            f'<rect x="{x-s}" y="{y}" width="{3*s}" height="{s}" fill="{cor}"/>')

def coracao(x, y, s, cor):
    padrao = ['.##.##.', '#######', '#######', '.#####.', '..###..', '...#...']
    return ''.join(f'<rect x="{x+i*s}" y="{y+j*s}" width="{s}" height="{s}" fill="{cor}"/>'
                   for j, l in enumerate(padrao) for i, c in enumerate(l) if c == '#')

def flor(x, y, s, petala, miolo):
    return (f'<rect x="{x}" y="{y-s}" width="{s}" height="{s}" fill="{petala}"/><rect x="{x-s}" y="{y}" width="{s}" height="{s}" fill="{petala}"/>'
            f'<rect x="{x+s}" y="{y}" width="{s}" height="{s}" fill="{petala}"/><rect x="{x}" y="{y+s}" width="{s}" height="{s}" fill="{petala}"/>'
            f'<rect x="{x}" y="{y}" width="{s}" height="{s}" fill="{miolo}"/><rect x="{x}" y="{y+2*s}" width="{s}" height="{2*s}" fill="{C["verde"]}"/>')

# ---------- cabeçalho ----------
def cabecalho():
    W, H = 960, 230
    nome, sub = 'Daniane Souza', 'Junior Software Developer · Porto'
    wn = largura(nome, 64, 700)
    nuvens = ''.join(f'<g class="nv" style="animation-duration:{d}s;animation-delay:{a}s">{nuvem(x, y, s, c)}</g>'
                     for x, y, s, c, d, a in [(40, 30, 7, '#ffffff', 38, 0), (690, 18, 6, C['rosa2'], 46, -14),
                                               (420, 150, 5, '#ffffff', 52, -30), (820, 120, 5, C['rosa2'], 40, -8)])
    brilhos = ''.join(f'<g class="br" style="animation-delay:{a}s">{estrela(x, y, 3, c)}</g>'
                      for x, y, c, a in [(150,120,C['lua'],0),(250,40,'#ffffff',.6),(330,175,C['rosaF'],1.2),(610,45,C['lua'],.3),
                                         (700,180,'#ffffff',1.5),(860,70,C['rosaF'],.9),(540,190,C['lua'],2.1),(90,190,'#ffffff',1.8)])
    colinas = (f'<path d="M0 205 Q120 180 240 200 T480 198 T720 196 T960 200 V{H} H0Z" fill="{C["menta"]}"/>'
               f'<path d="M0 215 Q160 200 320 214 T640 212 T960 214 V{H} H0Z" fill="{C["verde"]}"/>')
    flores = ''.join(flor(x, 214, 3, c, C['lua']) for x, c in
                     [(60,C['rosa']),(140,'#ffffff'),(300,C['lilas']),(470,C['rosa']),(610,'#ffffff'),(760,C['lilas']),(900,C['rosa'])])
    css = ('.nv{animation:nv linear infinite}@keyframes nv{0%{transform:translateX(-60px)}50%{transform:translateX(60px)}100%{transform:translateX(-60px)}}'
           '.br{animation:br 2.4s steps(2) infinite}@keyframes br{0%,100%{opacity:1}50%{opacity:.15}}'
           '.cor{animation:cor 1.6s ease-in-out infinite;transform-box:fill-box;transform-origin:center}'
           '@keyframes cor{0%,100%{transform:scale(1)}50%{transform:scale(1.18)}}'
           '@media (prefers-reduced-motion:reduce){.nv,.br,.cor{animation:none}}')
    x0 = (W - wn) / 2
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{nome}, {sub}">'
           f'{estilo(css)}<defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{C["ceu"]}"/>'
           f'<stop offset="1" stop-color="{C["rosa2"]}"/></linearGradient><clipPath id="r"><rect width="{W}" height="{H}" rx="18"/></clipPath></defs>'
           f'<g clip-path="url(#r)"><rect width="{W}" height="{H}" fill="url(#g)"/>{nuvens}{brilhos}{colinas}{flores}</g>'
           f'<text x="{W/2+4}" y="112" text-anchor="middle" font-size="64" font-weight="700" fill="{C["rosa"]}">{nome}</text>'
           f'<text x="{W/2}" y="108" text-anchor="middle" font-size="64" font-weight="700" fill="{C["tinta"]}">{nome}</text>'
           f'<g class="cor">{coracao(x0 + wn + 14, 62, 4, C["rosaF"])}</g>'
           f'<text x="{W/2}" y="150" text-anchor="middle" font-size="24" fill="{C["roxo"]}">{esc(sub)}</text></svg>')
    guardar('cabecalho.svg', svg)

# ---------- títulos de secção ----------
def titulo(ficheiro, texto, cor):
    W, H = 960, 58
    w = largura(texto, 30, 700)
    pw = w + 86
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{esc(texto)}">{estilo()}'
           f'<rect x="2" y="8" width="{pw:.0f}" height="44" rx="14" fill="{C["tinta"]}" opacity=".18"/>'
           f'<rect x="0" y="4" width="{pw:.0f}" height="44" rx="14" fill="{C["branco"]}" stroke="{cor}" stroke-width="3"/>'
           f'{coracao(16, 14, 4, cor if cor not in (C["lua"], C["ceu"], C["menta"]) else C["rosaF"])}'
           f'<text x="58" y="36" font-size="28" font-weight="700" fill="{C["tinta"]}">{esc(texto)}</text>'
           + ''.join(f'<rect x="{x}" y="24" width="8" height="4" fill="{cor}"/>' for x in range(int(pw + 18), W, 16))
           + '</svg>')
    guardar(ficheiro, svg)

# ---------- ferramentas ----------
GRUPOS = [
    ('Linguagens', C['rosa'], ['PHP', 'C#', 'JavaScript', 'TypeScript', 'Dart', 'HTML', 'CSS', 'SQL']),
    ('Frameworks', C['lilas'], ['Laravel', 'React', 'Node.js', 'Express', 'Inertia', 'Bootstrap']),
    ('Mobile', C['menta'], ['Flutter', 'BLoC / Cubit', 'Clean Architecture']),
    ('Dados', C['ceu'], ['MySQL', 'SQL Server', 'Supabase', 'Firebase']),
    ('Qualidade e APIs', C['lua'], ['PHPUnit', 'Playwright', 'Testes BLoC', 'Postman', 'Insomnia']),
    ('Processo', C['rosa2'], ['Git', 'GitHub Actions', 'Scrum', 'UML', 'Figma']),
]
def ferramentas():
    W, LH = 960, 50
    H = 20 + LH * len(GRUPOS)
    linhas = ''
    for i, (grupo, cor, itens) in enumerate(GRUPOS):
        y = 14 + i * LH
        linhas += f'<text x="20" y="{y+25}" font-size="18" font-weight="700" fill="{C["suave"]}">{grupo}</text>'
        x = 200
        for it in itens:
            w = largura(it, 17) + 26
            linhas += (f'<rect x="{x}" y="{y+4}" width="{w:.0f}" height="30" rx="8" fill="{cor}"/>'
                       f'<rect x="{x}" y="{y+30}" width="{w:.0f}" height="4" rx="2" fill="{C["tinta"]}" opacity=".12"/>'
                       f'<text x="{x+13}" y="{y+25}" font-size="17" fill="{C["tinta"]}">{esc(it)}</text>')
            x += w + 10
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" '
           f'aria-label="Ferramentas: ' + esc('; '.join(g + ': ' + ', '.join(i) for g, _, i in GRUPOS)) + f'">{estilo()}'
           f'<rect x="1.5" y="1.5" width="{W-3}" height="{H-3}" rx="16" fill="{C["branco"]}" stroke="{C["rosa"]}" stroke-width="3"/>{linhas}</svg>')
    guardar('ferramentas.svg', svg)

# ---------- cartões de projeto ----------
PROJETOS = [
    ('gamecat', 'GameCat', 'Individual', C['rosa'],
     'Catálogo de jogos com reviews, API REST, 2FA e RGPD, coberto por 312 testes automáticos.',
     ['Laravel', 'PHP', 'React', 'MySQL', 'Playwright']),
    ('encomendas', 'API de Encomendas', 'Team leader · 5', C['lilas'],
     'API REST com autenticação JWT e uma pipeline de segurança DevSecOps no GitHub Actions.',
     ['Node.js', 'Express', 'JWT', 'GitHub Actions']),
    ('veterinaria', 'Clínica Veterinária', 'Team leader · 4', C['menta'],
     'Gestão de donos, animais, consultas e estatísticas numa arquitetura de 3 camadas.',
     ['C#', 'Windows Forms', 'SQL Server']),
    ('biblioteca', 'Gestão de Biblioteca', 'Team leader · 4', C['ceu'],
     'App para uma biblioteca municipal: coleção, leitores e empréstimos. Em desenvolvimento.',
     ['Flutter', 'BLoC', 'Supabase']),
    ('yuta', 'Aventura de Yuta', 'Individual', C['lua'],
     'Puzzle por turnos com 100 fases geradas e validadas por BFS. Joga-se no browser.',
     ['JavaScript', 'Canvas', 'HTML', 'CSS']),
    ('dcats', 'Games DCats', 'Académico', C['rosa'],
     'App móvel para descobrir jogos, com a API RAWG, Firebase Auth e Firestore.',
     ['Flutter', 'Dart', 'Firebase', 'Clean Arch.']),
    ('novelo', 'Novelo', 'Individual', C['lilas'],
     'Bichinho virtual: um gatinho para alimentar, dar banho, mimar e vestir, com mini-jogos.',
     ['JavaScript', 'HTML', 'CSS']),
    ('cartucho', 'Cartucho 4 em 1', 'Individual', C['menta'],
     'Quatro jogos de arcada num só site: a solo, competitivo e cooperativo no mesmo teclado.',
     ['JavaScript', 'Canvas', 'HTML', 'CSS']),
]
def cartao(chave, nome, papel, cor, desc, stack):
    W, H = 470, 196
    wp = largura(papel, 15) + 22
    linhas = quebrar(desc, 17, W - 48)
    texto = ''.join(f'<text x="24" y="{92 + i*24}" font-size="17" fill="{C["tinta"]}">{esc(l)}</text>' for i, l in enumerate(linhas))
    chips, x = '', 24
    for s in stack:
        w = largura(s, 14) + 18
        chips += (f'<rect x="{x:.0f}" y="{H-44}" width="{w:.0f}" height="24" rx="7" fill="{cor}"/>'
                  f'<text x="{x+9:.0f}" y="{H-27}" font-size="14" fill="{C["tinta"]}">{esc(s)}</text>')
        x += w + 8
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" '
           f'aria-label="{esc(nome)}: {esc(desc)} Stack: {esc(", ".join(stack))}. {esc(papel)}.">{estilo()}'
           f'<rect x="1.5" y="1.5" width="{W-3}" height="{H-3}" rx="16" fill="{C["branco"]}" stroke="{cor}" stroke-width="3"/>'
           f'<clipPath id="k"><rect x="1.5" y="1.5" width="{W-3}" height="{H-3}" rx="16"/></clipPath><rect clip-path="url(#k)" x="0" y="0" width="{W}" height="12" fill="{cor}"/>'
           f'{estrela(30, 44, 3, C["rosaF"])}'
           f'<text x="44" y="52" font-size="24" font-weight="700" fill="{C["tinta"]}">{esc(nome)}</text>'
           f'<rect x="{W-24-wp:.0f}" y="30" width="{wp:.0f}" height="26" rx="13" fill="{C["lilas2"]}"/>'
           f'<text x="{W-24-wp/2:.0f}" y="48" text-anchor="middle" font-size="15" fill="{C["roxo"]}">{esc(papel)}</text>'
           f'{texto}{chips}</svg>')
    guardar(f'projeto-{chave}.svg', svg)

# ---------- editor de código (recolorir para a paleta da noite) ----------
def recolorir_codigo():
    p = RAIZ / 'assets' / 'code.svg'
    s = p.read_text(encoding='utf-8')
    troca = {'#0f111a': C['noite'], '#161927': C['noite2'], '#3b4261': '#7d6cc0', '#697098': '#b4a6e6',
             '#c792ea': '#f7a8cf', '#82aaff': C['ceu'], '#ffcb6b': C['lua'], '#f07178': '#ffb3c9',
             '#c3e88d': C['menta'], '#bfc7d5': '#ece6ff', '#ff5f57': C['rosaF'], '#febc2e': C['lua'], '#28c840': C['verde']}
    for a, b in troca.items():
        s = re.sub(a, b, s, flags=re.I)
    s = s.replace(' xmlns:c2pa="http://c2pa.org/manifest"', '')
    s = re.sub(r'<c2pa:.*?</c2pa:[^>]+>', '', s, flags=re.S)
    p.write_text(s, encoding='utf-8')
    print('code.svg recolorido')

if __name__ == '__main__':
    cabecalho()
    for f, t, c in [('titulo-sobre.svg', 'Sobre mim', C['rosaF']), ('titulo-ferramentas.svg', 'Ferramentas', C['lilas']),
                    ('titulo-projetos.svg', 'Projetos em destaque', C['menta']), ('titulo-dev.svg', 'Em desenvolvimento', C['lua']),
                    ('titulo-stats.svg', 'Estatísticas', C['ceu']), ('titulo-mundo.svg', 'O meu mundo de contribuições', C['rosa'])]:
        titulo(f, t, c)
    ferramentas()
    for p in PROJETOS:
        cartao(*p)
    recolorir_codigo()
