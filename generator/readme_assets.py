"""Gera as imagens SVG e o README do perfil (PT, EN, ES e FR) com a paleta do mundo animado.

Fonte: a mesma do GitHub (fonte do sistema), para o perfil ficar todo igual.
Uso: python generator/readme_assets.py  (a partir da raiz do repositório)
Precisa de: fonttools (pip install fonttools) e de generator/fonte/NotoSans.ttf (só para medir texto).
"""
import re
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer

RAIZ = Path(__file__).resolve().parent.parent
PASTA_FONTES = RAIZ / 'generator' / 'fonte'
SAIDA = RAIZ / 'assets' / 'readme'
SAIDA.mkdir(parents=True, exist_ok=True)
# As imagens usam a mesma fonte do GitHub (a fonte do sistema de quem visita), por isso não se embute nada.
# A Noto Sans (uma das fontes dessa lista) serve só para medir larguras de texto, com uma pequena folga.
FONTE_GITHUB = '-apple-system,BlinkMacSystemFont,&quot;Segoe UI&quot;,&quot;Noto Sans&quot;,Helvetica,Arial,sans-serif'
FONTE_CODIGO = 'ui-monospace,SFMono-Regular,&quot;SF Mono&quot;,Menlo,Consolas,&quot;Liberation Mono&quot;,monospace'
FOLGA = 1.03

# Paleta tirada do mundo animado
C = dict(
    ceu='#bfe3ff', ceu2='#e3f2ff', rosa='#f7c6d9', rosa2='#fde6ef', rosaF='#e86fa3',
    menta='#a8e6cb', menta2='#e2f7ec', verde='#6cc79a', lilas='#c9b6f0', lilas2='#efe8fc',
    roxo='#6b55b5', tinta='#3d2f6e', suave='#7a6aa8', lua='#ffe9a8', lua2='#fff6d6',
    branco='#fffafc', noite='#2e2466', noite2='#4b3a8f',
)


METRICAS = {}
for peso in (400, 700):
    f = instancer.instantiateVariableFont(TTFont(str(PASTA_FONTES / 'NotoSans.ttf')), {'wght': 600 if peso == 700 else 400, 'wdth': 100})
    METRICAS[peso] = (f.getBestCmap(), f['hmtx'], f['head'].unitsPerEm)

def largura(txt, tam, peso=400):
    cmap, hmtx, upm = METRICAS[peso]
    return sum(hmtx[cmap.get(ord(ch), cmap[ord('?')])][0] for ch in txt) * tam / upm * FOLGA

def quebrar(txt, tam, maxw, peso=400):
    linhas, atual = [], ''
    for p in txt.split():
        t = (atual + ' ' + p).strip()
        if largura(t, tam, peso) <= maxw: atual = t
        else: linhas.append(atual); atual = p
    return linhas + [atual]

def estilo(extra=''):
    return '<style>text{font-family:' + FONTE_GITHUB.replace('&quot;', "'") + '}text[font-weight="700"]{font-weight:600}' + extra + '</style>'

def esc(t):
    return t.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')

