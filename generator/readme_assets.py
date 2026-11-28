"""Gera as imagens SVG e o README do perfil (PT, EN, ES e FR) com a paleta do mundo animado.

Fontes: Space Mono (títulos, nomes e código) e Plus Jakarta Sans (texto), embutidas em cada SVG.
Uso: python generator/readme_assets.py  (a partir da raiz do repositório)
Precisa de: fonttools e brotli (pip install fonttools brotli) e das fontes em generator/fonte/.
"""
import base64, io, re
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
from fontTools import subset

RAIZ = Path(__file__).resolve().parent.parent
PASTA_FONTES = RAIZ / 'generator' / 'fonte'
# peso no SVG -> ficheiro da fonte (e eixo de peso, se for variável)
#   700 = títulos e nomes (Space Mono Bold), 400 = texto (Plus Jakarta Sans), 401 = código (Space Mono)
FONTES = {700: ('SpaceMono-Bold.ttf', None), 400: ('PlusJakartaSans.ttf', 500), 401: ('SpaceMono-Regular.ttf', None)}
SAIDA = RAIZ / 'assets' / 'readme'
SAIDA.mkdir(parents=True, exist_ok=True)

# Paleta tirada do mundo animado
C = dict(
    ceu='#bfe3ff', ceu2='#e3f2ff', rosa='#f7c6d9', rosa2='#fde6ef', rosaF='#e86fa3',
    menta='#a8e6cb', menta2='#e2f7ec', verde='#6cc79a', lilas='#c9b6f0', lilas2='#efe8fc',
    roxo='#6b55b5', tinta='#3d2f6e', suave='#7a6aa8', lua='#ffe9a8', lua2='#fff6d6',
    branco='#fffafc', noite='#2e2466', noite2='#4b3a8f',
)
CARACTERES = ''.join(chr(c) for c in range(32, 127)) + 'ÀÁÂÃÇÉÊÍÓÔÕÚàáâãçéêíóôõú·–—→«»“”’…•èëîïûùüñ¿¡œÈ'

# ---------- fonte: instâncias regular/negrito, métricas e woff2 embutido ----------
_INST = {}
def instancia(peso):
    if peso not in _INST:
        ficheiro, eixo = FONTES[peso]
        f = TTFont(str(PASTA_FONTES / ficheiro))
        _INST[peso] = instancer.instantiateVariableFont(f, {'wght': eixo}) if eixo else f
    return _INST[peso]

_WOFF = {}
def woff2(peso, texto):
    # fonte só com os caracteres usados em cada imagem, para os SVG ficarem leves
    chave = (peso, texto)
    if chave not in _WOFF:
        f = TTFont(); b = io.BytesIO(); instancia(peso).save(b); b.seek(0); f = TTFont(b)
        o = subset.Options(); o.flavor = 'woff2'; o.layout_features = ['*']
        sb = subset.Subsetter(o); sb.populate(text=texto); sb.subset(f)
        f.flavor = 'woff2'; out = io.BytesIO(); f.save(out)
        _WOFF[chave] = base64.b64encode(out.getvalue()).decode()
    return _WOFF[chave]

METRICAS = {}
for peso in (400, 700):
    f = instancia(peso)
    METRICAS[peso] = (f.getBestCmap(), f['hmtx'], f['head'].unitsPerEm)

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

def estilo(extra=''):
    return '<style>@@FONTE@@text{font-family:P,sans-serif}' + extra + '</style>'

def _fontes(svg):
    import html
    textos = re.findall(r'<text([^>]*)>(.*?)</text>', svg)
    usados = {700: set(), 400: set()}
    for attrs, txt in textos:
        usados[700 if 'font-weight="700"' in attrs else 400].update(html.unescape(txt))
    return ''.join(f"@font-face{{font-family:P;font-weight:{p};src:url(data:font/woff2;base64,{woff2(p, ''.join(sorted(c)))}) format('woff2')}}"
                   for p, c in usados.items() if c)

def esc(t):
    return t.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')

def guardar(nome, svg):
    svg = svg.replace('@@FONTE@@', _fontes(svg))
    (SAIDA / nome).parent.mkdir(parents=True, exist_ok=True)
    (SAIDA / nome).write_text(svg, encoding='utf-8')
    pass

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


# ======================================================================
# Textos em cada língua
# ======================================================================
LINGUAS = ['pt', 'en', 'es', 'fr']
NOME_LINGUA = {'pt': 'PT', 'en': 'EN', 'es': 'ES', 'fr': 'FR'}

