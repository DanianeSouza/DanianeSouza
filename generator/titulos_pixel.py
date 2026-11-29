# Títulos em pixel art para o README do perfil (mesmo estilo do nome-pixel.svg).
# Cada letra tem 5x7 píxeis; os acentos ficam nas 2 linhas de cima.
# Correr na raiz do repositório: python3 generator/titulos_pixel.py
# Para um título novo, acrescenta uma linha em TITULOS.
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
PASTA = RAIZ / 'assets' / 'readme'
FUNDO = '#2D1829'

FONTE = {
    'A': '.###. #...# #...# ##### #...# #...# #...#',
    'B': '####. #...# #...# ####. #...# #...# ####.',
    'C': '.#### #.... #.... #.... #.... #.... .####',
    'D': '####. #...# #...# #...# #...# #...# ####.',
    'E': '##### #.... #.... ####. #.... #.... #####',
    'F': '##### #.... #.... ####. #.... #.... #....',
    'G': '.#### #.... #.... #.### #...# #...# .####',
    'H': '#...# #...# #...# ##### #...# #...# #...#',
    'I': '.###. ..#.. ..#.. ..#.. ..#.. ..#.. .###.',
    'J': '..### ...#. ...#. ...#. #..#. #..#. .##..',
    'K': '#...# #..#. #.#.. ##... #.#.. #..#. #...#',
    'L': '#.... #.... #.... #.... #.... #.... #####',
    'M': '#...# ##.## #.#.# #.#.# #...# #...# #...#',
    'N': '#...# ##..# #.#.# #..## #...# #...# #...#',
    'O': '.###. #...# #...# #...# #...# #...# .###.',
    'P': '####. #...# #...# ####. #.... #.... #....',
    'Q': '.###. #...# #...# #...# #.#.# #..#. .##.#',
    'R': '####. #...# #...# ####. #.#.. #..#. #...#',
    'S': '.#### #.... #.... .###. ....# ....# ####.',
    'T': '##### ..#.. ..#.. ..#.. ..#.. ..#.. ..#..',
    'U': '#...# #...# #...# #...# #...# #...# .###.',
    'V': '#...# #...# #...# #...# #...# .#.#. ..#..',
    'W': '#...# #...# #...# #.#.# #.#.# ##.## #...#',
    'X': '#...# #...# .#.#. ..#.. .#.#. #...# #...#',
    'Y': '#...# #...# .#.#. ..#.. ..#.. ..#.. ..#..',
    'Z': '##### ....# ...#. ..#.. .#... #.... #####',
    '0': '.###. #...# #..## #.#.# ##..# #...# .###.',
    '1': '..#.. .##.. ..#.. ..#.. ..#.. ..#.. .###.',
    '2': '.###. #...# ....# ...#. ..#.. .#... #####',
    '3': '####. ....# ....# .###. ....# ....# ####.',
    '4': '...#. ..##. .#.#. #..#. ##### ...#. ...#.',
    '5': '##### #.... ####. ....# ....# #...# .###.',
    '6': '.###. #.... #.... ####. #...# #...# .###.',
    '7': '##### ....# ...#. ..#.. .#... .#... .#...',
    '8': '.###. #...# #...# .###. #...# #...# .###.',
    '9': '.###. #...# #...# .#### ....# ....# .###.',
    '·': '..... ..... ..... ..#.. ..... ..... .....',
    '-': '..... ..... ..... .###. ..... ..... .....',
    '.': '..... ..... ..... ..... ..... ..... ..#..',
    ',': '..... ..... ..... ..... ..... ..#.. .#...',
    '!': '..#.. ..#.. ..#.. ..#.. ..#.. ..... ..#..',
    '?': '.###. #...# ....# ...#. ..#.. ..... ..#..',
    ':': '..... ..#.. ..... ..... ..... ..#.. .....',
    '&': '.##.. #..#. .##.. .#... #.#.# #..#. .##.#',
}
# Acentos: 2 linhas por cima da letra (dentro da margem de cima).
ACENTOS = {'´': ['...#.', '..#..'], '`': ['.#...', '..#..'], '^': ['..#..', '.#.#.'],
           '~': ['.#.#.', '#.#..'], '¨': ['.#.#.', '.....']}
ACENTUADAS = {'Á': ('A', '´'), 'À': ('A', '`'), 'Â': ('A', '^'), 'Ã': ('A', '~'),
              'É': ('E', '´'), 'Ê': ('E', '^'), 'Í': ('I', '´'), 'Ó': ('O', '´'),
              'Ô': ('O', '^'), 'Õ': ('O', '~'), 'Ú': ('U', '´'), 'Ü': ('U', '¨'), 'Ñ': ('N', '~')}