def guardar(nome, svg):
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
    factos='A estudar Desenvolvimento de Software (CTeSP) no ISTEC Porto, de 2025 a 2027. Português nativo, espanhol C1 e inglês A2.',
    outros='Outros projetos',
    modos=dict(claro='Claro', escuro='Escuro', daltonico='Daltónico'),
    sub='Junior Software Developer · Porto, Portugal',
    tit=dict(sobre='Sobre mim', ferr='Ferramentas', proj='Projetos em destaque', dev='Em desenvolvimento',
             stats='Estatísticas', mundo='O meu mundo de contribuições'),
    grupos=['Linguagens', 'Frameworks', 'Mobile', 'Dados', 'Qualidade e APIs', 'Processo'],
    testes_bloc='Testes BLoC',
    papeis=dict(ind='Individual', tl='Team leader · {n}', acad='Académico'),
    digitar=['Junior Software Developer', 'PHP · Laravel · C# · TypeScript · React · Flutter',
             'Sempre a criar algo novo', 'À procura de estágio curricular em 2027'],
    sobre='Sou proativa e gosto de desafios. Estudo **Desenvolvimento de Software no ISTEC Porto** e é aqui que guardo os meus projetos, das aplicações em Laravel e C# aos jogos em JavaScript. Trabalho bem em equipa e já fui team leader em três projetos de grupo. Gosto de criar coisas novas e de pôr imaginação no código, e não tenho medo de errar: prefiro testar, perceber o que falhou e melhorar, porque é assim que evoluo.',
    yaml=[('base', 'Porto, Portugal'), ('a_estudar', 'CTeSP Desenvolvimento de Software @ ISTEC Porto (2025 – 2027)'),
          ('a_procurar', 'Estágio curricular de 6 meses (2027) · Developer Júnior'),
          ('línguas', 'Português · Espanhol · Inglês')],
    jogar='Jogar no browser:',
    dev=('Estou a criar o meu próprio **MMORPG 2D em pixel art**, para PC e telemóvel: combate de ação em tempo real '
         'com modo automático, classes de heróis inspiradas em criaturas místicas, pets, equipamento, chefes de região '
         'e, mais à frente, arena e cidade multijogador num servidor próprio. Faço o design do jogo, os sistemas e o código, '
         'e a arte é feita em pixel art. O código é privado porque vai ser um jogo a sério, mas posso mostrá-lo em entrevista.'),
    proj={
     'gamecat': 'Laravel 13 e React numa arquitetura em camadas (Controller, Service, Query). 2FA, passkeys, login Google, CSP e RGPD. 312 testes PHPUnit e Playwright, WCAG 2.1 AA e CI no GitHub Actions.',
     'encomendas': 'API REST em Node.js e Express com autenticação JWT. Pipeline DevSecOps com 6 políticas verificadas por gitleaks, semgrep, npm audit e testes, com CODEOWNERS e pull requests obrigatórios.',
     'veterinaria': '.NET 10 e Windows Forms numa arquitetura de 3 camadas (interface, lógica e dados) sobre SQL Server. CRUD de donos, animais com fotografia e consultas, validação de NIF e estatísticas.',
     'biblioteca': 'App Flutter com BLoC/Cubit e Clean Architecture, backend Supabase (PostgreSQL, RLS e Storage). Coleção, leitores e empréstimos, com requisitos em SRS e diagramas UML. Em desenvolvimento.',
     'yuta': 'JavaScript puro, sem dependências: Canvas 2D e Web Audio API. 100 fases geradas proceduralmente e validadas por BFS, chefes, loja, missões e perfis guardados no browser.',
     'dcats': 'App Flutter em Clean Architecture para descobrir jogos: consome a API RAWG e usa Firebase Auth e Cloud Firestore para as contas e os dados de cada utilizador.',
     'novelo': 'Bichinho virtual em JavaScript: fome, higiene, energia e diversão a variar com o tempo, mini-jogos que dão moedas e loja de roupas. Feito para Testes e Qualidade de Software.',
     'cartucho': 'Quatro jogos de arcada em Canvas e JavaScript: Nebula Strike, Tank Duel, Guardiões e Demolição, a solo, em competição ou em cooperação no mesmo teclado.',
    },
    nomes={'encomendas': 'API de Encomendas', 'veterinaria': 'Clínica Veterinária', 'biblioteca': 'Gestão de Biblioteca'},
    alt_mundo='Uma menina de pijama passeia pelo jardim das minhas contribuições no GitHub',
    alt_stats=('Estatísticas do GitHub', 'Linguagens mais usadas', 'Sequência de contribuições'),
    visitas='VISITAS'),
 'en': dict(
    factos='Studying Software Development (CTeSP) at ISTEC Porto, 2025 to 2027. Portuguese (native), Spanish (C1) and English (A2).',
    outros='More projects',
    modos=dict(claro='Light', escuro='Dark', daltonico='Colorblind'),
    sub='Junior Software Developer · Porto, Portugal',
    tit=dict(sobre='About me', ferr='Toolbox', proj='Featured projects', dev='In progress',
             stats='Stats', mundo='My contribution world'),
    grupos=['Languages', 'Frameworks', 'Mobile', 'Data', 'Quality & APIs', 'Process'],
    testes_bloc='BLoC tests',
    papeis=dict(ind='Solo', tl='Team leader · {n}', acad='Academic'),
    digitar=['Junior Software Developer', 'PHP · Laravel · C# · TypeScript · React · Flutter',
             'Always building something new', 'Looking for a curricular internship in 2027'],
    sobre="I'm proactive and I enjoy a challenge. I study **Software Development at ISTEC Porto**, and this is where I keep my projects, from Laravel and C# applications to JavaScript games. I work well in a team and I've been team leader on three group projects. I love creating new things and bringing imagination into my code, and I'm not afraid of getting things wrong: I'd rather test, understand what failed and improve, because that's how I grow.",
    yaml=[('based_in', 'Porto, Portugal'), ('studying', 'Software Development (CTeSP) @ ISTEC Porto (2025 – 2027)'),
          ('looking_for', '6-month curricular internship (2027) · Junior Developer'),
          ('languages', 'Portuguese · Spanish · English')],
    jogar='Play in the browser:',
    dev=("I'm building my own **2D pixel art MMORPG** for PC and mobile: real-time action combat with an auto mode, "
         "hero classes inspired by mythical creatures, pets, gear, regional bosses and, later on, an arena and a multiplayer "
         "town on my own server. I do the game design, the systems and the code, and the art is pixel art. The code is private "
         "because it's going to be a real game, but I'm happy to show it in an interview."),
    proj={
     'gamecat': 'Laravel 13 and React in a layered architecture (Controller, Service, Query). 2FA, passkeys, Google login, CSP and GDPR. 312 PHPUnit and Playwright tests, WCAG 2.1 AA and CI on GitHub Actions.',
     'encomendas': 'REST API in Node.js and Express with JWT authentication. DevSecOps pipeline with 6 policies checked by gitleaks, semgrep, npm audit and tests, plus CODEOWNERS and required pull requests.',
     'veterinaria': '.NET 10 and Windows Forms in a 3-layer architecture (UI, logic and data) on SQL Server. CRUD for owners, animals with photos and appointments, tax ID validation and statistics.',
     'biblioteca': 'Flutter app with BLoC/Cubit and Clean Architecture, Supabase backend (PostgreSQL, RLS and Storage). Collection, readers and loans, with SRS requirements and UML diagrams. In progress.',
     'yuta': 'Vanilla JavaScript, zero dependencies: Canvas 2D and the Web Audio API. 100 procedurally generated levels validated with BFS, bosses, a shop, missions and profiles saved in the browser.',
     'dcats': 'Flutter app in Clean Architecture for discovering games: it consumes the RAWG API and uses Firebase Auth and Cloud Firestore for accounts and each user’s data.',
     'novelo': 'Virtual pet in JavaScript: hunger, hygiene, energy and fun change over time, mini-games earn coins and there is a clothes shop. Built for a Software Testing and Quality course.',
     'cartucho': 'Four arcade games in Canvas and JavaScript: Nebula Strike, Tank Duel, Guardians and Demolition, solo, versus or co-op on the same keyboard.',
    },
    nomes={'encomendas': 'Orders API', 'veterinaria': 'Vet Clinic', 'biblioteca': 'Library Manager'},
    alt_mundo='A girl in pyjamas floats through the garden made from my GitHub contributions',
    alt_stats=('GitHub stats', 'Most used languages', 'Contribution streak'),
    visitas='VISITS'),
 'es': dict(
    factos='Estudio Desarrollo de Software (CTeSP) en el ISTEC Porto, de 2025 a 2027. Portugués nativo, español C1 e inglés A2.',
    outros='Otros proyectos',
    modos=dict(claro='Claro', escuro='Oscuro', daltonico='Daltónico'),
    sub='Junior Software Developer · Oporto, Portugal',
    tit=dict(sobre='Sobre mí', ferr='Herramientas', proj='Proyectos destacados', dev='En desarrollo',
             stats='Estadísticas', mundo='Mi mundo de contribuciones'),
    grupos=['Lenguajes', 'Frameworks', 'Móvil', 'Datos', 'Calidad y APIs', 'Proceso'],
    testes_bloc='Tests BLoC',
    papeis=dict(ind='Individual', tl='Team leader · {n}', acad='Académico'),
    digitar=['Junior Software Developer', 'PHP · Laravel · C# · TypeScript · React · Flutter',
             'Siempre creando algo nuevo', 'Buscando prácticas curriculares en 2027'],
    sobre='Soy proactiva y me gustan los retos. Estudio **Desarrollo de Software en el ISTEC Porto** y aquí guardo mis proyectos, desde aplicaciones en Laravel y C# hasta juegos en JavaScript. Trabajo bien en equipo y he sido team leader en tres proyectos de grupo. Me encanta crear cosas nuevas y poner imaginación en el código, y no tengo miedo a equivocarme: prefiero probar, entender qué falló y mejorar, porque así es como evoluciono.',
    yaml=[('ubicación', 'Oporto, Portugal'), ('estudiando', 'Desarrollo de Software (CTeSP) @ ISTEC Porto (2025 – 2027)'),
          ('buscando', 'Prácticas curriculares de 6 meses (2027) · Developer Junior'),
          ('idiomas', 'Portugués · Español · Inglés')],
    jogar='Jugar en el navegador:',
    dev=('Estoy creando mi propio **MMORPG 2D en pixel art**, para PC y móvil: combate de acción en tiempo real con modo '
         'automático, clases de héroes inspiradas en criaturas místicas, mascotas, equipamiento, jefes de región y, más '
         'adelante, arena y ciudad multijugador en un servidor propio. Hago el diseño del juego, los sistemas y el código, '
         'y el arte es pixel art. El código es privado porque será un juego de verdad, pero puedo enseñarlo en una entrevista.'),
    proj={
     'gamecat': 'Laravel 13 y React en una arquitectura por capas (Controller, Service, Query). 2FA, passkeys, login con Google, CSP y RGPD. 312 tests PHPUnit y Playwright, WCAG 2.1 AA y CI en GitHub Actions.',
     'encomendas': 'API REST en Node.js y Express con autenticación JWT. Pipeline DevSecOps con 6 políticas verificadas por gitleaks, semgrep, npm audit y tests, con CODEOWNERS y pull requests obligatorios.',
     'veterinaria': '.NET 10 y Windows Forms en una arquitectura de 3 capas (interfaz, lógica y datos) sobre SQL Server. CRUD de dueños, animales con foto y consultas, validación de NIF y estadísticas.',
     'biblioteca': 'App Flutter con BLoC/Cubit y Clean Architecture, backend Supabase (PostgreSQL, RLS y Storage). Colección, lectores y préstamos, con requisitos en SRS y diagramas UML. En desarrollo.',
     'yuta': 'JavaScript puro, sin dependencias: Canvas 2D y Web Audio API. 100 niveles generados proceduralmente y validados con BFS, jefes, tienda, misiones y perfiles guardados en el navegador.',
     'dcats': 'App Flutter con Clean Architecture para descubrir juegos: consume la API RAWG y usa Firebase Auth y Cloud Firestore para las cuentas y los datos de cada usuario.',
     'novelo': 'Mascota virtual en JavaScript: hambre, higiene, energía y diversión cambian con el tiempo, minijuegos que dan monedas y tienda de ropa. Hecho para Pruebas y Calidad de Software.',
     'cartucho': 'Cuatro juegos arcade en Canvas y JavaScript: Nebula Strike, Tank Duel, Guardianes y Demolición, en solitario, competitivo o cooperativo en el mismo teclado.',
    },
    nomes={'encomendas': 'API de Pedidos', 'veterinaria': 'Clínica Veterinaria', 'biblioteca': 'Gestión de Biblioteca'},
    alt_mundo='Una niña en pijama pasea por el jardín de mis contribuciones en GitHub',
    alt_stats=('Estadísticas de GitHub', 'Lenguajes más usados', 'Racha de contribuciones'),
    visitas='VISITAS'),
 'fr': dict(
    factos='J’étudie le Développement Logiciel (CTeSP) à l’ISTEC Porto, de 2025 à 2027. Portugais (langue maternelle), espagnol (C1) et anglais (A2).',
    outros='Autres projets',
    modos=dict(claro='Clair', escuro='Sombre', daltonico='Daltonien'),
    sub='Junior Software Developer · Porto, Portugal',
    tit=dict(sobre='À propos de moi', ferr='Outils', proj='Projets phares', dev='En cours',
             stats='Statistiques', mundo='Mon monde de contributions'),
    grupos=['Langages', 'Frameworks', 'Mobile', 'Données', 'Qualité et APIs', 'Méthodes'],
    testes_bloc='Tests BLoC',
    papeis=dict(ind='Individuel', tl='Cheffe d’équipe · {n}', acad='Académique'),
    digitar=['Junior Software Developer', 'PHP · Laravel · C# · TypeScript · React · Flutter',
             'Toujours en train de créer', 'À la recherche d’un stage en 2027'],
    sobre="Je suis proactive et j'aime les défis. J'étudie le **Développement Logiciel à l'ISTEC Porto** et c'est ici que je garde mes projets, des applications Laravel et C# aux jeux en JavaScript. Je travaille bien en équipe et j'ai été cheffe d'équipe sur trois projets de groupe. J'adore créer de nouvelles choses et mettre de l'imagination dans mon code, et je n'ai pas peur de me tromper : je préfère tester, comprendre ce qui a échoué et m'améliorer, car c'est comme ça que je progresse.",
    yaml=[('ville', 'Porto, Portugal'), ('études', 'Développement Logiciel (CTeSP) @ ISTEC Porto (2025 – 2027)'),
          ('recherche', 'Stage de 6 mois (2027) · Développeuse Junior'),
          ('langues', 'Portugais · Espagnol · Anglais · Français technique')],
    jogar='Jouer dans le navigateur :',
    dev=("Je crée mon propre **MMORPG 2D en pixel art**, pour PC et mobile : combat d'action en temps réel avec mode "
         "automatique, classes de héros inspirées de créatures mythiques, compagnons, équipement, boss régionaux et, plus "
         "tard, une arène et une ville multijoueur sur mon propre serveur. Je fais le game design, les systèmes et le code, "
         "et les graphismes sont en pixel art. Le code est privé car ce sera un vrai jeu, mais je peux le montrer en entretien."),
    proj={
     'gamecat': 'Laravel 13 et React dans une architecture en couches (Controller, Service, Query). 2FA, passkeys, connexion Google, CSP et RGPD. 312 tests PHPUnit et Playwright, WCAG 2.1 AA et CI sur GitHub Actions.',
     'encomendas': 'API REST en Node.js et Express avec authentification JWT. Pipeline DevSecOps avec 6 politiques vérifiées par gitleaks, semgrep, npm audit et des tests, avec CODEOWNERS et pull requests obligatoires.',
     'veterinaria': '.NET 10 et Windows Forms dans une architecture 3 couches (interface, logique et données) sur SQL Server. CRUD des propriétaires, animaux avec photo et consultations, statistiques.',
     'biblioteca': 'App Flutter avec BLoC/Cubit et Clean Architecture, backend Supabase (PostgreSQL, RLS et Storage). Collection, lecteurs et prêts, avec exigences SRS et diagrammes UML. En cours.',
     'yuta': 'JavaScript pur, sans dépendances : Canvas 2D et Web Audio API. 100 niveaux générés de façon procédurale et validés par BFS, boss, boutique, missions et profils sauvegardés.',
     'dcats': 'App Flutter en Clean Architecture pour découvrir des jeux : elle consomme l’API RAWG et utilise Firebase Auth et Cloud Firestore pour les comptes et les données de chaque utilisateur.',
     'novelo': 'Animal virtuel en JavaScript : faim, hygiène, énergie et amusement évoluent avec le temps, mini-jeux qui rapportent des pièces et boutique de vêtements. Pour un cours de tests logiciels.',
     'cartucho': 'Quatre jeux d’arcade en Canvas et JavaScript : Nebula Strike, Tank Duel, Gardiens et Démolition, en solo, en duel ou en coopération sur le même clavier.',
    },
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
           f'<rect x="1.5" y="5.5" width="{pw:.0f}" height="44" rx="14" fill="{p["fundo"]}" stroke="{cor}" stroke-width="3"/>'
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
                       f'<text x="{x+13}" y="{y+25}" font-size="17" fill="{p["chiptxt"]}">{esc(it)}</text>')
            x += w + 10
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" '
           f'aria-label="{esc("; ".join(desc))}">{estilo()}'
           f'<rect x="1.5" y="1.5" width="{W-3}" height="{H-3}" rx="16" fill="{p["fundo"]}" stroke="{p["ferrborda"]}" stroke-width="3"/>{linhas}</svg>')
    guardar(f'{m}/{l}/ferramentas.svg', svg)
    return '; '.join(desc)