T = {
 'pt': dict(
    modos=dict(claro='Claro', escuro='Escuro', daltonico='Daltónico'),
    sub='Junior Software Developer · Porto, Portugal',
    tit=dict(sobre='Sobre mim', ferr='Ferramentas', proj='Projetos em destaque', dev='Em desenvolvimento',
             stats='Estatísticas', mundo='O meu mundo de contribuições'),
    grupos=['Linguagens', 'Frameworks', 'Mobile', 'Dados', 'Qualidade e APIs', 'Processo'],
    testes_bloc='Testes BLoC',
    papeis=dict(ind='Individual', tl='Team leader · {n}', acad='Académico'),
    digitar=['Junior Software Developer', 'PHP · Laravel · C# · TypeScript · React · Flutter',
             'Sempre a criar algo novo', 'À procura de estágio curricular em 2027'],
    sobre=('Sou proativa, gosto de desafios e trabalho bem em equipa. Gosto de criar coisas novas e procuro sempre levar '
           'criatividade e imaginação para o código. Estudo **Desenvolvimento de Software no ISTEC Porto** e aqui guardo os '
           'meus projetos. Mais do que acertar à primeira, quero aprender com os meus erros, ver novas perspetivas e evoluir.'),
    yaml=[('base', 'Porto, Portugal'), ('a_estudar', 'CTeSP Desenvolvimento de Software @ ISTEC Porto (2025 – 2027)'),
          ('a_procurar', 'Estágio curricular de 6 meses (2027) · Developer Júnior'),
          ('línguas', 'Português · Espanhol · Inglês')],
    jogar='Jogar no browser:',
    dev=('Estou a criar o meu próprio **MMORPG 2D em pixel art**, para PC e telemóvel: combate de ação em tempo real '
         'com modo automático, classes de heróis inspiradas em criaturas místicas, pets, equipamento, chefes de região '
         'e, mais à frente, arena e cidade multijogador num servidor próprio. Faço o design do jogo, os sistemas e o código, '
         'e a arte é feita em pixel art. O código é privado porque vai ser um jogo a sério, mas posso mostrá-lo em entrevista.'),
    proj={
     'gamecat': 'Catálogo de jogos com reviews, API REST, 2FA e RGPD, coberto por 312 testes automáticos.',
     'encomendas': 'API REST com autenticação JWT e uma pipeline de segurança DevSecOps no GitHub Actions.',
     'veterinaria': 'Gestão de donos, animais, consultas e estatísticas numa arquitetura de 3 camadas.',
     'biblioteca': 'App para uma biblioteca municipal: coleção, leitores e empréstimos. Em desenvolvimento.',
     'yuta': 'Puzzle por turnos com 100 fases geradas e validadas por BFS. Joga-se no browser.',
     'dcats': 'App móvel para descobrir jogos, com a API RAWG, Firebase Auth e Firestore.',
     'novelo': 'Bichinho virtual: um gatinho para alimentar, dar banho, mimar e vestir, com mini-jogos.',
     'cartucho': 'Quatro jogos de arcada num só site: a solo, competitivo e cooperativo no mesmo teclado.'},
    nomes={'encomendas': 'API de Encomendas', 'veterinaria': 'Clínica Veterinária', 'biblioteca': 'Gestão de Biblioteca'},
    alt_mundo='Uma menina de pijama passeia pelo jardim das minhas contribuições no GitHub',
    alt_stats=('Estatísticas do GitHub', 'Linguagens mais usadas', 'Sequência de contribuições'),
    visitas='VISITAS'),
 'en': dict(
    modos=dict(claro='Light', escuro='Dark', daltonico='Colorblind'),
    sub='Junior Software Developer · Porto, Portugal',
    tit=dict(sobre='About me', ferr='Toolbox', proj='Featured projects', dev='In progress',
             stats='Stats', mundo='My contribution world'),
    grupos=['Languages', 'Frameworks', 'Mobile', 'Data', 'Quality & APIs', 'Process'],
    testes_bloc='BLoC tests',
    papeis=dict(ind='Solo', tl='Team leader · {n}', acad='Academic'),
    digitar=['Junior Software Developer', 'PHP · Laravel · C# · TypeScript · React · Flutter',
             'Always building something new', 'Looking for a curricular internship in 2027'],
    sobre=("I'm proactive, I enjoy challenges and I work well in a team. I love creating new things and always try to bring "
           "creativity and imagination into my code. I study **Software Development at ISTEC Porto** and this is where I keep "
           "my projects. More than getting it right the first time, I want to learn from my mistakes, see new perspectives and grow."),
    yaml=[('based_in', 'Porto, Portugal'), ('studying', 'Software Development (CTeSP) @ ISTEC Porto (2025 – 2027)'),
          ('looking_for', '6-month curricular internship (2027) · Junior Developer'),
          ('languages', 'Portuguese · Spanish · English')],
    jogar='Play in the browser:',
    dev=("I'm building my own **2D pixel art MMORPG** for PC and mobile: real-time action combat with an auto mode, "
         "hero classes inspired by mythical creatures, pets, gear, regional bosses and, later on, an arena and a multiplayer "
         "town on my own server. I do the game design, the systems and the code, and the art is pixel art. The code is private "
         "because it's going to be a real game, but I'm happy to show it in an interview."),
    proj={
     'gamecat': 'Game catalogue with reviews, a REST API, 2FA and GDPR, covered by 312 automated tests.',
     'encomendas': 'REST API with JWT authentication and a DevSecOps security pipeline on GitHub Actions.',
     'veterinaria': 'Manages owners, animals, appointments and statistics in a 3-layer architecture.',
     'biblioteca': 'App for a municipal library: collection, readers and loans. Work in progress.',
     'yuta': 'Turn-based puzzle with 100 levels generated and validated with BFS. Plays in the browser.',
     'dcats': 'Mobile app to discover games, using the RAWG API, Firebase Auth and Firestore.',
     'novelo': 'Virtual pet: a kitten to feed, bathe, cuddle and dress up, with mini-games.',
     'cartucho': 'Four arcade games on one site: solo, versus and co-op on the same keyboard.'},
    nomes={'encomendas': 'Orders API', 'veterinaria': 'Vet Clinic', 'biblioteca': 'Library Manager'},
    alt_mundo='A girl in pyjamas floats through the garden made from my GitHub contributions',
    alt_stats=('GitHub stats', 'Most used languages', 'Contribution streak'),
    visitas='VISITS'),
 'es': dict(
    modos=dict(claro='Claro', escuro='Oscuro', daltonico='Daltónico'),
    sub='Junior Software Developer · Oporto, Portugal',
    tit=dict(sobre='Sobre mí', ferr='Herramientas', proj='Proyectos destacados', dev='En desarrollo',
             stats='Estadísticas', mundo='Mi mundo de contribuciones'),
    grupos=['Lenguajes', 'Frameworks', 'Móvil', 'Datos', 'Calidad y APIs', 'Proceso'],
    testes_bloc='Tests BLoC',
    papeis=dict(ind='Individual', tl='Team leader · {n}', acad='Académico'),
    digitar=['Junior Software Developer', 'PHP · Laravel · C# · TypeScript · React · Flutter',
             'Siempre creando algo nuevo', 'Buscando prácticas curriculares en 2027'],
    sobre=('Soy proactiva, me gustan los retos y trabajo bien en equipo. Me encanta crear cosas nuevas y siempre intento '
           'llevar creatividad e imaginación al código. Estudio **Desarrollo de Software en el ISTEC Porto** y aquí guardo '
           'mis proyectos. Más que acertar a la primera, quiero aprender de mis errores, ver nuevas perspectivas y evolucionar.'),
    yaml=[('ubicación', 'Oporto, Portugal'), ('estudiando', 'Desarrollo de Software (CTeSP) @ ISTEC Porto (2025 – 2027)'),
          ('buscando', 'Prácticas curriculares de 6 meses (2027) · Developer Junior'),
          ('idiomas', 'Portugués · Español · Inglés')],
    jogar='Jugar en el navegador:',
    dev=('Estoy creando mi propio **MMORPG 2D en pixel art**, para PC y móvil: combate de acción en tiempo real con modo '
         'automático, clases de héroes inspiradas en criaturas místicas, mascotas, equipamiento, jefes de región y, más '
         'adelante, arena y ciudad multijugador en un servidor propio. Hago el diseño del juego, los sistemas y el código, '
         'y el arte es pixel art. El código es privado porque será un juego de verdad, pero puedo enseñarlo en una entrevista.'),
    proj={
     'gamecat': 'Catálogo de juegos con reseñas, API REST, 2FA y RGPD, cubierto por 312 tests automáticos.',
     'encomendas': 'API REST con autenticación JWT y un pipeline de seguridad DevSecOps en GitHub Actions.',
     'veterinaria': 'Gestión de dueños, animales, consultas y estadísticas con una arquitectura de 3 capas.',
     'biblioteca': 'App para una biblioteca municipal: colección, lectores y préstamos. En desarrollo.',
     'yuta': 'Puzzle por turnos con 100 niveles generados y validados con BFS. Se juega en el navegador.',
     'dcats': 'App móvil para descubrir juegos, con la API RAWG, Firebase Auth y Firestore.',
     'novelo': 'Mascota virtual: un gatito para alimentar, bañar, mimar y vestir, con minijuegos.',
     'cartucho': 'Cuatro juegos arcade en un solo sitio: solo, competitivo y cooperativo en el mismo teclado.'},
    nomes={'encomendas': 'API de Pedidos', 'veterinaria': 'Clínica Veterinaria', 'biblioteca': 'Gestión de Biblioteca'},
    alt_mundo='Una niña en pijama pasea por el jardín de mis contribuciones en GitHub',
    alt_stats=('Estadísticas de GitHub', 'Lenguajes más usados', 'Racha de contribuciones'),
    visitas='VISITAS'),
 'fr': dict(
    modos=dict(claro='Clair', escuro='Sombre', daltonico='Daltonien'),
    sub='Junior Software Developer · Porto, Portugal',
    tit=dict(sobre='À propos de moi', ferr='Outils', proj='Projets phares', dev='En cours',
             stats='Statistiques', mundo='Mon monde de contributions'),
    grupos=['Langages', 'Frameworks', 'Mobile', 'Données', 'Qualité et APIs', 'Méthodes'],
    testes_bloc='Tests BLoC',
    papeis=dict(ind='Individuel', tl='Cheffe d’équipe · {n}', acad='Académique'),
    digitar=['Junior Software Developer', 'PHP · Laravel · C# · TypeScript · React · Flutter',
             'Toujours en train de créer', 'À la recherche d’un stage en 2027'],
    sobre=("Je suis proactive, j'aime les défis et je travaille bien en équipe. J'adore créer de nouvelles choses et j'essaie "
           "toujours d'apporter de la créativité et de l'imagination à mon code. J'étudie le **Développement Logiciel à l'ISTEC "
           "Porto** et c'est ici que je garde mes projets. Plus que de réussir du premier coup, je veux apprendre de mes erreurs, "
           "découvrir de nouvelles perspectives et progresser."),
    yaml=[('ville', 'Porto, Portugal'), ('études', 'Développement Logiciel (CTeSP) @ ISTEC Porto (2025 – 2027)'),
          ('recherche', 'Stage de 6 mois (2027) · Développeuse Junior'),
          ('langues', 'Portugais · Espagnol · Anglais · Français technique')],
    jogar='Jouer dans le navigateur :',
    dev=("Je crée mon propre **MMORPG 2D en pixel art**, pour PC et mobile : combat d'action en temps réel avec mode "
         "automatique, classes de héros inspirées de créatures mythiques, compagnons, équipement, boss régionaux et, plus "
         "tard, une arène et une ville multijoueur sur mon propre serveur. Je fais le game design, les systèmes et le code, "
         "et les graphismes sont en pixel art. Le code est privé car ce sera un vrai jeu, mais je peux le montrer en entretien."),
    proj={
     'gamecat': 'Catalogue de jeux avec avis, API REST, 2FA et RGPD, couvert par 312 tests automatisés.',
     'encomendas': 'API REST avec authentification JWT et un pipeline de sécurité DevSecOps sur GitHub Actions.',
     'veterinaria': 'Gestion des propriétaires, animaux, consultations et statistiques, en 3 couches.',
     'biblioteca': 'App pour une bibliothèque municipale : collection, lecteurs et prêts. En cours.',
     'yuta': 'Puzzle au tour par tour avec 100 niveaux générés et validés par BFS. Se joue dans le navigateur.',
     'dcats': 'App mobile pour découvrir des jeux, avec l’API RAWG, Firebase Auth et Firestore.',
     'novelo': 'Animal virtuel : un chaton à nourrir, laver, câliner et habiller, avec des mini-jeux.',
     'cartucho': 'Quatre jeux d’arcade sur un seul site : solo, en duel et en coopération sur le même clavier.'},
    nomes={'encomendas': 'API de Commandes', 'veterinaria': 'Clinique Vétérinaire', 'biblioteca': 'Gestion de Bibliothèque'},
    alt_mundo='Une fille en pyjama se promène dans le jardin de mes contributions GitHub',
    alt_stats=('Statistiques GitHub', 'Langages les plus utilisés', 'Série de contributions'),
    visitas='VISITES'),
}

