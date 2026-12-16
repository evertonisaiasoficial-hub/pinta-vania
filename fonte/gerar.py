# Gera os desenhos (polígonos numerados) e monta o index.html a partir de fonte/jogo.html.
# Uso: python fonte/gerar.py
import json, math, random, pathlib
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

W, H = 1000, 1400
RAIZ = pathlib.Path(__file__).resolve().parent.parent

S = []  # (cor, pontos) na ordem de pintura


def P(c, pts):
    S.append((c, [(float(x), float(y)) for x, y in pts]))


def R(c, x, y, w, h):
    P(c, [(x, y), (x + w, y), (x + w, y + h), (x, y + h)])


def E(c, cx, cy, rx, ry=None, rot=0, n=28):
    ry = rx if ry is None else ry
    a = math.radians(rot)
    pts = []
    for i in range(n):
        t = 2 * math.pi * i / n
        x, y = rx * math.cos(t), ry * math.sin(t)
        pts.append((cx + x * math.cos(a) - y * math.sin(a), cy + x * math.sin(a) + y * math.cos(a)))
    P(c, pts)


def onda(y0, amp, per, fase, passo=20):
    return [(x, y0 + amp * math.sin(x / per + fase)) for x in range(-20, W + 40, passo)]


def faixa(c, y0, amp, per, fase, base=H):
    P(c, onda(y0, amp, per, fase) + [(W + 20, base), (-20, base)])


def nuvem(cx, cy, s, c1, c2):
    for dx, dy, r in ((-70, 8, 42), (70, 10, 40), (-28, -18, 52), (32, -12, 56), (0, 18, 50)):
        E(c1, cx + dx * s, cy + dy * s, r * s)
    E(c2, cx - 6 * s, cy + 6 * s, 62 * s, 24 * s)


def sol(cx, cy, r, raios=10):
    for i in range(raios):
        a = 2 * math.pi * i / raios
        P('laranja', [(cx + math.cos(a - .2) * r * 1.15, cy + math.sin(a - .2) * r * 1.15),
                      (cx + math.cos(a) * r * 2, cy + math.sin(a) * r * 2),
                      (cx + math.cos(a + .2) * r * 1.15, cy + math.sin(a + .2) * r * 1.15)])
    E('ouro', cx, cy, r)
    E('amarelo', cx, cy, r * .62)


def flor(cx, cy, r, petala, miolo, n=6, caule=True):
    if caule:
        P('verde_escuro', [(cx - 5, cy), (cx + 5, cy), (cx + 9, cy + r * 3), (cx - 1, cy + r * 3)])
        E('verde', cx - r * .7, cy + r * 1.9, r * .75, r * .32, 35, 16)
        E('verde_claro', cx + r * .75, cy + r * 2.3, r * .75, r * .32, -35, 16)
    for i in range(n):
        a = 360 * i / n
        E(petala, cx + math.cos(math.radians(a)) * r * .78, cy + math.sin(math.radians(a)) * r * .78, r * .62, r * .4, a, 18)
    E(miolo, cx, cy, r * .46)


def borboleta(cx, cy, s, c1, c2):
    for lado in (-1, 1):
        E(c1, cx + lado * 44 * s, cy - 24 * s, 46 * s, 34 * s, lado * -25)
        E(c2, cx + lado * 52 * s, cy - 28 * s, 22 * s, 17 * s, lado * -25)
        E(c1, cx + lado * 32 * s, cy + 30 * s, 32 * s, 26 * s, lado * 30)
        E(c2, cx + lado * 36 * s, cy + 33 * s, 14 * s, 12 * s)
    E('marrom_escuro', cx, cy, 10 * s, 52 * s)


def pinheiro(cx, base, s):
    R('marrom', cx - 9 * s, base - 30 * s, 18 * s, 34 * s)
    for i, c in enumerate(('verde_escuro', 'verde', 'verde_claro')):
        y = base - 26 * s - i * 40 * s
        l = (62 - i * 13) * s
        P(c, [(cx - l, y), (cx, y - 70 * s), (cx + l, y)])


def arvore(cx, base, s, frutas=None):
    P('marrom', [(cx - 16 * s, base), (cx - 9 * s, base - 95 * s), (cx + 9 * s, base - 95 * s), (cx + 16 * s, base)])
    for dx, dy, r, c in ((-55, -115, 55, 'verde_escuro'), (55, -115, 55, 'verde_escuro'), (0, -170, 68, 'verde'),
                         (-30, -115, 45, 'verde_claro'), (35, -135, 40, 'verde_claro')):
        E(c, cx + dx * s, base + dy * s, r * s)
    if frutas:
        for dx, dy in ((-60, -120), (-12, -185), (48, -150), (20, -105), (70, -108)):
            E(frutas, cx + dx * s, base + dy * s, 13 * s, n=12)


def janela(x, y, w, h, vidro='azul_claro', moldura='branco'):
    R(moldura, x, y, w, h)
    g = max(5, w * .1)
    mw, mh = (w - 3 * g) / 2, (h - 3 * g) / 2
    for i in range(2):
        for j in range(2):
            R(vidro, x + g + i * (mw + g), y + g + j * (mh + g), mw, mh)


def telhado(x, y, w, h, c1, c2, fiadas=3):
    for i in range(fiadas):
        a, b = i / fiadas, (i + 1) / fiadas
        rec = w * .18
        P(c1 if i % 2 == 0 else c2, [(x + rec * (1 - a), y + h * a), (x + w - rec * (1 - a), y + h * a),
                                     (x + w - rec * (1 - b), y + h * b), (x + rec * (1 - b), y + h * b)])


def casa(x, y, w, h, parede, t1, t2, porta='marrom', vidro='azul_claro'):
    R('tijolo', x + w * .68, y - h * .5, w * .12, h * .4)
    R(parede, x, y, w, h)
    telhado(x - w * .08, y - h * .42, w * 1.16, h * .46, t1, t2)
    R(porta, x + w * .41, y + h * .48, w * .18, h * .52)
    E('ouro', x + w * .555, y + h * .75, max(6, w * .018), n=10)
    janela(x + w * .08, y + h * .22, w * .25, h * .36, vidro)
    janela(x + w * .67, y + h * .22, w * .25, h * .36, vidro)


def cerca(x0, x1, y, h=70, passo=38):
    R('bege', x0, y + h * .3, x1 - x0, h * .2)
    for x in range(int(x0), int(x1) - 20, passo):
        P('branco', [(x, y + 14), (x + 11, y), (x + 22, y + 14), (x + 22, y + h), (x, y + h)])


def tufos(y0, y1, n, cores, seed):
    r = random.Random(seed)
    for i in range(n):
        x = 40 + (i + r.random() * .6) * (920 / n)
        y = r.uniform(y0, y1)
        flor(x, y, r.uniform(20, 30), r.choice(cores), 'amarelo', r.choice((5, 6)), caule=False)


def estrela(cx, cy, r, c):
    P(c, [(cx + math.cos(math.pi * i / 5 - math.pi / 2) * (r if i % 2 == 0 else r * .45),
           cy + math.sin(math.pi * i / 5 - math.pi / 2) * (r if i % 2 == 0 else r * .45)) for i in range(10)])


def ceu(cores, ys, seed):
    r = random.Random(seed)
    R(cores[0], -20, -20, W + 40, H + 40)
    for i, (c, y) in enumerate(zip(cores[1:], ys)):
        faixa(c, y, 26, 120 + i * 30, r.uniform(0, 6))


# ---------- cenas ----------
def jardim():
    ceu(['azul', 'azul_claro'], [330], 1)
    sol(810, 190, 85, 8)
    nuvem(260, 210, 1.4, 'branco', 'ceu_palido')
    faixa('verde_claro', 700, 45, 150, 1)
    faixa('verde', 1000, 35, 120, 3)
    borboleta(360, 500, 2.0, 'rosa', 'amarelo')
    for x, y, rr, c, m in ((200, 850, 110, 'vermelho', 'amarelo'), (520, 960, 130, 'rosa', 'ouro'),
                           (820, 820, 115, 'roxo', 'amarelo'), (770, 1150, 90, 'laranja', 'marrom')):
        flor(x, y, rr, c, m, 5)


def campo():
    ceu(['roxo', 'lilas', 'rosa_claro', 'pessego'], [140, 290, 430], 2)
    nuvem(220, 150, .9, 'branco', 'rosa_claro')
    nuvem(760, 260, 1.0, 'branco', 'rosa_claro')
    sol(830, 500, 62, 9)
    faixa('verde_claro', 610, 55, 130, 2)
    faixa('verde', 760, 30, 160, 5)
    for x, b, s in ((60, 720, .9), (150, 750, 1.1), (940, 735, 1.0)):
        pinheiro(x, b, s)
    arvore(820, 850, 1.35, 'vermelho')
    casa(230, 640, 420, 310, 'creme', 'vermelho', 'vinho')
    P('areia', [(400, 950), (490, 950), (640, 1420), (260, 1420)])
    for i in range(7):
        y = 985 + i * 60
        E('bege', 445 + (18 if i % 2 else -18) * (1 + i * .15), y, 34 + i * 6, 17 + i * 2)
    cerca(0, 330, 985)
    cerca(600, 1000, 985)
    faixa('verde_escuro', 1110, 18, 90, 1)
    P('areia', [(345, 1100), (545, 1100), (640, 1420), (260, 1420)])
    for i in range(3):
        E('bege', 445 + (30 if i % 2 else -30), 1160 + i * 90, 60 + i * 10, 28 + i * 3)
    tufos(1150, 1190, 3, ['rosa', 'branco'], 7)
    for x, y, c in ((110, 1250, 'rosa'), (220, 1310, 'vermelho'), (760, 1260, 'roxo'), (890, 1300, 'laranja'), (700, 1360, 'branco')):
        flor(x, y, 38, c, 'amarelo', caule=False)