def cartao(l, m, chave, nome, pp, cor, stack):
    p = P[m]
    W, H = 470, 252
    borda, chip = p['bordas'][cor_i(cor)], p['chips'][cor_i(cor)]
    nome, pap, desc = nome_proj(l, chave, nome), papel(l, pp), T[l]['proj'][chave]
    wp = largura(pap, 15) + 22
    tt = 24
    while 44 + largura(nome, tt, 700) + 12 > W - 24 - wp and tt > 16:
        tt -= 1
    linhas = quebrar(desc, 16, W - 48)
    assert len(linhas) <= 4, f'{l}/{chave}: descrição longa demais ({len(linhas)} linhas)'
    texto = ''.join(f'<text x="24" y="{90 + i*23}" font-size="16" fill="{p["tinta"]}">{esc(t)}</text>' for i, t in enumerate(linhas))
    chips, x = '', 24
    for s in stack:
        w = largura(s, 14) + 18
        chips += (f'<rect x="{x:.0f}" y="{H-44}" width="{w:.0f}" height="24" rx="7" fill="{chip}"/>'
                  f'<text x="{x+9:.0f}" y="{H-27}" font-size="14" fill="{p["chiptxt"]}">{esc(s)}</text>')
        x += w + 8
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" '
           f'aria-label="{esc(nome)}: {esc(desc)} Stack: {esc(", ".join(stack))}. {esc(pap)}.">{estilo()}'
           f'<clipPath id="k"><rect x="1.5" y="1.5" width="{W-3}" height="{H-3}" rx="16"/></clipPath>'
           f'<rect x="1.5" y="1.5" width="{W-3}" height="{H-3}" rx="16" fill="{p["fundo"]}"/>'
           f'<rect clip-path="url(#k)" x="0" y="0" width="{W}" height="12" fill="{borda}"/>'
           f'<rect x="1.5" y="1.5" width="{W-3}" height="{H-3}" rx="16" fill="none" stroke="{borda}" stroke-width="3"/>'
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
           '<style>text{font-size:14px;font-family:' + FONTE_CODIGO.replace('&quot;', "'") + '}'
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
           f'<rect x="1.5" y="1.5" width="{W-3}" height="{H-3}" rx="14" fill="{p["fundo"]}" stroke="{cor}" stroke-width="3"/>'
           f'{band}'
           f'<text x="88" y="38" font-size="26" font-weight="700" fill="{p["tinta"]}">{esc(nome)}</text>'
           f'<text x="{88 + largura(nome, 26, 700) + 20:.0f}" y="37" font-size="17" fill="{p["suave"]}">{esc(frase)}</text>'
           + '</svg>')
    guardar(f'{m}/menu-{l}.svg', svg)