# Dados fixos dos projetos: chave, nome, papel, cor, stack, repositório, link para jogar
PROJETOS = [
    ('gamecat', 'GameCat', ('ind',), C['rosa'], ['Laravel', 'PHP', 'React', 'MySQL', 'Playwright'], 'GameCat', None),
    ('encomendas', None, ('tl', 5), C['lilas'], ['Node.js', 'Express', 'JWT', 'GitHub Actions'], 'API-Encomendas-Grupo-Indian-Lab', None),
    ('veterinaria', None, ('tl', 4), C['menta'], ['C#', 'Windows Forms', 'SQL Server'], 'clinica-veterinaria-csharp', None),
    ('biblioteca', None, ('tl', 4), C['ceu'], ['Flutter', 'BLoC', 'Supabase'], 'Software_de_Gest-o_de_Biblioteca', None),
    ('yuta', 'Aventura de Yuta', ('ind',), C['lua'], ['JavaScript', 'Canvas', 'HTML', 'CSS'], 'Aventura_de_Yuta', 'Aventura_de_Yuta'),
    ('dcats', 'Games DCats', ('acad',), C['rosa'], ['Flutter', 'Dart', 'Firebase', 'Clean Arch.'], 'Projeto_PAM', None),
    ('novelo', 'Novelo', ('ind',), C['lilas'], ['JavaScript', 'HTML', 'CSS'], 'Projeto_Novelo', 'Projeto_Novelo'),
    ('cartucho', 'Cartucho 4 em 1', ('ind',), C['menta'], ['JavaScript', 'Canvas', 'HTML', 'CSS'], 'Projeto_Cartucho', 'Projeto_Cartucho'),
]
GRUPOS = [
    (C['rosa'], ['PHP', 'C#', 'JavaScript', 'TypeScript', 'Dart', 'HTML', 'CSS', 'SQL']),
    (C['lilas'], ['Laravel', 'React', 'Node.js', 'Express', 'Inertia', 'Bootstrap']),
    (C['menta'], ['Flutter', 'BLoC / Cubit', 'Clean Architecture']),
    (C['ceu'], ['MySQL', 'SQL Server', 'Supabase', 'Firebase']),
    (C['lua'], ['PHPUnit', 'Playwright', '{testes_bloc}', 'Postman', 'Insomnia']),
    (C['rosa2'], ['Git', 'GitHub Actions', 'Scrum', 'UML', 'Figma']),
]

def nome_proj(l, chave, nome):
    return nome or T[l]['nomes'][chave]

def papel(l, p):
    return T[l]['papeis'][p[0]].format(n=p[1] if len(p) > 1 else '')