def svg(texto, cor, escala, titulo):
    texto = texto.upper()
    largura = 2 + len(texto) * 6 - 1 + 2
    pix = []
    for i, ch in enumerate(texto):
        x0 = 2 + i * 6
        if ch == ' ':
            continue
        if ch == 'Ç':
            base, acento, cedilha = 'C', None, True
        elif ch in ACENTUADAS:
            (base, acento), cedilha = ACENTUADAS[ch], False
        else:
            base, acento, cedilha = ch, None, False
        if base not in FONTE:
            raise SystemExit(f'Falta a letra {ch!r} na FONTE')
        for y, linha in enumerate(FONTE[base].split()):
            for x, c in enumerate(linha):
                if c == '#':
                    pix.append((x0 + x, 2 + y))
        if acento:
            for y, linha in enumerate(ACENTOS[acento]):
                for x, c in enumerate(linha):
                    if c == '#':
                        pix.append((x0 + x, y))
        if cedilha:
            pix += [(x0 + 2, 9), (x0 + 1, 10)]
    d = ' '.join(f'M{x} {y}h1v1h-1z' for x, y in pix)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{largura * escala}" height="{11 * escala}" '
            f'viewBox="0 0 {largura} 11" shape-rendering="crispEdges" role="img"><title>{titulo}</title>'
            f'<rect width="{largura}" height="11" rx="1" fill="{FUNDO}"/><path fill="{cor}" d="{d}"/></svg>\n')


def pixeis(texto):
    texto = texto.upper()
    pix = []
    for i, ch in enumerate(texto):
        x0 = i * 6
        if ch == ' ':
            continue
        if ch == 'Ç':
            base, acento, cedilha = 'C', None, True
        elif ch in ACENTUADAS:
            (base, acento), cedilha = ACENTUADAS[ch], False
        else:
            base, acento, cedilha = ch, None, False
        for y, linha in enumerate(FONTE[base].split()):
            pix += [(x0 + x, 2 + y) for x, c in enumerate(linha) if c == '#']
        if acento:
            for y, linha in enumerate(ACENTOS[acento]):
                pix += [(x0 + x, y) for x, c in enumerate(linha) if c == '#']
        if cedilha:
            pix += [(x0 + 2, 9), (x0 + 1, 10)]
    return pix, len(texto) * 6 - 1


ESTRELA = [(1, 0), (0, 1), (1, 1), (2, 1), (1, 2)]


def svg_bonito(texto, claro, escuro, escala, titulo):
    """Versão decorada: letras em dois tons, sombra, moldura e estrelas."""
    pix, w = pixeis(texto)
    mx, my = 9, 2          # margem: estrela + espaço à esquerda, 2 em cima
    largura, altura = w + 2 * mx, 11 + 2 * my
    caminho = lambda pts: ' '.join(f'M{x} {y}h1v1h-1z' for x, y in pts)
    letras = [(x + mx, y + my) for x, y in pix]
    sombra = [(x + 1, y + 1) for x, y in letras]
    cima = [p for p in letras if p[1] < my + 5]
    baixo = [p for p in letras if p[1] >= my + 5]
    est = [(x + 3, y + my + 4) for x, y in ESTRELA] + [(x + largura - 6, y + my + 4) for x, y in ESTRELA]
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{largura * escala}" height="{altura * escala}" '
            f'viewBox="0 0 {largura} {altura}" shape-rendering="crispEdges" role="img"><title>{titulo}</title>'
            f'<rect width="{largura}" height="{altura}" fill="{FUNDO}"/>'
            f'<rect x="0.5" y="0.5" width="{largura - 1}" height="{altura - 1}" fill="none" stroke="{escuro}" stroke-width="1"/>'
            f'<rect x="1" y="1" width="{largura - 2}" height="1" fill="#3D2238"/>'
            f'<path fill="#140A12" d="{caminho(sombra)}"/>'
            f'<path fill="{claro}" d="{caminho(cima)}"/><path fill="{escuro}" d="{caminho(baixo)}"/>'
            f'<path fill="{claro}" d="{caminho(est)}"/></svg>\n')


# (ficheiro, texto, rosa claro, rosa escuro, escala)
NOME = ('#F2B8D2', '#C0608A')     # nome e títulos
SUB = ('#E9C4D6', '#A9799A')      # subtítulo do cargo, mais suave
TITULOS = [
    ('nome-pixel', 'Daniane Souza', *NOME, 5),
    ('cargo-pt', 'Desenvolvedora de Software Júnior', *SUB, 2),
    ('cargo-en', 'Junior Software Developer', *SUB, 2),
    ('cargo-es', 'Desarrolladora de Software Júnior', *SUB, 2),
    ('tecnologias-pt', 'Tecnologias com que trabalho', *NOME, 3),
    ('tecnologias-en', 'Technologies I work with', *NOME, 3),
    ('tecnologias-es', 'Tecnologías con las que trabajo', *NOME, 3),
    ('jogos-pt', 'Jogos que fiz', *NOME, 3),
    ('jogos-en', 'Games I made', *NOME, 3),
    ('jogos-es', 'Mis juegos', *NOME, 3),
]

if __name__ == '__main__':
    PASTA.mkdir(parents=True, exist_ok=True)
    for nome, texto, claro, escuro, escala in TITULOS:
        (PASTA / f'{nome}.svg').write_text(svg_bonito(texto, claro, escuro, escala, texto), encoding='utf-8')
        print('escrito', nome)