DESTAQUES = ['gamecat', 'yuta']

def bandeira_svg(l):
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="24" height="16" viewBox="0 0 24 16" role="img" aria-label="{NOME_LINGUA[l]}">'
           f'{bandeira(l, 0, 0)}</svg>')
    guardar(f'botoes/bandeira-{l}.svg', svg)

def corpo(l, desc_ferr, cartoes, com):
    """Tudo o que muda com a língua. com=True: oito cartões e estatísticas; com=False: dois destaques e lista."""
    t, m, pre = T[l], 'auto', ''
    loc_stats, loc_streak = STATS_LOCALE[l]
    visitas = lambda p: f'https://komarev.com/ghpvc/?username=DanianeSouza&color={p["visitas"]}&style=flat-square&label={quote(t["visitas"])}'
    st = lambda p: p['stats']
    stats = lambda p: (f'https://github-readme-stats.vercel.app/api?username=DanianeSouza&show_icons=true&hide_border=true&border_radius=16'
                       f'&bg_color={st(p)["bg"]}&title_color={st(p)["title"]}&text_color={st(p)["text"]}&icon_color={st(p)["icon"]}'
                       f'&ring_color={st(p)["ring"]}&locale={loc_stats}')
    langs = lambda p: (f'https://github-readme-stats.vercel.app/api/top-langs/?username=DanianeSouza&layout=compact&langs_count=10&hide=c%2B%2B,cmake,swift,objective-c&hide_border=true'
                       f'&border_radius=16&bg_color={st(p)["bg"]}&title_color={st(p)["title"]}&text_color={st(p)["text"]}&locale={loc_stats}')
    streak = lambda p: (f'https://streak-stats.demolab.com?user=DanianeSouza&hide_border=true&border_radius=16&background={st(p)["bg"].upper()}'
                        f'&ring={st(p)["ring"]}&fire={st(p)["fire"]}&currStreakLabel={st(p)["fire"]}&sideLabels={st(p)["icon"].upper()}'
                        f'&currStreakNum={st(p)["text"].upper()}&sideNums={st(p)["text"].upper()}&dates={st(p)["dates"]}&stroke={st(p)["stroke"]}&locale={loc_streak}')
    negrito = lambda x: re.sub(r'[*][*](.+?)[*][*]', r'<b>\1</b>', x)
    info = {chave: (repo, jogo, stack) for chave, _, _, _, stack, repo, jogo in PROJETOS}
    card = lambda chave, nome, desc: f'  <a href="{PERFIL}/{info[chave][0]}">{imagem(pre, f"{l}/projeto-{chave}.svg", m, esc(nome) + ": " + esc(desc), " width=\"49%\"")}</a>'
    pares = list(zip([p[0] for p in PROJETOS], cartoes))
    if com:
        cards = '\n'.join(card(ch, n, d) for ch, (n, d) in pares)
        lista = ''
    else:
        cards = '\n'.join(card(ch, n, d) for ch, (n, d) in pares if ch in DESTAQUES)
        lista = f'\n#### {t["outros"]}\n\n' + '\n'.join(
            f'- [{n}]({PERFIL}/{info[ch][0]}): {d} <sub>{", ".join(info[ch][2])}</sub>' for ch, (n, d) in pares if ch not in DESTAQUES) + '\n'
    jogos = ', '.join(f'<a href="https://danianesouza.github.io/{info[ch][1]}/">{n}</a>' for ch, (n, _) in pares if info[ch][1])
    estat = f'''
### {t["tit"]["stats"]}

<p align="center">
  {externa(m, stats, t["alt_stats"][0], ' height="165"')}
  {externa(m, langs, t["alt_stats"][1], ' height="165"')}
</p>
<p align="center">
  {externa(m, streak, t["alt_stats"][2])}
</p>
<p align="center">{externa(m, visitas, t["visitas"])}</p>
''' if com else ''
    return f'''
### {t["tit"]["sobre"]}

{negrito(t["sobre"])}

{t["factos"]}

### {t["tit"]["ferr"]}

<p align="center">
  {imagem(pre, f"{l}/ferramentas.svg", m, esc(desc_ferr), ' width="100%"')}
</p>

### {t["tit"]["proj"]}

<p align="center">
{cards}
</p>
{lista}
{t["jogar"]} {jogos}

### {t["tit"]["dev"]}

{negrito(t["dev"])}
{estat}'''