# ======================================================================
# Modos de cor: claro, escuro (paleta da noite) e daltónico (Okabe-Ito)
# ======================================================================
MODOS = ['claro', 'escuro', 'daltonico']
ORDEM = [C['rosa'], C['lilas'], C['menta'], C['ceu'], C['lua'], C['rosa2']]   # índice de cor usado em projetos e grupos
P = {
 'claro': dict(fundo=C['branco'], tinta=C['tinta'], suave=C['suave'], roxo=C['roxo'], destaque=C['rosaF'],
               pill=C['lilas2'], pilltxt=C['roxo'], chiptxt=C['tinta'], sombra=C['tinta'],
               chips=ORDEM, bordas=ORDEM, coracao=C['rosaF'], estrela=C['rosaF'], ferrborda=C['rosa'],
               ceu=(C['ceu'], C['rosa2']), nome=C['tinta'], nomesombra=C['rosa'], sub=C['roxo'],
               colinas=(C['menta'], C['verde']), nuvens=('#ffffff', C['rosa2']), brilhos=(C['lua'], '#ffffff', C['rosaF']),
               flores=(C['rosa'], '#ffffff', C['lilas']), digitar='E86FA3',
               stats=dict(bg='fffafc', title='e86fa3', text='3d2f6e', icon='6b55b5', ring='c9b6f0', fire='E86FA3', dates='7A6AA8', stroke='F7C6D9'),
               badge=('C9B6F0', 'F7C6D9', '3D2F6E'), visitas='c9b6f0', mundo='mundo-dia.svg'),
 'escuro': dict(fundo=C['noite'], tinta='#f3eeff', suave='#c9b6f0', roxo='#c9b6f0', destaque='#ffb3c9',
               pill=C['noite2'], pilltxt='#f3eeff', chiptxt=C['noite'], sombra='#000000',
               chips=ORDEM, bordas=ORDEM, coracao='#ffb3c9', estrela=C['lua'], ferrborda=C['lilas'],
               ceu=(C['noite'], C['noite2']), nome='#f3eeff', nomesombra=C['rosaF'], sub=C['lilas'],
               colinas=('#5b5aa8', '#43478f'), nuvens=('#7d6cc0', '#9a7fd0'), brilhos=(C['lua'], '#ffffff', C['rosa']),
               flores=(C['rosa'], C['lua'], C['lilas']), digitar='F7A8CF',
               stats=dict(bg='2e2466', title='ffb3c9', text='f3eeff', icon='c9b6f0', ring='c9b6f0', fire='FFB3C9', dates='C9B6F0', stroke='4B3A8F'),
               badge=('C9B6F0', '4B3A8F', 'FFFFFF'), visitas='4b3a8f', mundo='mundo-noite.svg'),
 'daltonico': dict(fundo='#ffffff', tinta='#1a1a2e', suave='#3b3b5c', roxo='#004f7c', destaque='#d55e00',
               pill='#dbe9f6', pilltxt='#004f7c', chiptxt='#1a1a2e', sombra='#1a1a2e',
               chips=['#f5d08a', '#b9d9f0', '#9fd3c0', '#e8c3d8', '#f2ea8c', '#d9d9d9'],
               bordas=['#e69f00', '#0072b2', '#009e73', '#cc79a7', '#56b4e9', '#5a5a75'],
               coracao='#d55e00', estrela='#0072b2', ferrborda='#0072b2',
               ceu=('#cfe5f7', '#ffffff'), nome='#1a1a2e', nomesombra='#e69f00', sub='#004f7c',
               colinas=('#9fd3c0', '#009e73'), nuvens=('#ffffff', '#eef4fa'), brilhos=('#e69f00', '#0072b2', '#d55e00'),
               flores=('#f5d08a', '#ffffff', '#b9d9f0'), digitar='0072B2',
               stats=dict(bg='ffffff', title='0072b2', text='1a1a2e', icon='e69f00', ring='0072B2', fire='E69F00', dates='3B3B5C', stroke='B9D9F0'),
               badge=('0072B2', 'E69F00', 'FFFFFF'), visitas='0072b2', mundo='mundo.svg'),
}
cor_i = lambda cor: ORDEM.index(cor)

# ======================================================================
# Imagens (uma versão por língua e por modo)
# ======================================================================
def cabecalho(l, m):
    p = P[m]
    W, H = 960, 230
    nome, sub = 'Daniane Souza', T[l]['sub']
    wn = largura(nome, 64, 700)
    n1, n2 = p['nuvens']; b1, b2, b3 = p['brilhos']; f1, f2, f3 = p['flores']
    nuvens = ''.join(f'<g class="nv" style="animation-duration:{d}s;animation-delay:{a}s">{nuvem(x, y, s, c)}</g>'
                     for x, y, s, c, d, a in [(40, 30, 7, n1, 38, 0), (690, 18, 6, n2, 46, -14),
                                               (420, 150, 5, n1, 52, -30), (820, 120, 5, n2, 40, -8)])
    brilhos = ''.join(f'<g class="br" style="animation-delay:{a}s">{estrela(x, y, 3, c)}</g>'
                      for x, y, c, a in [(150,120,b1,0),(250,40,b2,.6),(330,175,b3,1.2),(610,45,b1,.3),
                                         (700,180,b2,1.5),(860,70,b3,.9),(540,190,b1,2.1),(90,190,b2,1.8)])
    lua = (f'<circle cx="905" cy="48" r="20" fill="{C["lua"]}"/><circle cx="915" cy="42" r="18" fill="{p["ceu"][0]}"/>' if m == 'escuro' else '')
    c1, c2 = p['colinas']
    colinas = (f'<path d="M0 205 Q120 180 240 200 T480 198 T720 196 T960 200 V{H} H0Z" fill="{c1}"/>'
               f'<path d="M0 215 Q160 200 320 214 T640 212 T960 214 V{H} H0Z" fill="{c2}"/>')
    flores = ''.join(flor(x, 214, 3, c, C['lua'] if m != 'daltonico' else '#e69f00') for x, c in
                     [(60,f1),(140,f2),(300,f3),(470,f1),(610,f2),(760,f3),(900,f1)])
    css = ('.nv{animation:nv linear infinite}@keyframes nv{0%{transform:translateX(-60px)}50%{transform:translateX(60px)}100%{transform:translateX(-60px)}}'
           '.br{animation:br 2.4s steps(2) infinite}@keyframes br{0%,100%{opacity:1}50%{opacity:.15}}'
           '.cor{animation:cor 1.6s ease-in-out infinite;transform-box:fill-box;transform-origin:center}'
           '@keyframes cor{0%,100%{transform:scale(1)}50%{transform:scale(1.18)}}'
           '@media (prefers-reduced-motion:reduce){.nv,.br,.cor{animation:none}}')
    x0 = (W - wn) / 2
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{nome}, {esc(sub)}">'
           f'{estilo(css)}<defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{p["ceu"][0]}"/>'
           f'<stop offset="1" stop-color="{p["ceu"][1]}"/></linearGradient><clipPath id="r"><rect width="{W}" height="{H}" rx="18"/></clipPath></defs>'
           f'<g clip-path="url(#r)"><rect width="{W}" height="{H}" fill="url(#g)"/>{lua}{nuvens}{brilhos}{colinas}{flores}</g>'
           f'<text x="{W/2+4}" y="112" text-anchor="middle" font-size="64" font-weight="700" fill="{p["nomesombra"]}">{nome}</text>'
           f'<text x="{W/2}" y="108" text-anchor="middle" font-size="64" font-weight="700" fill="{p["nome"]}">{nome}</text>'
           f'<g class="cor">{coracao(x0 + wn + 14, 62, 4, p["coracao"])}</g>'
           f'<text x="{W/2}" y="150" text-anchor="middle" font-size="24" fill="{p["sub"]}">{esc(sub)}</text></svg>')
    guardar(f'{m}/{l}/cabecalho.svg', svg)