def farol():
    ceu(['azul_escuro', 'azul', 'azul_claro', 'ceu_palido'], [160, 320, 480], 3)
    sol(190, 190, 60)
    nuvem(520, 160, .95, 'branco', 'ceu_palido')
    nuvem(860, 300, .8, 'branco', 'ceu_palido')
    for x, y, s in ((380, 340, 1), (470, 410, .8), (310, 450, .7)):
        P('cinza_escuro', [(x - 34 * s, y - 16 * s), (x, y + 4 * s), (x + 34 * s, y - 16 * s), (x, y + 22 * s)])
    for i, c in enumerate(('turquesa', 'azul', 'azul_escuro', 'azul', 'turquesa', 'azul_escuro', 'azul')):
        faixa(c, 660 + i * 110, 20, 45 + i * 7, i * 1.9)
        for k in range(5):
            x = (k * 230 + i * 97) % 940 + 30
            E('ceu_palido', x, 705 + i * 110, 46, 12)
    for x, y, s, vela in ((200, 750, 1.0, 'vermelho'), (420, 900, 1.25, 'amarelo')):
        R('marrom_escuro', x - 6 * s, y - 185 * s, 12 * s, 185 * s)
        P(vela, [(x + 10 * s, y - 180 * s), (x + 105 * s, y - 25 * s), (x + 10 * s, y - 25 * s)])
        P('branco', [(x - 10 * s, y - 150 * s), (x - 90 * s, y - 25 * s), (x - 10 * s, y - 25 * s)])
        P('tijolo', [(x - 115 * s, y - 8 * s), (x + 125 * s, y - 8 * s), (x + 75 * s, y + 52 * s), (x - 70 * s, y + 52 * s)])
        R('creme', x - 108 * s, y - 8 * s, 225 * s, 16 * s)
    for x, y, rx, ry, c in ((820, 1060, 230, 130, 'cinza_escuro'), (690, 1110, 130, 80, 'cinza'), (930, 1150, 150, 100, 'cinza'),
                            (790, 990, 110, 55, 'cinza_claro'), (640, 1170, 90, 50, 'cinza_escuro'), (870, 1230, 130, 70, 'cinza_escuro')):
        E(c, x, y, rx, ry, n=11)
    topo, base = 470, 990
    for i in range(6):
        a, b = i / 6, (i + 1) / 6
        P('vermelho' if i % 2 == 0 else 'branco', [(755 - 45 * a, topo + (base - topo) * a), (845 + 45 * a, topo + (base - topo) * a),
                                                   (845 + 45 * b, topo + (base - topo) * b), (755 - 45 * b, topo + (base - topo) * b)])
    P('amarelo', [(740, 420), (420, 330), (420, 520)])
    P('creme', [(740, 420), (420, 390), (420, 455)])
    R('cinza_escuro', 725, 452, 150, 22)
    janela(755, 385, 90, 68, 'ouro', 'cinza_escuro')
    P('vinho', [(730, 385), (800, 315), (870, 385)])
    E('ouro', 800, 310, 15)
    for y in (560, 720, 880):
        janela(778, y, 44, 56)
    for x, y, c in ((130, 1270, 'laranja'), (330, 1320, 'rosa'), (540, 1280, 'amarelo')):
        for k in range(3):
            E(c, x + k * 8, y, 52 - k * 15, 30 - k * 8, 0, 20) if k % 2 == 0 else E('creme', x + k * 8, y, 36, 21)
        P(c, [(x - 40, y), (x - 85, y - 30), (x - 85, y + 30)])
        E('branco', x + 30, y - 7, 11)


def balao(cx, cy, r, c1, c2, c3):
    E(c1, cx, cy, r, r * 1.12, n=36)
    E(c2, cx, cy, r * .68, r * 1.12, n=32)
    E(c3, cx, cy, r * .3, r * 1.12, n=28)
    for dx in (-.34, .34):
        P('marrom_escuro', [(cx + dx * r - 3, cy + r * 1.02), (cx + dx * r + 3, cy + r * 1.02), (cx + dx * r * .6 + 3, cy + r * 1.5), (cx + dx * r * .6 - 3, cy + r * 1.5)])
    R('marrom', cx - r * .27, cy + r * 1.48, r * .54, r * .34)
    R('bege', cx - r * .3, cy + r * 1.46, r * .6, r * .09)


def baloes():
    ceu(['azul', 'azul_claro', 'ceu_palido', 'pessego'], [260, 500, 720], 4)
    nuvem(160, 130, .75, 'branco', 'ceu_palido')
    nuvem(820, 110, .7, 'branco', 'ceu_palido')
    nuvem(560, 560, .8, 'branco', 'rosa_claro')
    balao(300, 290, 155, 'vermelho', 'amarelo', 'laranja')
    balao(720, 370, 125, 'roxo', 'rosa', 'lilas')
    balao(130, 620, 75, 'verde', 'amarelo', 'verde_claro')
    balao(860, 650, 70, 'azul_escuro', 'turquesa', 'branco')
    balao(500, 120, 58, 'rosa', 'branco', 'vermelho')
    for x, y, l, h, c in ((170, 1000, 300, 240, 'lilas'), (780, 1000, 330, 280, 'roxo'), (480, 1020, 300, 200, 'cinza')):
        P(c, [(x - l, y), (x, y - h), (x + l, y)])
        P('branco', [(x - l * .26, y - h * .74), (x, y - h), (x + l * .26, y - h * .74), (x + l * .09, y - h * .66), (x - l * .08, y - h * .76)])
    faixa('verde_claro', 950, 35, 120, 0)
    faixa('verde', 1090, 45, 150, 2.5)
    for x, b in ((60, 1040), (130, 1060), (900, 1050), (955, 1075)):
        pinheiro(x, b, .75)
    casa(210, 960, 160, 125, 'creme', 'vermelho', 'vinho')
    casa(420, 990, 180, 140, 'rosa_claro', 'roxo', 'azul_escuro')
    casa(660, 955, 165, 128, 'ceu_palido', 'laranja', 'tijolo')
    faixa('verde_escuro', 1210, 30, 110, 4)
    for x, y in ((90, 1260), (300, 1300), (540, 1245), (750, 1290), (930, 1250)):
        arvore(x, y + 70, .6, 'laranja')
    tufos(1360, 1375, 11, ['rosa', 'branco', 'amarelo', 'lilas'], 9)


def moinho():
    ceu(['roxo', 'rosa', 'laranja', 'pessego', 'amarelo'], [130, 250, 370, 480], 5)
    sol(500, 560, 75, 12)
    nuvem(170, 170, .9, 'lilas', 'rosa_claro')
    nuvem(810, 130, .85, 'lilas', 'rosa_claro')
    faixa('verde', 610, 50, 140, 0)
    for i in range(9):
        pinheiro(40 + i * 40, 660 + (i % 3) * 14, .55)
    P('creme', [(690, 760), (730, 390), (850, 390), (890, 760)])
    for i in range(5):
        y = 430 + i * 66
        for k in range(3):
            x = 735 + k * 40 + (20 if i % 2 else 0)
            R('bege', x, y, 30, 22)
    janela(765, 620, 52, 62)
    P('vinho', [(712, 392), (790, 300), (868, 392)])
    for ang in (20, 110, 200, 290):
        a = math.radians(ang)
        ux, uy, vx, vy = math.cos(a), math.sin(a), -math.sin(a), math.cos(a)
        q = lambda d, l: (790 + ux * d + vx * l, 400 + uy * d + vy * l)
        P('marrom', [q(0, -7), q(230, -7), q(230, 7), q(0, 7)])
        for i in range(4):
            P('branco' if i % 2 == 0 else 'rosa_claro', [q(55 + i * 44, 9), q(95 + i * 44, 9), q(95 + i * 44, 62), q(55 + i * 44, 62)])
    E('marrom_escuro', 790, 400, 22)
    casa(110, 640, 270, 200, 'ceu_palido', 'azul_escuro', 'azul')
    faixa('verde_claro', 850, 16, 100, 2)
    faixa('turquesa', 950, 18, 80, 1)
    faixa('azul', 1040, 14, 70, 3)
    faixa('azul_escuro', 1150, 16, 90, 5)
    for k in range(14):
        E('ceu_palido', (k * 173) % 930 + 35, 985 + (k * 89) % 220, 34, 9)
    n = 12
    arco = [(150 + 700 * i / n, 965 - 105 * math.sin(math.pi * i / n)) for i in range(n + 1)]
    P('tijolo', arco + [(x, y + 62) for x, y in reversed(arco)])
    for i in range(n):
        (x0, y0), (x1, y1) = arco[i], arco[i + 1]
        P('bege' if i % 2 else 'creme', [(x0 + 4, y0 + 8), (x1 - 4, y1 + 8), (x1 - 4, y1 + 36), (x0 + 4, y0 + 36)])
    for i, (x, y) in enumerate(arco):
        R('marrom_escuro', x - 6, y - 58, 12, 64)
    for i in range(n):
        (x0, y0), (x1, y1) = arco[i], arco[i + 1]
        P('marrom', [(x0, y0 - 58), (x1, y1 - 58), (x1, y1 - 44), (x0, y0 - 44)])
    for x, y in ((180, 1090), (330, 1180), (760, 1120)):
        E('verde', x, y, 62, 24)
        flor(x, y - 14, 25, 'rosa_claro', 'amarelo', 7, caule=False)
    for x, y, s in ((560, 1110, 1.0), (470, 1190, .65)):
        E('branco', x, y, 70 * s, 36 * s)
        E('branco', x + 55 * s, y - 45 * s, 28 * s)
        P('laranja', [(x + 80 * s, y - 52 * s), (x + 118 * s, y - 40 * s), (x + 80 * s, y - 32 * s)])
        E('cinza_claro', x - 12 * s, y - 2, 40 * s, 19 * s, -15)
    faixa('verde_escuro', 1270, 26, 85, 0)
    tufos(1300, 1350, 10, ['vermelho', 'rosa', 'branco', 'roxo', 'laranja'], 11)


