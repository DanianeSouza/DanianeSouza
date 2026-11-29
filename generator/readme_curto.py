# README curto do perfil: cartão de visita com o mundo pixel, duas linhas em PT/EN e links.
# Os projetos explicados ficam no portfólio (danianesouza.github.io) e o código nos repositórios fixados.
# Correr na raiz do repositório: python3 generator/readme_curto.py
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent

PORTFOLIO = 'https://danianesouza.github.io/'
LINKEDIN = 'https://www.linkedin.com/in/danianesouza/'
CV_PT = 'https://danianesouza.github.io/assets/cv/CV_Daniane_Souza_PT.pdf'
CV_EN = 'https://danianesouza.github.io/assets/cv/CV_Daniane_Souza_EN.pdf'
MUNDO = 'https://raw.githubusercontent.com/DanianeSouza/DanianeSouza/output/mundo.svg'
JOGOS = [('Aventura de Yuta', 'https://danianesouza.github.io/Aventura_de_Yuta/'),
         ('Novelo', 'https://danianesouza.github.io/Projeto_Novelo/'),
         ('Cartucho 4 em 1', 'https://danianesouza.github.io/Projeto_Cartucho/')]

TEXTO = {
    'pt': dict(
        bandeira='bandeira-pt.svg', nome='Português', aberto=' open',
        sobre=f'Estudo <b>Desenvolvimento de Software (CTeSP) no ISTEC Porto</b> e procuro um <b>estágio curricular em 2027</b>. '
              'Faço aplicações web, de secretária e móveis com Laravel, C#/.NET, Node.js e Flutter.',
        onde=f'Os projetos estão explicados no <a href="{PORTFOLIO}">portfólio</a>; o código está nos repositórios fixados abaixo.',
        stack_t='Stack',
        stack=[('Linguagens', 'PHP, C#, JavaScript, TypeScript, Dart'),
               ('Frameworks', 'Laravel, .NET, Node.js / Express, React, Flutter'),
               ('Bases de dados', 'MySQL, SQL Server, Supabase, Firebase'),
               ('Ferramentas', 'Git, GitHub, PHPUnit, Postman')],
        cur_t='Curiosidades',
        cur=['Sou brasileira e vivo no Porto desde 2022.',
             'Falo português e espanhol, e estou a melhorar o inglês.',
             'Nas horas livres faço jogos em pixel art; o próximo é um MMORPG 2D com servidor próprio.'],
        jogar='Jogar no navegador',
        cv=f'<a href="{CV_PT}">CV (PDF)</a>'),
    'en': dict(
        bandeira='bandeira-en.svg', nome='English', aberto='',
        sobre='I study <b>Software Development (CTeSP) at ISTEC Porto</b> and I am looking for a <b>curricular internship in 2027</b>. '
              'I build web, desktop and mobile apps with Laravel, C#/.NET, Node.js and Flutter.',
        onde=f'My projects are explained in my <a href="{PORTFOLIO}">portfolio</a>; the code is in the pinned repositories below.',
        stack_t='Stack',
        stack=[('Languages', 'PHP, C#, JavaScript, TypeScript, Dart'),
               ('Frameworks', 'Laravel, .NET, Node.js / Express, React, Flutter'),
               ('Databases', 'MySQL, SQL Server, Supabase, Firebase'),
               ('Tools', 'Git, GitHub, PHPUnit, Postman')],
        cur_t='Fun facts',
        cur=['I am Brazilian and have lived in Porto since 2022.',
             'I speak Portuguese and Spanish, and I am improving my English.',
             'In my free time I make pixel art games; the next one is a 2D MMORPG with its own server.'],
        jogar='Play in the browser',
        cv=f'<a href="{CV_EN}">CV (PDF)</a>'),
}


def bloco(l):
    t = TEXTO[l]
    jogos = ', '.join(f'<a href="{u}">{n}</a>' for n, u in JOGOS)
    cur = '\n'.join(f'- {c}' for c in t['cur'])
    stack = '\n'.join(f'- **{a}:** {b}' for a, b in t['stack'])
    return f'''<details{t["aberto"]}>
<summary><b><picture><img src="assets/readme/botoes/{t["bandeira"]}" alt="" height="14"></picture> {t["nome"]}</b></summary>

{t["sobre"]}

{t["onde"]}

**{t["stack_t"]}**

{stack}

**{t["cur_t"]}**

{cur}

{t["jogar"]}: {jogos}

{t["cv"]}

</details>'''


def readme():
    return f'''<!-- Gerado por generator/readme_curto.py: edita os textos lá e corre o script. -->
<h1 align="center">Daniane Souza</h1>
<p align="center">Junior Software Developer · Porto, Portugal</p>
<p align="center"><a href="{PORTFOLIO}"><b>Portfólio</b></a> · <a href="{LINKEDIN}">LinkedIn</a> · <a href="mailto:danianecrissouza99@gmail.com">Email</a></p>

<p align="center">
  <img src="{MUNDO}" alt="Daniane Souza: mundo em pixel art feito a partir das minhas contribuições no GitHub" width="100%">
</p>

{bloco("pt")}

{bloco("en")}
'''


if __name__ == '__main__':
    (RAIZ / 'README.md').write_text(readme(), encoding='utf-8')
    print('escrito README.md (versão curta)')