COR_TIT = dict(sobre=0, ferr=1, proj=2, dev=4, stats=3, mundo=5)
def titulo(l, m, chave):
    p = P[m]
    W, H = 960, 58
    texto, cor = T[l]['tit'][chave], p['bordas'][COR_TIT[chave]]
    pw = largura(texto, 28, 700) + 86
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{esc(texto)}">{estilo()}'
           f'<rect x="2" y="8" width="{pw:.0f}" height="44" rx="14" fill="{p["sombra"]}" opacity=".18"/>'
           f'<rect x="0" y="4" width="{pw:.0f}" height="44" rx="14" fill="{p["fundo"]}" stroke="{cor}" stroke-width="3"/>'
           f'{coracao(16, 14, 4, p["coracao"])}'
           f'<text x="58" y="36" font-size="28" font-weight="700" fill="{p["tinta"]}">{esc(texto)}</text>'
           + ''.join(f'<rect x="{x}" y="24" width="8" height="4" fill="{cor}"/>' for x in range(int(pw + 18), W, 16))
           + '</svg>')
    guardar(f'{m}/{l}/titulo-{chave}.svg', svg)

def ferramentas(l, m):
    p = P[m]
    W, LH = 960, 50
    H = 20 + LH * len(GRUPOS)
    linhas, desc = '', []
    x0 = 20 + max(largura(g, 17, 700) for g in T[l]['grupos']) + 26
    for i, ((cor, itens), grupo) in enumerate(zip(GRUPOS, T[l]['grupos'])):
        cor = p['chips'][cor_i(cor)]
        itens = [it.format(testes_bloc=T[l]['testes_bloc']) for it in itens]
        desc.append(grupo + ': ' + ', '.join(itens))
        y = 14 + i * LH
        linhas += f'<text x="20" y="{y+25}" font-size="17" font-weight="700" fill="{p["suave"]}">{esc(grupo)}</text>'
        x = x0
        for it in itens:
            w = largura(it, 17) + 26
            linhas += (f'<rect x="{x}" y="{y+4}" width="{w:.0f}" height="30" rx="8" fill="{cor}"/>'
                       f'<rect x="{x}" y="{y+30}" width="{w:.0f}" height="4" rx="2" fill="#000000" opacity=".12"/>'
                       f'<text x="{x+13}" y="{y+25}" font-size="17" fill="{p["chiptxt"]}">{esc(it)}</text>')
            x += w + 10
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" '
           f'aria-label="{esc("; ".join(desc))}">{estilo()}'
           f'<rect x="1.5" y="1.5" width="{W-3}" height="{H-3}" rx="16" fill="{p["fundo"]}" stroke="{p["ferrborda"]}" stroke-width="3"/>{linhas}</svg>')
    guardar(f'{m}/{l}/ferramentas.svg', svg)
    return '; '.join(desc)

def cartao(l, m, chave, nome, pp, cor, stack):
    p = P[m]
    W, H = 470, 196
    borda, chip = p['bordas'][cor_i(cor)], p['chips'][cor_i(cor)]
    nome, pap, desc = nome_proj(l, chave, nome), papel(l, pp), T[l]['proj'][chave]
    wp = largura(pap, 15) + 22
    tt = 24
    while 44 + largura(nome, tt, 700) + 12 > W - 24 - wp and tt > 16:
        tt -= 1
    linhas = quebrar(desc, 17, W - 48)
    assert len(linhas) <= 2, f'{l}/{chave}: descrição longa demais'
    texto = ''.join(f'<text x="24" y="{92 + i*24}" font-size="17" fill="{p["tinta"]}">{esc(t)}</text>' for i, t in enumerate(linhas))
    chips, x = '', 24
    for s in stack:
        w = largura(s, 14) + 18
        chips += (f'<rect x="{x:.0f}" y="{H-44}" width="{w:.0f}" height="24" rx="7" fill="{chip}"/>'
                  f'<text x="{x+9:.0f}" y="{H-27}" font-size="14" fill="{p["chiptxt"]}">{esc(s)}</text>')
        x += w + 8
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" '
           f'aria-label="{esc(nome)}: {esc(desc)} Stack: {esc(", ".join(stack))}. {esc(pap)}.">{estilo()}'
           f'<rect x="1.5" y="1.5" width="{W-3}" height="{H-3}" rx="16" fill="{p["fundo"]}" stroke="{borda}" stroke-width="3"/>'
           f'<clipPath id="k"><rect x="1.5" y="1.5" width="{W-3}" height="{H-3}" rx="16"/></clipPath><rect clip-path="url(#k)" x="0" y="0" width="{W}" height="12" fill="{borda}"/>'
           f'{estrela(30, 44, 3, p["estrela"])}'
           f'<text x="44" y="52" font-size="{tt}" font-weight="700" fill="{p["tinta"]}">{esc(nome)}</text>'
           f'<rect x="{W-24-wp:.0f}" y="30" width="{wp:.0f}" height="26" rx="13" fill="{p["pill"]}"/>'
           f'<text x="{W-24-wp/2:.0f}" y="48" text-anchor="middle" font-size="15" fill="{p["pilltxt"]}">{esc(pap)}</text>'
           f'{texto}{chips}</svg>')
    guardar(f'{m}/{l}/projeto-{chave}.svg', svg)
    return nome, desc