def noite():
    ceu(['noite', 'azul_escuro', 'roxo', 'lilas'], [280, 470, 600], 6)
    E('amarelo', 820, 180, 85)
    E('creme', 797, 162, 22)
    E('creme', 848, 205, 15)
    E('creme', 840, 140, 11)
    r = random.Random(12)
    for i in range(26):
        x = 70 + (i % 7) * 140 + r.uniform(-35, 35)
        y = 55 + (i // 7) * 100 + r.uniform(-28, 28)
        if math.hypot(x - 820, y - 180) > 130:
            estrela(x, y, r.uniform(20, 32), r.choice(['amarelo', 'ouro', 'branco']))
    faixa('cinza_escuro', 640, 70, 110, 1)
    faixa('verde_escuro', 760, 40, 140, 4)
    paredes = ['creme', 'rosa_claro', 'ceu_palido', 'pessego', 'bege', 'cinza_claro']
    telhas = [('vermelho', 'vinho'), ('roxo', 'azul_escuro'), ('laranja', 'tijolo'), ('turquesa', 'azul')]
    k = 0
    for linha, (y, xs) in enumerate(((650, (40, 290, 540, 790)), (860, (130, 410, 690)), (1085, (40, 310, 580, 820)))):
        for x in xs:
            w = 185 if linha != 1 else 210
            if x + w > 990:
                w = 150
            casa(x, y, w, 150, paredes[k % 6], *telhas[(k + linha) % 4], vidro='ouro' if k % 3 else 'amarelo')
            k += 1
        cerca(0, 1000, y + 128, 40, 46) if linha == 1 else None
    for x, b in ((262, 800), (515, 790), (765, 805), (80, 1010), (370, 1020), (640, 1010), (950, 1015)):
        pinheiro(x, b, .62)
    faixa('cinza', 1240, 8, 100, 0)
    for i in range(10):
        R('amarelo', 25 + i * 100, 1310, 58, 18)
    for x in (120, 500, 880):
        R('marrom_escuro', x - 5, 1150, 10, 130)
        E('ouro', x, 1140, 24)
        E('amarelo', x, 1140, 11)
    faixa('verde', 1350, 10, 60, 2)


def peixe(x, y, s, c1, c2, d=1):
    P(c2, [(x - d * 60 * s, y), (x - d * 125 * s, y - 55 * s), (x - d * 105 * s, y), (x - d * 125 * s, y + 55 * s)])
    P(c2, [(x - d * 25 * s, y - 40 * s), (x + d * 5 * s, y - 85 * s), (x + d * 40 * s, y - 38 * s)])
    E(c1, x, y, 80 * s, 50 * s)
    for k in (-35, 0):
        E(c2, x + d * k * s, y, 11 * s, 44 * s - abs(k) * .3 * s)
    E('branco', x + d * 45 * s, y - 12 * s, 17 * s)
    E('marrom_escuro', x + d * 49 * s, y - 12 * s, 8 * s, n=12)


def mar():
    ceu(['turquesa', 'azul', 'azul_escuro', 'noite'], [300, 650, 980], 21)
    for x in (120, 420, 700):
        P('azul_claro', [(x, -10), (x + 90, -10), (x + 30, 300), (x - 50, 300)])
    peixe(330, 250, 1.5, 'laranja', 'amarelo')
    peixe(760, 430, 1.2, 'rosa', 'roxo', -1)
    peixe(230, 620, 1.0, 'amarelo', 'laranja')
    peixe(640, 760, 1.6, 'vermelho', 'vinho', -1)
    peixe(250, 920, .9, 'verde_claro', 'verde')
    for x, y, r in ((560, 230, 24), (590, 150, 16), (545, 90, 11), (130, 420, 20), (900, 620, 26), (880, 540, 14), (450, 560, 18)):
        E('ceu_palido', x, y, r)
        E('branco', x - r * .3, y - r * .3, r * .4, n=10)
    E('lilas', 850, 190, 85, 70)
    for k in range(5):
        x = 790 + k * 30
        P('rosa_claro', [(x - 9, 235), (x + 9, 235), (x + 20 * (-1) ** k + 6, 360), (x + 20 * (-1) ** k - 6, 360)])
    faixa('areia', 1180, 30, 130, 1)
    faixa('bege', 1290, 24, 100, 4)
    for x, h, c in ((60, 330, 'verde_escuro'), (130, 250, 'verde'), (920, 360, 'verde_escuro'), (850, 230, 'verde'), (500, 200, 'verde_claro')):
        for i in range(int(h // 55)):
            E(c, x + (22 if i % 2 else -22), 1180 - i * 52, 24, 42, 30 if i % 2 else -30)
    for cx, cy, c in ((300, 1160, 'rosa'), (700, 1150, 'laranja')):
        for a in (-60, -30, 0, 30, 60):
            r = math.radians(a - 90)
            E(c, cx + math.cos(r) * 60, cy + math.sin(r) * 60, 65, 17, a - 90)
    for cx, cy, r, c in ((180, 1330, 52, 'vermelho'), (810, 1320, 62, 'ouro'), (500, 1300, 45, 'rosa')):
        estrela(cx, cy, r, c)
        E('creme', cx, cy, r * .2)


def gata():
    ceu(['lilas', 'rosa_claro'], [800], 22)
    for i in range(6):
        for j in range(4):
            estrela(80 + i * 170 + (60 if j % 2 else 0), 70 + j * 120, 24, 'branco')
    R('branco', 190, 90, 620, 640)
    R('noite', 215, 115, 270, 290)
    R('azul_escuro', 515, 115, 270, 290)
    R('azul', 215, 435, 270, 270)
    R('azul', 515, 435, 270, 270)
    E('amarelo', 345, 230, 62)
    E('creme', 325, 212, 17)
    for x, y in ((580, 190), (690, 280), (610, 340), (730, 170), (270, 340), (430, 150)):
        estrela(x, y, 22, 'ouro')
    for x, d in ((150, 1), (850, -1)):
        for k, c in enumerate(('vermelho', 'vinho', 'vermelho', 'vinho')):
            P(c, [(x + d * k * 32, 60), (x + d * (k + 1) * 32, 60), (x + d * (k * 22 + 28), 760), (x + d * k * 22, 760)])
    R('marrom', 130, 730, 740, 55)
    R('marrom_escuro', 160, 785, 680, 25)
    E('laranja', 700, 660, 55, 150, 55)
    E('creme', 790, 575, 30, 38, 55)
    E('laranja', 500, 610, 150, 175)
    E('creme', 500, 650, 82, 120)
    for y in (540, 590, 640):
        E('tijolo', 385, y, 38, 13, 20)
        E('tijolo', 615, y, 38, 13, -20)
    for lado in (-1, 1):
        P('laranja', [(500 + lado * 135, 360), (500 + lado * 145, 225), (500 + lado * 40, 300)])
        P('rosa', [(500 + lado * 120, 335), (500 + lado * 128, 260), (500 + lado * 68, 305)])
    E('laranja', 500, 400, 155, 130)
    E('creme', 500, 460, 90, 58)
    for lado in (-1, 1):
        E('verde_claro', 500 + lado * 62, 385, 34, 40)
        E('marrom_escuro', 500 + lado * 62, 388, 15, 28)
        E('branco', 500 + lado * 62 - 8, 372, 9, n=10)
        for dy in (0, 30):
            P('branco', [(500 + lado * 75, 455 + dy), (500 + lado * 205, 435 + dy * 1.4), (500 + lado * 205, 447 + dy * 1.4), (500 + lado * 75, 468 + dy)])
    P('rosa', [(478, 432), (522, 432), (500, 458)])
    for x in (440, 560):
        E('creme', x, 765, 48, 30)
    R('bege', -20, 1010, 1040, 410)
    for i in range(8):
        for j in range(3):
            if (i + j) % 2 == 0:
                R('areia', -20 + i * 130, 1010 + j * 135, 130, 135)
    E('roxo', 500, 1180, 330, 130)
    E('lilas', 500, 1180, 250, 95)
    E('rosa', 500, 1180, 160, 60)
    for cx, cy, r, c in ((260, 1100, 70, 'vermelho'), (780, 1290, 80, 'turquesa')):
        E(c, cx, cy, r)
        E('branco', cx, cy, r, r * .3, 30)
        E('amarelo', cx, cy, r * .28)
    for x, c in ((80, 'rosa'), (920, 'amarelo')):
        P('tijolo', [(x - 55, 900), (x + 55, 900), (x + 40, 1010), (x - 40, 1010)])
        flor(x, 830, 52, c, 'laranja', 5)


def bolo():
    ceu(['pessego', 'creme'], [700], 23)
    for i in range(10):
        P(('rosa', 'turquesa', 'amarelo', 'roxo', 'verde')[i % 5], [(i * 100 + 8, 70), (i * 100 + 92, 70), (i * 100 + 50, 180)])
    R('marrom', 0, 55, 1000, 18)
    for cx, cy, c in ((130, 330, 'vermelho'), (230, 260, 'azul'), (820, 270, 'roxo'), (900, 360, 'verde'), (110, 480, 'amarelo'), (880, 510, 'rosa')):
        P('cinza', [(cx - 3, cy + 80), (cx + 3, cy + 80), (cx + 25, cy + 260), (cx + 19, cy + 260)])
        E(c, cx, cy, 68, 85)
        E('branco', cx - 24, cy - 30, 15, 24, 30)
    for x, c in ((370, 'azul'), (435, 'rosa'), (500, 'verde'), (565, 'roxo'), (630, 'vermelho')):
        R(c, x - 17, 385, 34, 105)
        R('branco', x - 17, 415, 34, 16)
        E('laranja', x, 350, 20, 34)
        E('amarelo', x, 360, 11, 18)
    for x, y, l, h, c, g in ((320, 490, 360, 170, 'rosa', 'branco'), (240, 660, 520, 190, 'lilas', 'creme'), (160, 850, 680, 220, 'turquesa', 'branco')):
        R(c, x, y, l, h)
        R(g, x, y, l, 34)
        n = int(l // 75)
        for i in range(n):
            E(g, x + (i + .5) * l / n, y + 38, l / n * .38, 26 + 12 * (i % 2))
        for i in range(n):
            E(('vermelho', 'ouro', 'verde')[i % 3], x + (i + .5) * l / n, y + h * .68, 22)
    R('cinza_claro', 110, 1070, 780, 40)
    P('cinza', [(400, 1110), (600, 1110), (660, 1170), (340, 1170)])
    faixa('vinho', 1180, 8, 90, 0)
    for i in range(11):
        E('branco', 50 + i * 90, 1190, 50, 34)
    for x, y, c, t in ((70, 1290, 'vermelho', 'amarelo'), (680, 1300, 'azul_escuro', 'rosa')):
        R(c, x, y, 190, 100)
        R(t, x + 78, y, 34, 100)
        R(t, x - 10, y - 25, 210, 30)
        for d in (-1, 1):
            E(t, x + 95 + d * 40, y - 45, 38, 20, d * 25)
    for x, c in ((380, 'rosa'), (540, 'roxo')):
        P('marrom', [(x - 50, 1300), (x + 50, 1300), (x + 36, 1385), (x - 36, 1385)])
        E(c, x, 1285, 60, 38)
        E('creme', x, 1255, 36, 24)
        E('vermelho', x, 1232, 16)


def espaco():
    ceu(['noite', 'azul_escuro', 'roxo'], [500, 950], 24)
    r = random.Random(31)
    for i in range(30):
        x = 60 + (i % 6) * 175 + r.uniform(-40, 40)
        y = 60 + (i // 6) * 200 + r.uniform(-50, 50)
        estrela(x, y, r.uniform(20, 34), r.choice(['amarelo', 'ouro', 'branco']))
    E('laranja', 210, 260, 130)
    for dy, c in ((-60, 'pessego'), (10, 'tijolo'), (70, 'pessego')):
        E(c, 210, 260 + dy, 105, 22)
    E('amarelo', 210, 280, 210, 34, -18)
    E('turquesa', 850, 450, 90)
    for dx, dy, rr in ((-30, -25, 32), (30, 20, 26), (-10, 45, 18)):
        E('verde', 850 + dx, 450 + dy, rr)
    E('cinza_claro', 830, 130, 70)
    for dx, dy, rr in ((-22, -18, 18), (25, 8, 14), (-8, 30, 11)):
        E('cinza', 830 + dx, 130 + dy, rr)
    for d in (-1, 1):
        P('vermelho', [(500 + d * 95, 700), (500 + d * 225, 930), (500 + d * 205, 1010), (500 + d * 85, 900)])
    for i, (c, l, h) in enumerate((('laranja', 85, 240), ('ouro', 58, 180), ('amarelo', 30, 115))):
        P(c, [(500 - l, 930), (500 + l, 930), (500 + l * .4, 930 + h * .6), (500, 930 + h), (500 - l * .4, 930 + h * .6)])
    E('branco', 500, 620, 140, 330)
    P('vermelho', [(398, 395), (450, 305), (500, 265), (550, 305), (602, 395)])
    for y, rr, c in ((500, 68, 'azul_claro'), (660, 55, 'azul_claro')):
        E('cinza_escuro', 500, y, rr + 18)
        E(c, 500, y, rr)
        E('branco', 500 - rr * .35, y - rr * .35, rr * .25)
    for y, c in ((775, 'vermelho'), (825, 'azul'), (875, 'vermelho')):
        R(c, 395, y, 210, 30)
    R('cinza_escuro', 420, 915, 160, 35)
    faixa('cinza', 1190, 40, 110, 2)
    faixa('cinza_claro', 1300, 30, 90, 5)
    for x, y, rx in ((120, 1240, 70), (330, 1350, 55), (720, 1250, 60), (900, 1340, 75), (540, 1330, 40)):
        E('cinza_escuro', x, y, rx, rx * .4)
        E('cinza', x, y + 6, rx * .65, rx * .22)
    E('verde_claro', 830, 1090, 55, 65)
    E('verde_claro', 830, 1000, 70, 50)
    for d in (-1, 1):
        E('marrom_escuro', 830 + d * 28, 1000, 18, 26, d * 25)
        P('verde', [(830 + d * 40, 960), (830 + d * 70, 915), (830 + d * 55, 965)])
        E('rosa', 830 + d * 72, 912, 16)
        E('verde', 830 + d * 75, 1085, 45, 16, d * 30)


def castelo():
    ceu(['azul_claro', 'ceu_palido', 'rosa_claro'], [280, 520], 25)
    nuvem(170, 150, 1.0, 'branco', 'ceu_palido')
    nuvem(800, 120, .9, 'branco', 'ceu_palido')
    for i, c in enumerate(('vermelho', 'laranja', 'amarelo', 'verde', 'azul', 'roxo')):
        rr = 520 - i * 40
        P(c, [(500 + math.cos(math.pi + math.pi * k / 30) * rr, 640 + math.sin(math.pi + math.pi * k / 30) * rr) for k in range(31)]
          + [(500 + math.cos(math.pi + math.pi * k / 30) * (rr - 40), 640 + math.sin(math.pi + math.pi * k / 30) * (rr - 40)) for k in range(30, -1, -1)])
    faixa('verde_claro', 870, 40, 130, 1)
    for x, y, l, h in ((150, 470, 150, 500), (700, 470, 150, 500), (320, 620, 360, 350), (415, 390, 170, 260)):
        R('creme', x, y, l, h)
        for i in range(int(h // 70)):
            for k in range(int(l // 90)):
                R('bege', x + 18 + k * 90 + (25 if i % 2 else 0), y + 30 + i * 70, 48, 26)
    for x, y, l, h, c in ((150, 470, 150, 190, 'roxo'), (700, 470, 150, 190, 'roxo'), (415, 390, 170, 210, 'rosa')):
        P(c, [(x - 30, y), (x + l / 2, y - h), (x + l + 30, y)])
        R('vinho', x + l / 2 - 5, y - h - 85, 10, 90)
        P('ouro', [(x + l / 2 + 5, y - h - 85), (x + l / 2 + 90, y - h - 62), (x + l / 2 + 5, y - h - 38)])
    for i in range(6):
        R('bege', 325 + i * 62, 580, 40, 45)
    for x, y in ((195, 540), (195, 720), (745, 540), (745, 720), (470, 450)):
        janela(x, y, 62, 90, 'amarelo', 'marrom')
    E('marrom_escuro', 500, 810, 88, 100)
    R('marrom_escuro', 412, 810, 176, 160)
    for x in (428, 480, 532):
        R('marrom', x, 760, 40, 210)
    P('areia', [(415, 970), (585, 970), (720, 1420), (280, 1420)])
    for i in range(6):
        E('bege', 500 + (35 if i % 2 else -35) * (1 + i * .15), 1010 + i * 70, 45 + i * 8, 20 + i * 3)
    for x, b, s in ((60, 1000, 1.0), (945, 1010, 1.05)):
        arvore(x, b, s, 'vermelho')
    faixa_y = 1180
    for x in (110, 890):
        E('turquesa', x, faixa_y, 150, 62)
        E('azul', x, faixa_y + 6, 100, 38)
    for x, y, c in ((90, 1310, 'rosa'), (215, 1350, 'roxo'), (320, 1100, 'vermelho'), (690, 1100, 'laranja'), (800, 1350, 'rosa'), (915, 1300, 'amarelo')):
        flor(x, y, 36, c, 'marrom' if c == 'amarelo' else 'amarelo', caule=False)


def sorveteria():
    ceu(['ceu_palido', 'azul_claro'], [420], 26)
    sol(860, 160, 62)
    nuvem(200, 140, .9, 'branco', 'ceu_palido')
    R('pessego', 120, 420, 760, 600)
    for i in range(8):
        c = 'rosa' if i % 2 == 0 else 'branco'
        P(c, [(150 + i * 87.5, 330), (150 + (i + 1) * 87.5, 330), (90 + (i + 1) * 102.5, 470), (90 + i * 102.5, 470)])
        E(c, 90 + (i + .5) * 102.5, 470, 51, 34)
    R('vinho', 250, 250, 500, 80)
    for x, c in ((300, 'amarelo'), (400, 'turquesa'), (500, 'verde_claro'), (600, 'ouro'), (700, 'lilas')):
        estrela(x, 290, 32, c)
    for x in (165, 615):
        janela(x, 560, 220, 210, 'azul_claro', 'marrom')
    R('turquesa', 425, 600, 150, 420)
    E('azul_claro', 500, 690, 48, 60)
    E('ouro', 555, 820, 14)
    for x, c1, c2 in ((225, 'rosa', 'verde_claro'), (700, 'lilas', 'amarelo')):
        P('areia', [(x - 55, 850), (x + 55, 850), (x, 990)])
        E(c1, x, 835, 62, 50)
        E(c2, x, 775, 48, 42)
        E('vermelho', x, 728, 18)
    faixa('cinza_claro', 1020, 4, 200, 0)
    for i in range(10):
        R('cinza', -10 + i * 105, 1045, 90, 55)
    faixa('cinza_escuro', 1130, 4, 200, 0)
    for i in range(6):
        R('amarelo', 20 + i * 175, 1340, 90, 26)
    E('vermelho', 330, 1210, 130, 55)
    P('vermelho', [(150, 1220), (500, 1220), (490, 1280), (160, 1280)])
    E('azul_claro', 300, 1195, 48, 32)
    E('azul_claro', 385, 1195, 30, 30)
    for x in (225, 430):
        E('marrom_escuro', x, 1282, 46)
        E('cinza_claro', x, 1282, 20)
    for x, b in ((55, 1000), (945, 1000)):
        arvore(x, b, .85, 'amarelo')
    for x, y, c in ((640, 1220, 'roxo'), (760, 1260, 'rosa'), (880, 1215, 'laranja')):
        flor(x, y, 40, c, 'amarelo')


def natal():
    ceu(['vinho', 'vermelho'], [820], 41)
    r = random.Random(41)
    for j in range(5):
        for i in range(6):
            if not (1 <= i <= 4 and j >= 1):
                E('branco', 80 + i * 170 + (50 if j % 2 else 0), 80 + j * 170 + r.uniform(-20, 20), 16, n=10)
    faixa('marrom', 1050, 4, 200, 0)
    for i in range(8):
        R('marrom_escuro', i * 135, 1060, 12, 360)
    R('marrom_escuro', 440, 960, 120, 120)
    for i, c in enumerate(('verde_escuro', 'verde', 'verde_escuro', 'verde')):
        y, l = 990 - i * 190, 350 - i * 62
        P(c, [(500 - l, y), (500 - l * .2, y - 290), (500 + l * .2, y - 290), (500 + l, y)])
    estrela(500, 160, 90, 'ouro')
    estrela(500, 160, 40, 'amarelo')
    for k, (x, y) in enumerate(((250, 940), (400, 900), (590, 915), (740, 945), (330, 750), (500, 720), (660, 760),
                                (380, 560), (540, 535), (640, 585), (450, 390), (560, 360))):
        c = ('vermelho', 'azul', 'ouro', 'rosa', 'turquesa')[k % 5]
        R('cinza', x - 9, y - 38, 18, 14)
        E(c, x, y, 32)
        E('branco', x - 10, y - 10, 9, n=10)
    for x, y, l, h, c, f in ((60, 1060, 230, 180, 'azul', 'amarelo'), (310, 1150, 170, 140, 'ouro', 'vermelho'),
                             (540, 1100, 200, 190, 'branco', 'verde'), (770, 1050, 180, 210, 'roxo', 'rosa')):
        R(c, x, y, l, h)
        R(f, x + l / 2 - 17, y, 34, h)
        R(f, x, y + h / 2 - 15, l, 30)
        for d in (-1, 1):
            E(f, x + l / 2 + d * 36, y - 20, 36, 19, d * 25)
    for x, c in ((110, 'vermelho'), (890, 'verde')):
        P(c, [(x - 45, 480), (x + 25, 480), (x + 25, 610), (x + 75, 660), (x + 30, 705), (x - 45, 640)])
        R('branco', x - 55, 450, 90, 45)


def neve():
    ceu(['noite', 'azul_escuro', 'azul'], [330, 620], 42)
    E('amarelo', 830, 170, 75)
    E('creme', 805, 150, 20)
    r = random.Random(42)
    for i in range(36):
        x = 60 + (i % 6) * 175 + r.uniform(-45, 45)
        y = 60 + (i // 6) * 120 + r.uniform(-40, 40)
        if math.hypot(x - 830, y - 170) > 120:
            estrela(x, y, 19, 'branco')
    faixa('ceu_palido', 860, 50, 150, 1)
    faixa('branco', 1010, 30, 120, 3)
    for x, b, s in ((90, 950, 1.3), (200, 990, .9), (910, 940, 1.25), (800, 985, .8)):
        pinheiro(x, b, s)
    casa(640, 830, 190, 160, 'tijolo', 'branco', 'ceu_palido', vidro='amarelo')
    E('cinza_claro', 390, 1110, 185, 170)
    E('branco', 390, 1110, 165, 152)
    E('cinza_claro', 390, 880, 135, 120)
    E('branco', 390, 880, 118, 104)
    E('cinza_claro', 390, 690, 100)
    E('branco', 390, 690, 86)
    R('marrom_escuro', 315, 530, 150, 90)
    R('vermelho', 315, 580, 150, 28)
    R('marrom_escuro', 280, 612, 220, 24)
    for x in (355, 425):
        E('marrom_escuro', x, 668, 13, n=12)
    P('laranja', [(385, 690), (490, 715), (385, 722)])
    for i in range(5):
        E('marrom_escuro', 345 + i * 22, 737 + (8 if 0 < i < 4 else 0) + (6 if i == 2 else 0), 8, n=10)
    R('vermelho', 295, 765, 190, 40)
    P('verde', [(440, 800), (500, 800), (520, 940), (460, 945)])
    for y in (850, 910, 1040, 1100, 1160):
        E('azul_escuro', 390, y, 17, n=12)
    for d in (-1, 1):
        P('marrom', [(390 + d * 115, 860), (390 + d * 260, 760), (390 + d * 268, 778), (390 + d * 120, 885)])
        P('marrom', [(390 + d * 225, 785), (390 + d * 225, 720), (390 + d * 240, 720), (390 + d * 242, 780)])
    for x, y, c, f in ((680, 1180, 'vermelho', 'ouro'), (820, 1230, 'verde', 'vermelho'), (90, 1230, 'roxo', 'amarelo')):
        R(c, x, y, 120, 100)
        R(f, x + 47, y, 26, 100)
        R(f, x - 6, y - 16, 132, 26)
    faixa('ceu_palido', 1350, 14, 80, 2)


def fogos(cx, cy, r, c1, c2, n=10):
    for i in range(n):
        a = 2 * math.pi * i / n
        ux, uy = math.cos(a), math.sin(a)
        E(c1, cx + ux * r * .68, cy + uy * r * .68, r * .3, r * .09, math.degrees(a), 14)
        E(c2, cx + ux * r * 1.14, cy + uy * r * 1.14, r * .09, n=10)
    estrela(cx, cy, r * .3, c2)


def reveillon():
    ceu(['noite', 'azul_escuro', 'roxo'], [430, 700], 43)
    fogos(260, 260, 170, 'rosa', 'amarelo', 12)
    fogos(720, 190, 140, 'turquesa', 'branco')
    fogos(600, 500, 120, 'ouro', 'laranja')
    fogos(170, 620, 95, 'verde_claro', 'verde', 8)
    fogos(875, 560, 95, 'vermelho', 'rosa_claro', 8)
    r = random.Random(43)
    for i, (x, l, h) in enumerate(((0, 130, 260), (135, 110, 340), (250, 150, 220), (405, 100, 300),
                                   (510, 160, 240), (675, 110, 360), (790, 90, 200), (885, 130, 290))):
        c = ('cinza_escuro', 'vinho', 'azul', 'marrom_escuro')[i % 4]
        y = 1040 - h
        R(c, x, y, l, h)
        for j in range(int((h - 30) // 75)):
            for k in range(2):
                R(r.choice(('amarelo', 'ouro', 'ceu_palido')), x + 18 + k * (l - 66), y + 25 + j * 75, 30, 38)
    faixa('azul_escuro', 1040, 8, 90, 0)
    faixa('azul', 1180, 14, 70, 2)
    for k, c in enumerate(('amarelo', 'rosa', 'turquesa', 'ouro', 'rosa_claro', 'laranja', 'amarelo', 'turquesa')):
        E(c, 80 + k * 120, 1110 + (k % 3) * 28, 42, 13)
    faixa('areia', 1270, 16, 120, 4)
    for x, c in ((180, 'ouro'), (760, 'cinza_claro')):
        P(c, [(x - 55, 1190), (x + 55, 1190), (x + 8, 1290), (x - 8, 1290)])
        E('amarelo', x, 1192, 55, 16)
        R(c, x - 6, 1285, 12, 75)
        E(c, x, 1365, 50, 14)
        for dx, dy, rr in ((-20, -35, 13), (18, -65, 10), (-5, -95, 8)):
            E('branco', x + dx, 1190 + dy, rr, n=10)
    for i, x in enumerate((330, 430, 530, 630)):
        estrela(x, 1340, 42, ('ouro', 'branco')[i % 2])


def cachorro():
    ceu(['azul_claro', 'ceu_palido'], [330], 44)
    sol(150, 170, 65)
    nuvem(720, 190, 1.2, 'branco', 'ceu_palido')
    faixa('verde_claro', 760, 40, 160, 2)
    faixa('verde', 1080, 30, 120, 0)
    cerca(0, 1000, 690, 130, 70)
    E('marrom', 690, 1030, 110, 50, -35)
    E('creme', 770, 965, 42, 30, -35)
    E('ouro', 500, 1000, 190, 210)
    E('creme', 500, 1040, 105, 145)
    for d in (-1, 1):
        E('ouro', 500 + d * 140, 1130, 85, 90)
        E('creme', 500 + d * 80, 1200, 68, 45)
        for k in (-22, 8):
            R('marrom', 500 + d * 80 + k, 1195, 12, 40)
    E('ouro', 500, 640, 210, 190)
    for d in (-1, 1):
        E('marrom', 500 + d * 215, 645, 75, 160, -d * 22)
        E('tijolo', 500 + d * 222, 665, 38, 105, -d * 22)
    E('creme', 500, 730, 125, 95)
    for d in (-1, 1):
        E('branco', 500 + d * 82, 590, 40, 46)
        E('marrom_escuro', 500 + d * 78, 598, 26, 30)
        E('branco', 500 + d * 68, 585, 9, n=10)
        E('marrom', 500 + d * 85, 525, 45, 12, d * 15)
    E('marrom_escuro', 500, 690, 45, 32)
    E('vinho', 500, 775, 62, 30)
    E('rosa', 500, 800, 38, 45)
    R('vermelho', 375, 835, 250, 40)
    E('amarelo', 500, 890, 34)
    E('azul', 190, 1210, 90, 90)
    E('branco', 190, 1210, 90, 28, -25)
    E('amarelo', 190, 1210, 26)
    E('turquesa', 830, 1230, 105, 42)
    for x, y in ((790, 1205), (830, 1195), (870, 1207), (815, 1218), (852, 1220)):
        E('marrom', x, y, 20, n=10)
    for x, y, c in ((70, 1000, 'rosa'), (930, 990, 'roxo'), (80, 1330, 'vermelho'), (300, 1340, 'branco'), (660, 1345, 'lilas'), (920, 1340, 'laranja')):
        flor(x, y, 34, c, 'amarelo', caule=False)


def cachoeira():
    ceu(['azul', 'azul_claro', 'ceu_palido'], [180, 330], 45)
    sol(830, 140, 55)
    nuvem(240, 130, .9, 'branco', 'ceu_palido')
    P('cinza', [(-20, 420), (240, 250), (400, 440), (400, 1000), (-20, 1000)])
    P('cinza', [(1020, 400), (760, 260), (600, 440), (600, 1000), (1020, 1000)])
    for x, y, rx in ((90, 520, 80), (290, 640, 70), (130, 780, 90), (320, 880, 60), (880, 540, 85), (690, 660, 65), (860, 790, 75), (680, 890, 70)):
        E('cinza_escuro', x, y, rx, rx * .45, n=11)
    for i, c in enumerate(('azul_claro', 'ceu_palido', 'turquesa', 'azul_claro', 'ceu_palido', 'turquesa')):
        R(c, 380 + i * 40, 420, 40, 600)
    for x in (400, 470, 540, 600):
        E('branco', x, 560 + (x % 3) * 70, 9, 70)
    faixa('turquesa', 990, 22, 90, 1)
    faixa('azul', 1090, 20, 70, 3)
    for x, y, rr in ((390, 1000, 55), (460, 985, 70), (545, 995, 62), (610, 1010, 45)):
        E('branco', x, y, rr, rr * .6)
    for x, b, s in ((60, 440, .8), (170, 340, .9), (320, 390, .7), (700, 370, .75), (830, 340, .95), (950, 420, .8)):
        pinheiro(x, b, s)
    for x, s in ((80, 1.1), (925, 1.15)):
        arvore(x, 1120, s, 'rosa')
    for x, y in ((250, 1150), (680, 1180), (800, 1110)):
        E('verde', x, y, 68, 26)
        flor(x, y - 16, 27, 'rosa_claro', 'amarelo', 7, caule=False)
    faixa('verde_claro', 1250, 30, 110, 2)
    faixa('verde_escuro', 1345, 18, 90, 5)
    borboleta(500, 800, .9, 'laranja', 'amarelo')
    borboleta(210, 600, .7, 'roxo', 'rosa')
    for i, c in enumerate(('vermelho', 'amarelo', 'roxo', 'branco', 'laranja')):
        flor(120 + i * 190, 1305, 36, c, 'marrom', caule=False)


def savana():
    ceu(['laranja', 'pessego', 'amarelo'], [300, 560], 46)
    sol(780, 420, 90, 12)
    faixa('areia', 800, 40, 170, 1)
    faixa('ouro', 1060, 26, 120, 3)
    for x, s in ((130, 1.0), (890, .8)):
        P('marrom', [(x - 25 * s, 830), (x - 8 * s, 600), (x + 8 * s, 600), (x + 25 * s, 830)])
        for dx, dy, rx, c in ((-70, 600, 100, 'verde_escuro'), (70, 605, 100, 'verde_escuro'), (0, 555, 130, 'verde')):
            E(c, x + dx * s, dy, rx * s, 45 * s)
    # girafa
    for x in (170, 230, 300, 360):
        R('ouro', x, 940, 30, 220)
        R('marrom_escuro', x, 1160, 30, 30)
    P('amarelo', [(300, 900), (350, 480), (420, 480), (400, 900)])
    E('amarelo', 270, 920, 140, 90)
    E('amarelo', 420, 465, 80, 52, 15)
    E('creme', 478, 490, 36, 30)
    for x in (375, 420):
        R('marrom', x, 370, 14, 60)
        E('marrom_escuro', x + 7, 368, 17)
    E('marrom_escuro', 430, 450, 11, n=10)
    for x, y, rr in ((200, 900, 27), (270, 950, 32), (335, 890, 25), (355, 800, 20), (368, 700, 19), (380, 600, 18), (390, 525, 15)):
        E('marrom', x, y, rr, n=9)
    # leão
    E('ouro', 720, 1150, 150, 110)
    E('tijolo', 640, 1000, 150)
    for i in range(14):
        a = 2 * math.pi * i / 14
        E('marrom', 640 + math.cos(a) * 140, 1000 + math.sin(a) * 140, 50, 34, math.degrees(a))
    for d in (-1, 1):
        E('ouro', 640 + d * 85, 905, 36)
        E('rosa', 640 + d * 85, 905, 17)
    E('amarelo', 640, 1010, 100, 105)
    for d in (-1, 1):
        E('branco', 640 + d * 40, 975, 22, 25)
        E('marrom_escuro', 640 + d * 38, 980, 13, 16)
    E('creme', 640, 1060, 55, 40)
    E('marrom_escuro', 640, 1040, 24, 17)
    for x in (610, 720, 820):
        E('amarelo', x, 1240, 48, 32)
    E('marrom', 885, 1120, 20, 90, 30)
    E('marrom_escuro', 935, 1040, 30, 38, 30)
    for x, y in ((60, 1230), (190, 1310), (380, 1270), (520, 1340), (700, 1330), (900, 1290)):
        for d in (-30, 0, 30):
            E('verde' if d else 'verde_claro', x + d * .8, y, 12, 48, d)


# ---------- arte adulta (série em sequência) ----------
def gota(c, x, y, ang, ini, fim, larg, n=16):
    """pétala/pena: nasce a `ini` de (x, y) na direção `ang` e vai até `fim`."""
    a = math.radians(ang)
    ux, uy = math.cos(a), math.sin(a)
    lado = []
    for i in range(n + 1):
        t = i / n
        d = ini + (fim - ini) * t
        l = larg * math.sin(math.pi * t ** 1.25) ** .8
        lado.append((d, l))
    P(c, [(x + ux * d - uy * l, y + uy * d + ux * l) for d, l in lado]
      + [(x + ux * d + uy * l, y + uy * d - ux * l) for d, l in reversed(lado[1:-1])])


def rosacea(x, y, r, cores, n=8, giro=0):
    """flor de várias camadas, cada camada num tom."""
    for k, c in enumerate(cores):
        rr = r * (1 - k * .24)
        for i in range(n):
            gota(c, x, y, giro + k * 180 / n + i * 360 / n, 0, rr, rr * .34)
    E('ouro', x, y, r * .16)
    E('marrom', x, y, r * .075, n=12)


def pavao():
    cx, cy = 500, 560
    # vitral ao fundo
    R('noite', -20, -20, W + 40, H + 40)
    fatias, raios = 20, (1250, 900, 720, 560)
    for j, rr in enumerate(raios):
        for i in range(fatias):
            a, b = 2 * math.pi * i / fatias, 2 * math.pi * (i + 1) / fatias
            P((('noite', 'azul_escuro'), ('roxo', 'azul_escuro'), ('vinho', 'roxo'), ('lilas', 'rosa_claro'))[j][i % 2],
              [(cx, cy)] + [(cx + math.cos(a + (b - a) * k / 4) * rr, cy + math.sin(a + (b - a) * k / 4) * rr) for k in range(5)])
    # leque de penas
    for fileira, (qtd, comp, larg, de, ate) in enumerate(((13, 520, 68, 152, 388), (12, 400, 58, 160, 380), (9, 275, 50, 165, 375))):
        for i in range(qtd):
            g = de + (ate - de) * i / (qtd - 1)
            a = math.radians(g)
            ux, uy = math.cos(a), math.sin(a)
            gota('verde_escuro' if fileira != 1 else 'turquesa', cx, cy + 90, g, 60, comp, larg)
            gota('verde' if fileira != 1 else 'verde_escuro', cx, cy + 90, g, comp * .45, comp - 14, larg * .72)
            ex, ey = cx + ux * (comp - larg * 1.05), cy + 90 + uy * (comp - larg * 1.05)
            E('ouro', ex, ey, larg * .74, larg * .56, g)
            E('turquesa', ex - ux * 3, ey - uy * 3, larg * .53, larg * .41, g)
            E('azul_escuro', ex - ux * 6, ey - uy * 6, larg * .32, larg * .27, g)
            E('noite', ex - ux * 9, ey - uy * 9, larg * .14, larg * .13, g, 12)
            gota('amarelo', cx, cy + 90, g, comp * .38, comp * .62, larg * .14)
    # corpo e pescoço
    E('azul_escuro', 500, 770, 105, 175)
    P('azul', [(455, 690), (470, 560), (462, 450), (480, 395), (525, 395), (540, 440), (512, 520), (530, 600), (548, 690)])
    for j in range(6):
        for i in range(4 + j % 2):
            x = 500 - (1.5 + (j % 2) * .5) * 44 + i * 44
            E(('turquesa', 'azul', 'turquesa')[j % 3], x, 672 + j * 38, 21, 25)
            E('azul_escuro', x, 666 + j * 38, 10, 12, n=12)
    for i, c in enumerate(('turquesa', 'azul_claro', 'turquesa', 'azul_claro', 'turquesa')):
        E(c, 500 + (i % 2) * 6, 455 + i * 34, 24, 13, -18)
    for g, l in ((-130, 120), (-110, 140), (-90, 150), (-70, 140), (-50, 120)):
        a = math.radians(g)
        gota('ouro', 500, 372, g, 30, l - 22, 7)
        E('turquesa', 500 + math.cos(a) * l, 372 + math.sin(a) * l, 17)
        E('noite', 500 + math.cos(a) * l, 372 + math.sin(a) * l, 8, n=12)
    E('azul', 500, 385, 52, 46)
    E('branco', 512, 368, 30, 8, -8)
    E('branco', 514, 397, 26, 6, 10)
    E('noite', 514, 382, 17, 9)
    E('ouro', 517, 381, 6, n=10)
    P('ouro', [(545, 372), (612, 402), (543, 402)])
    P('laranja', [(545, 396), (600, 401), (540, 414)])
    # galho e flores
    faixa('marrom_escuro', 950, 14, 120, 1.2, 1010)
    for x, g in ((60, -40), (190, 215), (300, 130), (700, 50), (810, -35), (940, 220)):
        for k in (-28, 28):
            gota('verde', x, 1000, g + k, 30, 190, 44)
            gota('verde_claro', x, 1000, g + k, 55, 160, 15)
    for d in (-1, 1):
        for i in range(7):
            gota(('turquesa', 'azul', 'verde')[i % 3], 500 + d * 45, 930, 90 + d * (8 + i * 6), 30, 440 - i * 28, 24)
            x = 500 + d * 45 + math.cos(math.radians(90 + d * (8 + i * 6))) * (370 - i * 26)
            y = 930 + math.sin(math.radians(90 + d * (8 + i * 6))) * (370 - i * 26)
            E('ouro', x, y, 20, 25)
            E('azul_escuro', x, y, 10, 13, n=12)
    rosacea(150, 1090, 175, ('vinho', 'vermelho', 'rosa', 'rosa_claro'), 9)
    rosacea(850, 1085, 175, ('roxo', 'lilas', 'rosa', 'rosa_claro'), 9, 20)
    rosacea(335, 1275, 135, ('laranja', 'ouro', 'amarelo', 'creme'), 10)
    rosacea(680, 1290, 140, ('vinho', 'rosa', 'pessego', 'creme'), 10, 15)
    rosacea(500, 1140, 95, ('azul_escuro', 'azul', 'azul_claro'), 8)
    rosacea(40, 1330, 110, ('roxo', 'lilas', 'creme'), 8)
    rosacea(965, 1335, 110, ('laranja', 'pessego', 'creme'), 8)
    for d in (-1, 1):
        P('rosa', [(500 + d * 20, 935), (500 + d * 62, 935), (500 + d * 40, 965)])
    # moldura
    for i in range(20):
        x = 25 + i * 50
        P('ouro', [(x, 0), (x + 25, 25), (x, 50), (x - 25, 25)])
        E('vinho', x, 25, 9, n=12)


def casa_vale():
    """Casa de campo ao entardecer, com vale, montanhas, vila e riacho (arte adulta, detalhada)."""
    r = random.Random(27)

    def fofo(c, cx, cy, rx, ry, n=9, f=.13, rot=0):
        pts = []
        for i in range(n * 5):
            t = 2 * math.pi * i / (n * 5)
            k = 1 - f + f * 1.8 * abs(math.sin(t * n / 2))
            pts.append((cx + rx * k * math.cos(t + rot), cy + ry * k * math.sin(t + rot)))
        P(c, pts)

    def fita(c, topo, base, x0=-20, x1=W + 20, passo=16):
        xs = list(range(x0, x1 + passo, passo))
        P(c, [(x, topo(x)) for x in xs] + [(x, base(x)) for x in reversed(xs)])

    # céu em faixas e nuvens alongadas
    for i, c in enumerate(('ceu_noite', 'ceu_roxo', 'ceu_lilas', 'ceu_rosa', 'ceu_coral', 'ceu_pessego', 'ceu_ouro', 'ceu_creme')):
        y = -20 if i == 0 else i * 66
        faixa(c, y, 0 if i == 0 else 16, 120 + 9 * i, i * 1.7)
    for cx, cy, l, h, c1, c2 in ((170, 75, 190, 26, 'ceu_lilas', 'ceu_rosa'), (700, 60, 230, 30, 'ceu_lilas', 'ceu_rosa'),
                                 (430, 150, 210, 28, 'ceu_rosa', 'ceu_pessego'), (890, 185, 170, 26, 'ceu_coral', 'ceu_ouro'),
                                 (110, 245, 200, 30, 'ceu_coral', 'ceu_ouro'), (640, 270, 190, 24, 'ceu_pessego', 'ceu_creme')):
        fofo(c1, cx, cy, l, h, 11, .22)
        fofo(c2, cx + l * .12, cy + h * .34, l * .66, h * .55, 8, .2)
        fofo('creme', cx - l * .2, cy + h * .45, l * .3, h * .28, 5, .15)
    for k, c in enumerate(('ceu_creme', 'ouro', 'amarelo', 'branco')):
        E(c, 275, 385, 118 - 27 * k, n=40)

    # montanhas com faces de luz, sombra e neve
    def monte(cx, topo, l, base, luz, sombra):
        e, d = (cx - l, base), (cx + l, base)
        P(luz, [e, (cx - l * .55, topo + (base - topo) * .48), (cx - l * .38, topo + (base - topo) * .42), (cx, topo), d])
        P(sombra, [(cx, topo), (cx + l * .35, topo + (base - topo) * .38), (cx + l * .5, topo + (base - topo) * .36), d,
                   (cx + l * .12, base), (cx + l * .2, topo + (base - topo) * .7), (cx - l * .04, topo + (base - topo) * .42)])
        h = base - topo
        P('neve', [(cx, topo), (cx + l * .23, topo + h * .25), (cx + l * .1, topo + h * .22), (cx + l * .06, topo + h * .36),
                   (cx - l * .05, topo + h * .24), (cx - l * .14, topo + h * .34), (cx - l * .23, topo + h * .25)])
        P('neve_sombra', [(cx, topo), (cx + l * .23, topo + h * .25), (cx + l * .1, topo + h * .22), (cx + l * .06, topo + h * .36), (cx + l * .01, topo + h * .2)])

    monte(120, 350, 260, 580, 'monte_longe', 'monte_longe2')
    monte(870, 330, 280, 590, 'monte_longe', 'monte_longe2')
    monte(560, 300, 330, 600, 'monte', 'monte_sombra')
    faixa('nevoa', 520, 12, 90, 1)

    # floresta ao fundo
    for linha, (y, cores, s) in enumerate(((538, ('mata_longe', 'monte_sombra'), 24), (566, ('mata', 'mata_escura'), 28))):
        faixa(cores[0], y + 14, 9, 130, linha * 2)
        x = -10 + linha * 17
        while x < W + 20:
            yy = y + 9 * math.sin(x / 130 + linha * 2) + r.uniform(-6, 8)
            c = cores[r.randrange(2)]
            if r.random() < .5:
                P(c, [(x - s * .7, yy + s), (x, yy - s * 1.2), (x + s * .7, yy + s)])
            else:
                fofo(c, x, yy, s * .75, s, 6, .14)
            x += s * 1.45

    # campos em curvas
    faixa('campo_claro', 610, 14, 150, .5)
    for k, c in enumerate(('campo', 'campo_palha', 'campo_oliva', 'campo_claro', 'campo', 'campo_palha', 'campo_oliva')):
        faixa(c, 640 + k * 34, 14 + k * 2, 150 - k * 7, .5 + k * .45)
    faixa('grama', 860, 20, 170, 2.4)

    # vila: casinhas e igreja
    def casinha(x, y, w, h, parede, tel, tel2):
        R(parede, x, y, w, h)
        P(tel, [(x - 9, y + 3), (x + w * .28, y - h * .7), (x + w * .72, y - h * .7), (x + w + 9, y + 3)])
        P(tel2, [(x + w * .72, y - h * .7), (x + w + 9, y + 3), (x + w * .62, y + 3)])
        R('janela_luz', x + w * .12, y + h * .25, w * .22, h * .4)
        R('janela_luz', x + w * .66, y + h * .25, w * .22, h * .4)
        R('madeira_escura', x + w * .41, y + h * .4, w * .2, h * .6)

    R('parede_creme', 790, 600, 96, 74)
    P('telha_azul', [(780, 604), (810, 560), (868, 560), (896, 604)])
    R('parede_sombra', 850, 528, 44, 146)
    P('telha_azul_escura', [(843, 532), (872, 446), (901, 532)])
    R('ouro', 867, 424, 10, 24)
    E('janela_luz', 872, 562, 13, n=14)
    for x in (802, 830):
        R('janela_luz', x, 624, 16, 30)
    casinha(700, 650, 74, 46, 'parede_rosa', 'telha', 'telha_escura')
    casinha(912, 656, 66, 44, 'parede_creme', 'telha_escura', 'telha')
    casinha(60, 626, 70, 44, 'parede_creme', 'telha', 'telha_escura')
    casinha(150, 646, 60, 40, 'parede_azul', 'telha_azul', 'telha_azul_escura')
    for x, y, s in ((30, 675, 30), (232, 668, 26), (680, 690, 22), (795, 690, 26), (990, 690, 30), (760, 660, 18)):
        R('madeira', x - 4, y, 8, s)
        fofo('mata', x, y - s * .3, s * .8, s, 7)
        fofo('folha_clara', x - s * .2, y - s * .55, s * .45, s * .5, 5)

    # árvore grande à direita (tronco antes da casa)
    def copa(cx, cy, rx, ry, c1, c2, c3):
        fofo(c1, cx, cy, rx, ry, 12, .12)
        fofo(c2, cx - rx * .18, cy - ry * .2, rx * .62, ry * .58, 9, .15)
        fofo(c3, cx - rx * .3, cy - ry * .36, rx * .3, ry * .27, 6, .16)

    P('madeira_escura', [(848, 1010), (876, 900), (866, 770), (905, 800), (932, 735), (940, 830), (920, 900), (945, 1010)])
    P('madeira', [(866, 1008), (886, 900), (884, 810), (900, 830), (904, 920), (896, 1008)])
    for cx, cy, rx, ry, cs in ((965, 730, 95, 90, ('outono_vinho', 'outono', 'outono_claro')),
                               (840, 735, 90, 85, ('outono', 'outono_claro', 'ouro')),
                               (915, 650, 105, 90, ('outono', 'outono_claro', 'ouro')),
                               (975, 835, 70, 65, ('outono_vinho', 'outono', 'outono_claro')),
                               (830, 825, 62, 56, ('outono_vinho', 'outono', 'outono_claro'))):
        copa(cx, cy, rx, ry, *cs)

    # ciprestes à esquerda
    for x, base, h in ((62, 1000, 250), (130, 985, 185)):
        fofo('mata_escura', x, base - h / 2, h * .15, h / 2, 14, .1)
        fofo('mata', x - h * .03, base - h * .55, h * .085, h * .36, 11, .12)
        fofo('folha_clara', x - h * .05, base - h * .62, h * .035, h * .2, 7, .14)

    # casa principal
    def tijolos(x, y, w, h, a, b, c, fw=34, fh=22):
        R(c, x, y, w, h)
        j = 0
        yy = y
        while yy < y + h - 8:
            xx = x - (fw / 2 if j % 2 else 0)
            while xx < x + w:
                x0, x1 = max(x, xx), min(x + w, xx + fw)
                if x1 - x0 > 13:
                    R(a if r.random() < .6 else b, x0, yy, x1 - x0, min(fh, y + h - yy))
                xx += fw
            yy += fh
            j += 1

    def escamas(yt, yb, xt0, xt1, xb0, xb1, cores, fileiras, fundo):
        P(fundo, [(xt0, yt), (xt1, yt), (xb1, yb), (xb0, yb)])
        hf = (yb - yt) / fileiras
        for i in reversed(range(fileiras)):
            t_ = (i + 1) / fileiras
            a, b = xt0 + (xb0 - xt0) * t_, xt1 + (xb1 - xt1) * t_
            n = max(1, int((b - a) / 36))
            lw = (b - a) / n
            for k in range(n):
                x = a + k * lw
                y = yt + i * hf - 8
                P(cores[(k + i * 2 + (k * i) % 3) % len(cores)],
                  [(x, y), (x + lw, y), (x + lw, y + hf), (x + lw * .72, y + hf + 8),
                   (x + lw * .28, y + hf + 8), (x, y + hf)])

    def vidraca(x, y, w, h, flores=True, venezianas=True):
        if venezianas:
            for vx in (x - w * .42 - 8, x + w + 8):
                R('veneziana', vx, y - 4, w * .42, h + 8)
                for q in range(2):
                    R('veneziana_clara', vx + 6, y + 4 + q * h / 2, w * .42 - 12, h / 2 - 12)
        R('moldura', x - 7, y - 7, w + 14, h + 14)
        for i in range(2):
            for j in range(2):
                R(('janela_luz', 'janela_clara')[(i + j) % 2], x + i * w / 2 + 2, y + j * h / 2 + 2, w / 2 - 4, h / 2 - 4)
        if flores:
            R('madeira', x - 12, y + h + 8, w + 24, 22)
            for k in range(5):
                fx = x - 2 + k * (w + 4) / 4
                fofo('folha_clara', fx, y + h + 8, 15, 12, 5)
                E(('flor_vermelha', 'flor_rosa', 'flor_branca')[k % 3], fx, y + h + 2, 9, n=10)

    # chaminé e fumaça
    for x, y, rx, ry in ((640, 620, 34, 22), (668, 578, 44, 28), (712, 534, 56, 32)):
        fofo('nevoa', x, y, rx, ry, 7, .16)
        fofo('branco', x - rx * .2, y - ry * .2, rx * .55, ry * .5, 5, .14)
    tijolos(592, 650, 66, 150, 'pedra', 'pedra_clara', 'pedra_escura', 30, 24)
    R('pedra_escura', 582, 636, 86, 20)

    # ala direita
    tijolos(618, 850, 190, 150, 'parede_creme', 'parede_luz', 'parede_sombra', 46, 26)
    escamas(752, 862, 600, 778, 600, 838, ('telha', 'telha_escura', 'telha_clara'), 5, 'telha_sombra')
    vidraca(678, 892, 70, 66)

    # corpo principal
    tijolos(212, 820, 408, 180, 'parede_creme', 'parede_luz', 'parede_sombra', 50, 27)
    P('parede_luz', [(212, 822), (416, 660), (620, 822)])
    escamas(668, 830, 318, 514, 178, 654, ('telha', 'telha_escura', 'telha_clara'), 8, 'telha_sombra')
    P('madeira_escura', [(174, 830), (318, 660), (514, 660), (658, 830), (640, 840), (505, 678), (327, 678), (192, 840)])
    R('madeira_escura', 310, 650, 212, 18)
    # água-furtada
    for cx in (318, 514):
        R('parede_creme', cx - 50, 712, 100, 74)
        P('telha_sombra', [(cx - 70, 722), (cx, 660), (cx + 70, 722)])
        P('telha_azul', [(cx - 46, 716), (cx, 678), (cx + 46, 716)])
        vidraca(cx - 27, 724, 54, 50, flores=False, venezianas=False)
    E('moldura', 416, 748, 30, n=24)
    for k in range(4):
        a = k * math.pi / 2
        P('janela_luz' if k % 2 else 'janela_clara', [(416, 748)] + [(416 + 24 * math.cos(a + t * math.pi / 8), 748 + 24 * math.sin(a + t * math.pi / 8)) for t in range(5)])
    vidraca(272, 868, 66, 70)
    vidraca(494, 868, 66, 70)
    # porta com arco e varanda
    E('pedra', 416, 894, 52, 46)
    R('pedra', 364, 892, 104, 108)
    E('porta_escura', 416, 896, 40, 36)
    R('porta_escura', 376, 896, 80, 104)
    for k in range(3):
        R('porta', 380 + k * 25, 900, 22, 96)
    R('janela_luz', 394, 872, 44, 22)
    E('ouro', 440, 952, 8, n=10)
    for x in (352, 468):
        R('madeira_escura', x + 2, 850, 8, 16)
        E('ouro', x + 6, 878, 13, 17, n=12)
    for k, c in enumerate(('pedra_escura', 'pedra', 'pedra_clara')):
        R(c, 356 - k * 16, 998 + k * 17, 120 + k * 32, 17)

    # jardim
    faixa('grama', 1038, 8, 120, 1.1)
    faixa('grama_clara', 1062, 14, 90, .2)
    for x in (190, 235, 285, 560, 610, 665, 730, 790, 225, 590):
        fofo('mata', x, 1000 + r.uniform(-4, 14), 36, 30, 8)
        fofo('folha_clara', x - 7, 992 + r.uniform(-4, 10), 20, 17, 6)
        for k in range(3):
            E(('flor_vermelha', 'flor_rosa', 'flor_roxa', 'flor_branca')[r.randrange(4)], x - 18 + k * 18, 1004 + r.uniform(-14, 14), 9, n=10)
    # cerca
    for a, b in ((-10, 300), (540, 1010)):
        R('cerca_sombra', a, 1058, b - a, 12)
        R('cerca_sombra', a, 1088, b - a, 12)
        for x in range(a + 8, b - 14, 36):
            P('cerca', [(x, 1048), (x + 9, 1034), (x + 18, 1048), (x + 18, 1112), (x, 1112)])
    # caminho de pedras
    P('terra', [(376, 1048), (456, 1048), (480, 1110), (560, 1175), (540, 1215), (350, 1215), (390, 1150), (400, 1100)])
    for y, xs, rx in ((1066, (396, 434), 18), (1098, (422, 458), 19), (1132, (420, 464, 506), 21), (1168, (414, 464, 518), 24), (1199, (384, 440, 500), 27)):
        for x in xs:
            E(('pedra', 'pedra_clara')[r.randrange(2)], x + r.uniform(-4, 4), y, rx, 13, r.uniform(-12, 12), 14)

    # riacho com reflexos, margens e ponte
    fita('terra_escura', lambda x: 1202 + 16 * math.sin(x / 140), lambda x: H + 20)
    fita('agua', lambda x: 1222 + 16 * math.sin(x / 140), lambda x: H + 20)
    fita('agua_funda', lambda x: 1300 + 18 * math.sin(x / 110 + 2), lambda x: H + 20)
    for i in range(38):
        x = 40 + (i * 263) % 940
        y = 1250 + (i * 47) % 140
        E(('agua_clara', 'ceu_rosa', 'agua_clara', 'ceu_ouro', 'ceu_lilas')[i % 5], x, y, r.uniform(32, 62), 9, 0, 16)
    for x in range(12, 1000, 58):
        y = 1205 + 16 * math.sin(x / 140)
        if 330 < x < 580:
            continue
        E(('pedra', 'pedra_clara', 'pedra_escura')[r.randrange(3)], x, y + 8, r.uniform(22, 30), r.uniform(14, 18), 0, 12)
    # ponte de madeira em arco
    arco = lambda x: 1212 - 38 * math.sin(math.pi * (x - 300) / 330)
    fita('madeira_escura', arco, lambda x: arco(x) + 44, 300, 630, 15)
    for k in range(11):
        x = 303 + k * 30
        P('madeira' if k % 2 else 'madeira_clara', [(x, arco(x) + 6), (x + 26, arco(x + 26) + 6), (x + 26, arco(x + 26) + 30), (x, arco(x) + 30)])
    for k in range(6):
        x = 306 + k * 62
        R('madeira', x, arco(x) - 48, 14, 54)
        E('madeira_clara', x + 7, arco(x) - 50, 11, n=10)
    fita('madeira_clara', lambda x: arco(x) - 40, lambda x: arco(x) - 26, 306, 626, 16)

    # primeiro plano: tufos de folhas, flores e juncos
    for cx, cy in ((35, 1150), (115, 1175), (195, 1158), (700, 1160), (790, 1178), (880, 1150), (965, 1172), (270, 1178), (625, 1170)):
        fofo('mata', cx, cy, 55, 34, 9)
        fofo('grama_clara', cx - 10, cy - 10, 30, 18, 6)
        cor = ('flor_vermelha', 'flor_rosa', 'flor_roxa', 'ouro', 'flor_branca')[r.randrange(5)]
        for dx, dy in ((-28, -16), (8, -30), (32, -4)):
            for k in range(5):
                a = 2 * math.pi * k / 5
                E(cor, cx + dx + 12 * math.cos(a), cy + dy + 12 * math.sin(a), 9, 8, 0, 10)
            E('amarelo' if cor != 'ouro' else 'telha', cx + dx, cy + dy, 8, n=10)
    for x0 in (40, 930):
        for k in range(5):
            x = x0 + k * 14 - 20
            P('mata_escura', [(x - 6, 1345), (x + (k - 2) * 14, 1215 + abs(k - 2) * 18), (x + 6, 1345)])
            E('madeira', x + (k - 2) * 12, 1235 + abs(k - 2) * 18, 7, 20, (k - 2) * 8, 12)

    # pássaros
    for x, y, s in ((500, 262, 1.7), (592, 222, 1.4), (420, 215, 1.3)):
        P('madeira_escura', [(x - 34 * s, y - 12 * s), (x - 10 * s, y - 10 * s), (x, y + 2 * s), (x + 10 * s, y - 10 * s),
                             (x + 34 * s, y - 12 * s), (x + 12 * s, y + 4 * s), (x, y + 16 * s), (x - 12 * s, y + 4 * s)])


CORES = {
    'branco': '#ffffff', 'creme': '#fdf0c8', 'bege': '#e6c99b', 'areia': '#d9b06f', 'amarelo': '#ffe14d', 'ouro': '#f9b200',
    'laranja': '#f77f1f', 'pessego': '#ffc49b', 'rosa_claro': '#ffb8d2', 'rosa': '#f4558f', 'vermelho': '#e03131', 'vinho': '#96183a',
    'tijolo': '#b5533c', 'marrom': '#8d5a34', 'marrom_escuro': '#53331f', 'lilas': '#c5a3ee', 'roxo': '#7b45c4', 'noite': '#1f2460',
    'azul_escuro': '#27479e', 'azul': '#3d86e0', 'azul_claro': '#8fc9f5', 'ceu_palido': '#d3edff', 'turquesa': '#25b7b0',
    'verde_escuro': '#216b3a', 'verde': '#46a548', 'verde_claro': '#9ed45f', 'cinza_claro': '#d5d8de', 'cinza': '#9aa0ab', 'cinza_escuro': '#575d6b',
    'ceu_noite': '#46508f', 'ceu_roxo': '#6a63a8', 'ceu_lilas': '#9b85c1', 'ceu_rosa': '#d596b8', 'ceu_coral': '#ee9a92',
    'ceu_pessego': '#f8b98d', 'ceu_ouro': '#fbd28a', 'ceu_creme': '#fde8b6', 'neve': '#f7f4fb', 'neve_sombra': '#cfc8e6',
    'monte_longe': '#a996c4', 'monte_longe2': '#8c7cb0', 'monte': '#7d72a8', 'monte_sombra': '#5c5488', 'nevoa': '#e6dce8',
    'mata_longe': '#6f8a8c', 'mata': '#4d7a52', 'mata_escura': '#2f5540', 'folha_clara': '#8fae5d',
    'campo_claro': '#c9cf7e', 'campo': '#a7b862', 'campo_palha': '#e3c778', 'campo_oliva': '#8a9a4f', 'grama': '#6f9a4a', 'grama_clara': '#a4c265',
    'outono_vinho': '#9c3d35', 'outono': '#cf5f36', 'outono_claro': '#ec8f3e',
    'parede_creme': '#f1dfbd', 'parede_luz': '#fbeed3', 'parede_sombra': '#cdb28c', 'parede_rosa': '#e9b7a4', 'parede_azul': '#b9cbdc',
    'telha': '#b9533f', 'telha_escura': '#8f3a33', 'telha_clara': '#d9775a', 'telha_sombra': '#5f2a2b', 'telha_azul': '#57709a', 'telha_azul_escura': '#3a4d72',
    'madeira_clara': '#c09064', 'madeira': '#8f6243', 'madeira_escura': '#543729', 'janela_luz': '#ffca58', 'janela_clara': '#ffe59a',
    'moldura': '#fffaf0', 'veneziana': '#2f6f73', 'veneziana_clara': '#4c999a', 'porta': '#9a4a3a', 'porta_escura': '#5d2b25',
    'pedra_clara': '#d8d0c6', 'pedra': '#b0a69e', 'pedra_escura': '#7b726f', 'cerca': '#f6efe2', 'cerca_sombra': '#c3b3a0',
    'terra': '#d3b084', 'terra_escura': '#7d5a40', 'agua': '#6f9fc4', 'agua_funda': '#4b74a3', 'agua_clara': '#a9d0e0',
    'flor_vermelha': '#cf3346', 'flor_rosa': '#ef7fa4', 'flor_roxa': '#8a5cb5', 'flor_branca': '#fff3f4',
}


def raster(shapes):
    img = Image.new('I', (W, H), 0)
    d = ImageDraw.Draw(img)
    for i, (_, pts) in enumerate(shapes):
        d.polygon(pts, fill=i + 1)
    return np.array(img)


def numeros(shapes):
    """Para cada forma: lista de (x, y, raio) das partes visíveis onde cabe um número."""
    ids = raster(shapes)
    caixas = ndimage.find_objects(ids, max_label=len(shapes))
    saida = []
    for i in range(len(shapes)):
        lab = []
        if caixas[i] is not None:
            sy, sx = caixas[i]
            m = np.pad(ids[sy, sx] == i + 1, 1)
            comp, n = ndimage.label(m)
            dist = ndimage.distance_transform_edt(m)
            for k in range(1, n + 1):
                d = np.where(comp == k, dist, 0)
                y, x = np.unravel_index(int(d.argmax()), d.shape)
                if d[y, x] >= 6:
                    lab.append((int(x - 1 + sx.start), int(y - 1 + sy.start), int(d[y, x])))
        saida.append(lab)
    return saida


def monta(nome, fn):
    S.clear()
    fn()
    shapes = list(S)
    while True:
        labs = numeros(shapes)
        keep = [s for s, l in zip(shapes, labs) if l]
        if len(keep) == len(shapes):
            break
        shapes = keep
    usadas = []
    for c, _ in shapes:
        if c not in usadas:
            usadas.append(c)
    usadas.sort(key=list(CORES).index)
    Image.fromarray(np.array([[255, 255, 255]] + [[int(CORES[c][i:i + 2], 16) for i in (1, 3, 5)] for c, _ in shapes], 'uint8')[raster(shapes)]).save(PREVIA / f'{fn.__name__}.png')
    print(f'{nome}: {len(shapes)} partes, {len(usadas)} cores, {sum(map(len, labs))} números')
    return {'nome': nome, 'cores': [CORES[c] for c in usadas],
            'f': [[usadas.index(c), ' '.join(f'{round(x)} {round(y)}' for x, y in pts), [v for l in lab for v in l]]
                  for (c, pts), lab in zip(shapes, labs)]}


if __name__ == '__main__':
    import sys
    PREVIA = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else RAIZ / 'fonte' / 'previa')
    PREVIA.mkdir(parents=True, exist_ok=True)
    fases = [monta(n, f) for n, f in (('Jardim', jardim), ('Farol', farol), ('Casa no campo', campo),
                                      ('Balões', baloes), ('Moinho', moinho), ('Vila à noite', noite),
                                      ('Fundo do mar', mar), ('Gatinha na janela', gata), ('Bolo de festa', bolo),
                                      ('Foguete', espaco), ('Castelo', castelo), ('Sorveteria', sorveteria),
                                      ('Árvore de Natal', natal), ('Boneco de neve', neve), ('Ano Novo', reveillon),
                                      ('Cachorrinho', cachorro), ('Cachoeira', cachoeira), ('Savana', savana),
                                      ('Pavão Real', pavao))]
    # pinturas feitas de foto (fonte/foto.py): entram no fim, na ordem desta lista
    fases += [json.loads((RAIZ / 'fonte' / 'fotos' / f'{n}.json').read_text(encoding='utf-8')) for n in ()]
    fases += [{'nome': '', 'cores': [], 'f': []}]  # 19: apagado (o índice fica para não mexer no progresso)
    fases += [{'nome': '', 'cores': [], 'f': []}]  # 20: apagado
    fases += [json.loads((RAIZ / 'fonte' / 'fotos' / f'{n}.json').read_text(encoding='utf-8')) for n in ('chale', 'jardim_flor', 'noite_neve',
        'cesta_flores', 'arvore_natal', 'fogos', 'rosas_vaso', 'cerejeira', 'arranjo', 'rua_neve', 'tulipa', 'vila_mar', 'porto_neve', 'colheita',
        'lilases', 'girassois', 'peonias', 'amendoeira', 'inverno', 'ponte_japonesa', 'jardim_monet', 'allingham')]
    html = (RAIZ / 'fonte' / 'jogo.html').read_text(encoding='utf-8')
    fontes = '\n'.join(l for l in (RAIZ / 'fonte' / 'fontes.css').read_text(encoding='utf-8').splitlines())
    niveis = (RAIZ / 'fonte' / 'niveis.js').read_text(encoding='utf-8').replace('/*CORES*/{}', json.dumps(CORES, separators=(',', ':')))
    html = html.replace('/*NIVEIS*/', niveis).replace('/*FONTES*/', fontes).replace('/*FASES*/[]', json.dumps(fases, ensure_ascii=False, separators=(',', ':')))
    (RAIZ / 'index.html').write_text(html, encoding='utf-8')
    print('index.html', len(html) // 1024, 'KB')