def readme(corpos):
    menu = '\n\n'.join(f'''<details>
<summary><h2><picture><img src="assets/readme/botoes/bandeira-{x}.svg" alt="" height="18"></picture> {MENU[x][0]}</h2></summary>
{corpos[x]}
</details>''' for x in LINGUAS)
    return f'''<!-- Gerado por generator/readme_assets.py: edita os textos lá e corre o script (não edites este ficheiro à mão). -->
<h1 align="center">Daniane Souza</h1>
<p align="center">Junior Software Developer, Porto, Portugal. <a href="https://danianesouza.github.io/">Portfólio</a> · <a href="https://www.linkedin.com/in/danianesouza/">LinkedIn</a></p>

<p align="center">
  <img src="https://raw.githubusercontent.com/DanianeSouza/DanianeSouza/output/mundo.svg" alt="Daniane Souza: pixel art world built from my GitHub contributions" width="100%">
</p>

{menu}
'''

if __name__ == '__main__':
    import sys
    MODOS = ['claro', 'escuro']          # o README usa estes dois, conforme o tema do GitHub
    COM = '--sem' not in sys.argv        # --sem: dois projetos em destaque e sem estatísticas
    for x in LINGUAS:
        bandeira_svg(x)
    corpos = {}
    for l in LINGUAS:
        for m in MODOS:
            df = ferramentas(l, m)
            cartoes = [cartao(l, m, chave, nome, p, cor, stack) for chave, nome, p, cor, stack, _, _ in PROJETOS]
        corpos[l] = corpo(l, df, cartoes, COM)
    # O README passou a ser curto (cartão de visita); os projetos explicados estão no portfólio.
    # Para voltar ao README longo, com cartões e estatísticas, corre com --longo.
    if '--longo' in sys.argv:
        (RAIZ / 'README.md').write_text(readme(corpos), encoding='utf-8')
        print('escrito README.md longo', 'com cartões e estatísticas' if COM else 'com destaques e sem estatísticas')
    else:
        import readme_curto
        (RAIZ / 'README.md').write_text(readme_curto.readme(), encoding='utf-8')
        print('escrito README.md (versão curta)')