# ---------- bandeiras e ícones em pixel ----------
def bandeira(l, x, y):
    W, H = 24, 16
    r = lambda a, b, w, h, c: f'<rect x="{x+a}" y="{y+b}" width="{w}" height="{h}" fill="{c}"/>'
    if l == 'pt':
        s = r(0, 0, 10, H, '#046a38') + r(10, 0, 14, H, '#da291c')
        s += r(8, 5, 4, 6, '#ffe100') + r(7, 6, 6, 4, '#ffe100') + r(9, 6, 2, 4, '#da291c') + r(9, 7, 2, 2, '#ffffff')
    elif l == 'es':
        s = r(0, 0, W, 4, '#aa151b') + r(0, 4, W, 8, '#f1bf00') + r(0, 12, W, 4, '#aa151b') + r(5, 6, 3, 4, '#aa151b')
    elif l == 'fr':
        s = r(0, 0, 8, H, '#002395') + r(8, 0, 8, H, '#ffffff') + r(16, 0, 8, H, '#ed2939')
    else:  # en: Union Jack em pixel
        s = r(0, 0, W, H, '#012169')
        for i in range(12):   # diagonais
            for (a, b) in ((2*i, i + 2), (W - 2 - 2*i, i + 2)):
                if 0 <= b < H:
                    s += r(a, b - 2, 2, 3, '#ffffff') + r(a, b - 1, 2, 1, '#c8102e')
        s += r(0, 5, W, 6, '#ffffff') + r(9, 0, 6, H, '#ffffff') + r(0, 6, W, 4, '#c8102e') + r(10, 0, 4, H, '#c8102e')
    return (f'<g shape-rendering="crispEdges">{s}</g>'
            f'<rect x="{x-.5}" y="{y-.5}" width="{W+1}" height="{H+1}" fill="none" stroke="#3d2f6e" stroke-opacity=".35"/>')

def icone(m, x, y, cor):
    px = lambda pad: ''.join(f'<rect x="{x+i*2}" y="{y+j*2}" width="2" height="2" fill="{c}"/>'
                             for j, lin in enumerate(pad) for i, ch in enumerate(lin)
                             for c in [{'#': cor, 'o': '#ffffff', '*': '#e69f00'}.get(ch)] if c)
    if m == 'claro':
        return px(['...#....', '.#...#..', '...##...', '#.####.#', '..####..', '...##...', '.#...#..', '...#....'])
    if m == 'escuro':
        return px(['..###...', '.##.....', '##......', '##......', '##......', '.##...#.', '..#####.', '........'])
    return px(['........', '..####..', '.#oooo#.', '#oo**oo#', '#oo**oo#', '.#oooo#.', '..####..', '........'])

def botao_lingua(l, ativo):
    W, H = 86, 40
    fundo, borda, cor = (C['rosaF'], C['rosaF'], '#ffffff') if ativo else (C['branco'], C['lilas'], C['tinta'])
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{NOME_LINGUA[l]}">{estilo()}'
           f'<rect x="2" y="6" width="{W-4}" height="{H-8}" rx="10" fill="{C["tinta"]}" opacity=".2"/>'
           f'<rect x="1.5" y="1.5" width="{W-3}" height="{H-6}" rx="10" fill="{fundo}" stroke="{borda}" stroke-width="3"/>'
           f'{bandeira(l, 12, 9)}'
           f'<text x="62" y="26" text-anchor="middle" font-size="18" font-weight="700" fill="{cor}">{NOME_LINGUA[l]}</text></svg>')
    guardar(f'botoes/lingua-{l}{"-ativo" if ativo else ""}.svg', svg)

def botao_modo(l, m, ativo):
    rot = T[l]['modos'][m]
    W, H = int(largura(rot, 17, 700) + 52), 40
    fundo, borda, cor = (C['rosaF'], C['rosaF'], '#ffffff') if ativo else (C['branco'], C['lilas'], C['tinta'])
    icor = '#ffffff' if ativo else {'claro': '#e8a400', 'escuro': C['roxo'], 'daltonico': '#0072b2'}[m]
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{esc(rot)}">{estilo()}'
           f'<rect x="2" y="6" width="{W-4}" height="{H-8}" rx="10" fill="{C["tinta"]}" opacity=".2"/>'
           f'<rect x="1.5" y="1.5" width="{W-3}" height="{H-6}" rx="10" fill="{fundo}" stroke="{borda}" stroke-width="3"/>'
           f'<g shape-rendering="crispEdges">{icone(m, 12, 9, icor)}</g>'
           f'<text x="36" y="25" font-size="17" font-weight="700" fill="{cor}">{esc(rot)}</text></svg>')
    guardar(f'botoes/modo-{m}-{l}{"-ativo" if ativo else ""}.svg', svg)

