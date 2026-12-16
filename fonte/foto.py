# Transforma uma foto em pintura por número: fonte/fotos/<nome>.json (o gerar.py junta no jogo).
# Uso: python fonte/foto.py foto.jpg nome "Título" [centro_x 0..1] [partes]
import json, pathlib, sys
import numpy as np, cv2
from PIL import Image, ImageDraw
from sklearn.cluster import KMeans
from scipy import ndimage
import gerar

W, H = gerar.W, gerar.H
AQUI = pathlib.Path(__file__).resolve().parent


def recorta(img, cx):
    h, w = img.shape[:2]
    lw, lh = (int(h * W / H), h) if w / h > W / H else (w, int(w * H / W))
    x = int(min(max(cx * w - lw / 2, 0), w - lw))
    y = (h - lh) // 2
    return cv2.resize(img[y:y + lh, x:x + lw], (W // 2, H // 2), interpolation=cv2.INTER_AREA)


def regioes(lab):
    """pedaços ligados da mesma cor"""
    out = np.zeros(lab.shape, np.int32)
    n = 0
    for c in np.unique(lab):
        m, k = ndimage.label(lab == c)
        out[m > 0] = m[m > 0] + n
        n += k
    return out, n


def junta(lab, cores, minimo):
    """pedaço pequeno (ou fino demais para o número) vira da cor vizinha mais parecida"""
    for _ in range(12):
        reg, n = regioes(lab)
        area = np.bincount(reg.ravel(), minlength=n + 1)
        fundo = ndimage.maximum(ndimage.distance_transform_edt(
            (reg == ndimage.grey_erosion(reg, 3)) & (reg == ndimage.grey_dilation(reg, 3))), reg, np.arange(n + 1))
        ruins = [i for i in range(1, n + 1) if area[i] < minimo or fundo[i] < 3]
        if not ruins:
            break
        caixas = ndimage.find_objects(reg)
        for i in sorted(ruins, key=lambda i: area[i]):
            sy, sx = caixas[i - 1]
            sy, sx = slice(max(sy.start - 1, 0), sy.stop + 1), slice(max(sx.start - 1, 0), sx.stop + 1)
            m = reg[sy, sx] == i
            if not m.any():
                continue
            janela = lab[sy, sx]
            meu = janela[m][0]
            viz = janela[ndimage.binary_dilation(m) & ~m]
            viz = viz[viz != meu]
            if len(viz):
                v, q = np.unique(viz, return_counts=True)
                janela[m] = v[np.argmin(np.linalg.norm(cores[v] - cores[meu], axis=1) - 25 * q / q.sum())]
    return lab


def converte(foto, nome, titulo, cx=.5, partes=700, ncores=22, arte=False):
    img = cv2.imdecode(np.fromfile(foto, np.uint8), cv2.IMREAD_COLOR)
    if arte:  # a pintura original aparece nas partes pintadas
        h, w = img.shape[:2]
        lw, lh = (int(h * W / H), h) if w / h > W / H else (w, int(w * H / W))
        x, y = int(min(max(cx * w - lw / 2, 0), w - lw)), (h - lh) // 2
        orig = Image.fromarray(cv2.cvtColor(img[y:y + lh, x:x + lw], cv2.COLOR_BGR2RGB)).resize((W, H), Image.LANCZOS)
        from PIL import ImageEnhance
        orig = ImageEnhance.Sharpness(ImageEnhance.Color(orig).enhance(1.12)).enhance(1.25)
        (gerar.RAIZ / 'arte').mkdir(exist_ok=True)
        orig.save(gerar.RAIZ / 'arte' / f'{nome}.jpg', quality=84, optimize=True, progressive=True)
    img = recorta(img, cx)
    # realça o contraste da luz e alisa a textura sem perder as bordas
    l = cv2.cvtColor(img, cv2.COLOR_BGR2LAB)
    l[..., 0] = cv2.addWeighted(l[..., 0], .5, cv2.createCLAHE(2.0, (8, 8)).apply(l[..., 0]), .5, 0)
    # cores mais vivas e sombras um pouco mais claras
    l = l.astype(np.float32)
    l[..., 0] = 255 * (l[..., 0] / 255) ** .88
    l[..., 1:] = (l[..., 1:] - 128) * 1.3 + 128
    l = np.clip(l, 0, 255).astype(np.uint8)
    img = cv2.bilateralFilter(cv2.cvtColor(l, cv2.COLOR_LAB2BGR), 7, 40, 7)
    cielab = cv2.cvtColor(img.astype(np.float32) / 255, cv2.COLOR_BGR2LAB)
    km = KMeans(ncores, n_init=4, random_state=1).fit(cielab.reshape(-1, 3))
    lab = km.labels_.reshape(img.shape[:2]).astype(np.int32)
    lab = ndimage.median_filter(lab, 3)
    cores = km.cluster_centers_
    for minimo in (20, 45, 80, 130, 200, 300, 420, 600, 850, 1150):
        lab = junta(lab, cores, minimo)
        if regioes(lab)[1] <= partes:
            break
    bgr = cv2.cvtColor(cores[None].astype(np.float32), cv2.COLOR_LAB2BGR)[0]
    rgb = (np.clip(bgr[:, ::-1], 0, 1) * 255).round().astype(int)
    # cores do número 1 ao último: da mais clara para a mais escura
    ordem = sorted(np.unique(lab), key=lambda c: -cores[c][0])

    reg, n = regioes(lab)
    formas = []
    for i, (sy, sx) in enumerate(ndimage.find_objects(reg), 1):
        m = np.pad(reg == i, 2, mode='edge')  # quem encosta na borda vai até a borda
        g = cv2.resize(m.astype(np.float32), None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)
        g = cv2.dilate((g > .42).astype(np.uint8), np.ones((2, 2), np.uint8))
        cont = cv2.findContours(g, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)[0]
        if not cont:
            continue
        c = max(cont, key=cv2.contourArea)
        pts = cv2.approxPolyDP(c, 1.1, True)[:, 0] - 4
        if len(pts) >= 3:
            formas.append((cv2.contourArea(c), int(lab[sy, sx][reg[sy, sx] == i][0]),
                           [(float(x), float(y)) for x, y in pts]))
    formas = [(c, p) for _, c, p in sorted(formas, key=lambda f: -f[0])]
    while True:
        labs = gerar.numeros(formas)
        fica = [f for f, l in zip(formas, labs) if l]
        if len(fica) == len(formas):
            break
        formas = fica
    usadas = [c for c in ordem if any(f[0] == c for f in formas)]
    hexa = ['#%02x%02x%02x' % tuple(rgb[c]) for c in usadas]
    fase = {'nome': titulo, 'cores': hexa,
            **({'arte': f'arte/{nome}.jpg'} if arte else {}),
            'f': [[usadas.index(c), ' '.join(f'{round(x)} {round(y)}' for x, y in p), [v for l in q for v in l]]
                  for (c, p), q in zip(formas, labs)]}
    (AQUI / 'fotos').mkdir(exist_ok=True)
    (AQUI / 'fotos' / f'{nome}.json').write_text(json.dumps(fase, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    prev = Image.new('RGB', (W, H), 'white')
    d = ImageDraw.Draw(prev)
    for c, p in formas:
        d.polygon(p, fill=hexa[usadas.index(c)])
    (AQUI / 'previa').mkdir(exist_ok=True)
    prev.save(AQUI / 'previa' / f'{nome}.png')
    print(f'{titulo}: {len(formas)} partes, {len(hexa)} cores')


if __name__ == '__main__':
    a = sys.argv
    converte(a[1], a[2], a[3], float(a[4]) if len(a) > 4 else .5, int(a[5]) if len(a) > 5 else 700)