# ---------- editor de código animado (daniane.ts), por língua e modo ----------
CODIGO_TXT = {
    'pt': ('testar, aprender, melhorar', 'Estágio curricular 2027', 'algo novo', '// a compilar...'),
    'en': ('test, learn, improve', 'Curricular internship 2027', 'something new', '// compiling...'),
    'es': ('probar, aprender, mejorar', 'Prácticas curriculares 2027', 'algo nuevo', '// compilando...'),
    'fr': ('tester, apprendre, progresser', 'Stage curriculaire 2027', 'du nouveau', '// compilation...'),
}
CODIGO_COR = {
    'escuro': dict(bg=C['noite'], barra=C['noite2'], borda=None, ln='#7d6cc0', k='#f7a8cf', v=C['ceu'], t=C['lua'], f='#ffb3c9',
                   s=C['menta'], p='#ece6ff', m=C['ceu'], c='#b4a6e6', pontos=(C['rosaF'], C['lua'], C['verde'])),
    'claro': dict(bg=C['branco'], barra=C['lilas2'], borda=C['lilas'], ln='#b4a6e6', k='#c2407c', v='#3d6fd1', t='#b7791f', f='#c03a6b',
                  s='#2f8f5b', p=C['tinta'], m='#3d6fd1', c='#7a6aa8', pontos=(C['rosaF'], '#e8b400', C['verde'])),
    'daltonico': dict(bg='#ffffff', barra='#e8eef5', borda='#0072b2', ln='#8a8aa0', k='#0072b2', v='#004f7c', t='#b35c00', f='#a0447a',
                      s='#007a5a', p='#1a1a2e', m='#004f7c', c='#5a5a75', pontos=('#d55e00', '#e69f00', '#009e73')),
}
def codigo(l, m):
    import html as _h
    mind, procura, build, coment = CODIGO_TXT[l]
    q = lambda x: f'"{x}"'
    L = [
     [("const ", "k"), ("daniane", "v"), (": ", "p"), ("Developer", "t"), (" = {", "p")],
     [("  role", "f"), (": ", "p"), (q("Junior Software Developer"), "s"), (",", "p")],
     [("  base", "f"), (": ", "p"), (q("Porto, Portugal"), "s"), (",", "p")],
     [("  stack", "f"), (": [", "p")] + sum([[(q(x), "s"), (", ", "p")] for x in ["PHP", "Laravel", "C#", "TypeScript", "React"]], []) + [(q("Flutter"), "s"), ("],", "p")],
     [("  data", "f"), (": [", "p")] + sum([[(q(x), "s"), (", ", "p")] for x in ["MySQL", "SQL Server", "Supabase"]], []) + [(q("Firebase"), "s"), ("],", "p")],
     [("  apis", "f"), (": [", "p"), (q("Postman"), "s"), (", ", "p"), (q("Insomnia"), "s"), (", ", "p"), (q("Node.js"), "s"), ("],", "p")],
     [("  mindset", "f"), (": ", "p"), (q(mind), "s"), (",", "p")],
     [("  lookingFor", "f"), (": ", "p"), (q(procura), "s"), (",", "p")],
     [("};", "p")],
     [],
     [("daniane", "v"), (".", "p"), ("build", "m"), ("(", "p"), (q(build), "s"), (");", "p"), ("  " + coment, "c")],
    ]
    cor = CODIGO_COR[m]
    CH, LH, X0, Y0, CICLO, CPS, W = 8.4, 24, 64, 78, 16.0, 38, 720
    H = Y0 + LH * len(L) + 30
    css, corpo, t = [], [], 0.4
    for i, linha in enumerate(L):
        y = Y0 + i * LH
        n = sum(len(s) for s, _ in linha)
        corpo.append(f'<text class="ln" x="40" y="{y}" text-anchor="end">{i+1}</text>')
        if not n:
            continue
        dur = n / CPS
        a, b = t / CICLO * 100, (t + dur) / CICLO * 100
        css.append(f"@keyframes l{i}{{0%,{a:.2f}%{{width:0}}{b:.2f}%,94%{{width:{n*CH+2:.0f}px}}97%,100%{{width:0}}}}"
                   f"#r{i}{{animation:l{i} {CICLO}s steps({n}) infinite}}")
        spans = ''.join(f'<tspan class="{c}">{_h.escape(s)}</tspan>' for s, c in linha)
        corpo.append(f'<clipPath id="c{i}"><rect id="r{i}" x="{X0}" y="{y-17}" height="{LH}" width="0"/></clipPath>'
                     f'<text x="{X0}" y="{y}" clip-path="url(#c{i})" xml:space="preserve">{spans}</text>')
        t += dur + 0.25
    ult = len(L) - 1
    borda = f' stroke="{cor["borda"]}" stroke-width="2"' if cor['borda'] else ''
    p1, p2, p3 = cor['pontos']
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="daniane.ts">'
           '<style>@@CODIGO@@text{font:14px M,ui-monospace,Consolas,Menlo,monospace}'
           + ''.join(f'.{k}{{fill:{cor[k]}}}' for k in ['ln', 'k', 'v', 't', 'f', 's', 'p', 'm', 'c'])
           + ''.join(css)
           + f'@keyframes blink{{0%,49%{{opacity:1}}50%,100%{{opacity:0}}}}.cur{{animation:blink 1s step-end infinite;fill:{cor["m"]}}}'
           '@media (prefers-reduced-motion:reduce){*{animation:none!important}}</style>'
           f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="12" fill="{cor["bg"]}"{borda}/>'
           f'<path d="M1 13a12 12 0 0 1 12-12h{W-26}a12 12 0 0 1 12 12v27H1z" fill="{cor["barra"]}"/>'
           f'<circle cx="22" cy="20" r="6" fill="{p1}"/><circle cx="42" cy="20" r="6" fill="{p2}"/><circle cx="62" cy="20" r="6" fill="{p3}"/>'
           f'<text x="{W/2}" y="25" text-anchor="middle" fill="{cor["c"]}" style="font-size:13px">daniane.ts</text>'
           + ''.join(corpo)
           + f'<rect class="cur" x="{X0 + sum(len(s) for s, _ in L[ult]) * CH + 4:.1f}" y="{Y0 + ult * LH - 15}" width="8" height="18"/></svg>')
    chars = ''.join(sorted(set(_h.unescape(re.sub(r'<[^>]+>', '', ''.join(re.findall(r'<text[^>]*>.*?</text>', svg)))))))
    svg = svg.replace('@@CODIGO@@', f"@font-face{{font-family:M;src:url(data:font/woff2;base64,{woff2(401, chars)}) format('woff2')}}")
    destino = SAIDA / m / l / 'codigo.svg'
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text(svg, encoding='utf-8')

# ======================================================================
# READMEs: uma página por língua e modo ("auto" segue o tema do GitHub)
# ======================================================================
from urllib.parse import quote
PERFIL = 'https://github.com/DanianeSouza'
BLOB = f'{PERFIL}/DanianeSouza/blob/main'

def caminho(l, m):
    if m == 'auto':
        return 'README.md' if l == 'pt' else f'i18n/README.{l}.md'
    return f'i18n/README.{l}.{m}.md'

def url(l, m):
    return PERFIL if (l, m) == ('pt', 'auto') else f'{BLOB}/{caminho(l, m)}'

def imagem(pre, nome, m, alt, extra=''):
    """<img> de um ficheiro em assets/readme/<modo>/...; no modo auto usa <picture> para seguir o tema do GitHub."""
    a = f'{pre}assets/readme'
    if m != 'auto':
        return f'<img src="{a}/{m}/{nome}" alt="{alt}"{extra}>'
    return (f'<picture><source media="(prefers-color-scheme: dark)" srcset="{a}/escuro/{nome}">'
            f'<img src="{a}/claro/{nome}" alt="{alt}"{extra}></picture>')

def externa(m, fazer, alt, extra=''):
    """Imagem externa (estatísticas, crachás) com as cores do modo."""
    if m != 'auto':
        return f'<img src="{fazer(P[m])}" alt="{alt}"{extra}>'
    return (f'<picture><source media="(prefers-color-scheme: dark)" srcset="{fazer(P["escuro"])}">'
            f'<img src="{fazer(P["claro"])}" alt="{alt}"{extra}></picture>')

MENU = {
    'pt': ('Português', 'Projetos, ferramentas e quem sou'),
    'en': ('English', 'Projects, toolbox and who I am'),
    'es': ('Español', 'Proyectos, herramientas y quién soy'),
    'fr': ('Français', 'Projets, outils et qui je suis'),
}
STATS_LOCALE = {'pt': ('pt-pt', 'pt'), 'en': ('en', 'en'), 'es': ('es', 'es'), 'fr': ('fr', 'fr')}

def linha_menu(l, m):
    """Linha do menu de línguas, como num ecrã de seleção de um jogo em pixel art."""
    p = P[m]
    W, H = 900, 64
    nome, frase = MENU[l]
    cor = p['bordas'][LINGUAS.index(l)]
    band = bandeira(l, 0, 0).replace('<g shape-rendering', '<g transform="translate(22 16) scale(2)" shape-rendering', 1)
    band = band.replace('<rect x="-0.5" y="-0.5"', '<rect transform="translate(22 16) scale(2)" x="-0.5" y="-0.5"')
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{esc(nome)}: {esc(frase)}">{estilo()}'
           f'<rect x="3" y="7" width="{W-4}" height="{H-8}" rx="12" fill="{p["sombra"]}" opacity=".18"/>'
           f'<rect x="1.5" y="1.5" width="{W-5}" height="{H-7}" rx="12" fill="{p["fundo"]}" stroke="{cor}" stroke-width="3"/>'
           f'<rect x="1.5" y="1.5" width="10" height="{H-7}" rx="5" fill="{cor}"/>'
           f'{band}'
           f'<text x="88" y="38" font-size="26" font-weight="700" fill="{p["tinta"]}">{esc(nome)}</text>'
           f'<text x="{88 + largura(nome, 26, 700) + 20:.0f}" y="37" font-size="17" fill="{p["suave"]}">{esc(frase)}</text>'
           + '</svg>')
    guardar(f'{m}/menu-{l}.svg', svg)

def corpo(l, desc_ferr, cartoes):
    """Tudo o que muda com a língua."""
    t, m, pre = T[l], 'auto', ''
    loc_stats, loc_streak = STATS_LOCALE[l]
    dig = lambda p: ('https://readme-typing-svg.demolab.com?font=Plus+Jakarta+Sans&weight=600&size=24&duration=3500&pause=900'
                     f'&color={p["digitar"]}&center=true&vCenter=true&width=680&lines='
                     + ';'.join(quote(s, safe='').replace('%20', '+') for s in t['digitar']))
    visitas = lambda p: f'https://komarev.com/ghpvc/?username=DanianeSouza&color={p["visitas"]}&style=for-the-badge&label={quote(t["visitas"])}'
    st = lambda p: p['stats']
    stats = lambda p: (f'https://github-readme-stats.vercel.app/api?username=DanianeSouza&show_icons=true&hide_border=true&border_radius=16'
                       f'&bg_color={st(p)["bg"]}&title_color={st(p)["title"]}&text_color={st(p)["text"]}&icon_color={st(p)["icon"]}'
                       f'&ring_color={st(p)["ring"]}&locale={loc_stats}')
    langs = lambda p: (f'https://github-readme-stats.vercel.app/api/top-langs/?username=DanianeSouza&layout=compact&hide_border=true'
                       f'&border_radius=16&bg_color={st(p)["bg"]}&title_color={st(p)["title"]}&text_color={st(p)["text"]}&locale={loc_stats}')
    streak = lambda p: (f'https://streak-stats.demolab.com?user=DanianeSouza&hide_border=true&border_radius=16&background={st(p)["bg"].upper()}'
                        f'&ring={st(p)["ring"]}&fire={st(p)["fire"]}&currStreakLabel={st(p)["fire"]}&sideLabels={st(p)["icon"].upper()}'
                        f'&currStreakNum={st(p)["text"].upper()}&sideNums={st(p)["text"].upper()}&dates={st(p)["dates"]}&stroke={st(p)["stroke"]}&locale={loc_streak}')
    negrito = lambda x: re.sub(r'[*][*](.+?)[*][*]', r'<b>\1</b>', x)
    yaml_w = max(len(k) for k, _ in t['yaml']) + 2
    yaml = '\n'.join(f'{(k + ":").ljust(yaml_w + 1)}{v}' for k, v in t['yaml'])
    tit = lambda k: imagem(pre, f'{l}/titulo-{k}.svg', m, t['tit'][k], ' width="100%"')
    cards = '\n'.join(f'  <a href="{PERFIL}/{repo}">{imagem(pre, f"{l}/projeto-{chave}.svg", m, esc(nome) + ": " + esc(desc), " width=\"49%\"")}</a>'
                      for (chave, _, _, _, _, repo, _), (nome, desc) in zip(PROJETOS, cartoes))
    jogos = ' ·\n'.join(f'  <a href="https://danianesouza.github.io/{jogo}/">{nome}</a>'
                        for (chave, _, _, _, _, _, jogo), (nome, _) in zip(PROJETOS, cartoes) if jogo)
    s1, s2, s3 = t['alt_stats']
    return f'''<p align="center">
  {externa(m, dig, ". ".join(t["digitar"]) + ".")}
</p>

<p align="center">
  {imagem(pre, f"{l}/codigo.svg", m, "daniane.ts", ' width="720"')}
</p>

{tit("sobre")}

{negrito(t["sobre"])}

```yaml
{yaml}
```

{tit("ferr")}

<p align="center">
  {imagem(pre, f"{l}/ferramentas.svg", m, esc(desc_ferr), ' width="100%"')}
</p>

{tit("proj")}

<p align="center">
{cards}
</p>

<p align="center">
  <b>{t["jogar"]}</b>
{jogos}
</p>

{tit("dev")}

{negrito(t["dev"])}

{tit("stats")}

<p align="center">
  {externa(m, stats, s1, ' height="165"')}
  {externa(m, langs, s2, ' height="165"')}
</p>
<p align="center">
  {externa(m, streak, s3)}
  {externa(m, visitas, t["visitas"])}
</p>
'''

def readme(corpos):
    t, m, pre = T['pt'], 'auto', ''
    linkedin = lambda p: (f'https://img.shields.io/badge/LinkedIn-Daniane_Souza-{p["badge"][0]}?style=for-the-badge&logo=linkedin'
                          f'&logoColor={p["badge"][2]}&labelColor={p["badge"][1]}')
    menu = '\n\n'.join(f'''<details>
<summary>{imagem(pre, f"menu-{x}.svg", m, MENU[x][0] + ": " + MENU[x][1], ' width="94%"')}</summary>

{corpos[x]}
</details>''' for x in LINGUAS)
    return f'''<!-- Gerado por generator/readme_assets.py: edita os textos lá e corre o script (não edites este ficheiro à mão).
     Cada língua é uma secção que abre no próprio perfil; as cores seguem o tema claro ou escuro do GitHub. -->
<p align="center">
  {imagem(pre, "pt/cabecalho.svg", m, "Daniane Souza, Junior Software Developer, Porto", ' width="100%"')}
</p>

<p align="center">
  <img src="https://raw.githubusercontent.com/DanianeSouza/DanianeSouza/output/mundo.svg" alt="Daniane Souza: pixel art world built from my GitHub contributions" width="100%">
</p>

<p align="center">
  <a href="https://www.linkedin.com/in/daniane-souza-951142231/">{externa(m, linkedin, "LinkedIn")}</a>
</p>

{menu}
'''

if __name__ == '__main__':
    MODOS = ['claro', 'escuro']          # o README usa estes dois, conforme o tema do GitHub
    corpos = {}
    for l in LINGUAS:
        for m in MODOS:
            codigo(l, m)
            if l == 'pt': cabecalho(l, m)
            for k in COR_TIT:
                titulo(l, m, k)
            df = ferramentas(l, m)
            cartoes = [cartao(l, m, chave, nome, p, cor, stack) for chave, nome, p, cor, stack, _, _ in PROJETOS]
        corpos[l] = corpo(l, df, cartoes)
        for m in MODOS:
            linha_menu(l, m)
    (RAIZ / 'README.md').write_text(readme(corpos), encoding='utf-8')
    print('escrito README.md')
