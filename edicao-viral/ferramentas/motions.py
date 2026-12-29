"""Motions explicativos do estilo B (pedido do Douglas em 29/12/2026).

"Usar mais da minha imagem mas ter momentos onde entram os motions para desenhar e elucidar o que está sendo dito."

Cada motion é um painel claro (off-white com grade de pontos) em que o diagrama se desenha
no ritmo da fala, com o Douglas continuando a falar num círculo (PiP) embaixo.

No mapa.json:
  "motions": [{"tipo": "fluxo"|"comparar"|"barras"|"funil"|"ciclo"|"lista"|"numero",
               "src": [ini, fim],            # tempos do bruto
               "titulo": "Texto do topo",    # palavras em "negrito" ficam em extrabold
               "negrito": ["palavra"],
               "itens": [{"texto": "...", "src": t_bruto, "valor": 30, "sub": "..."}],
               ...campos por tipo}]
Tipos:
  fluxo    etapas ligadas por setas, desenhadas uma a uma (vertical).
  comparar dois lados (itens[0] e itens[1]) com "sub" embaixo; o lado itens[i]["marca"]: "x" ou "ok".
  barras   barras que crescem até "valor" (número) com rótulo; "unidade" opcional.
  funil    etapas que vão estreitando.
  ciclo    nós em círculo com setas curvas fechando o ciclo.
  lista    itens com check desenhado.
  numero   contador que sobe até "valor" (itens[0]), com "prefixo"/"sufixo" e texto embaixo.
"""
import math
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
FONTE = RAIZ / "fontes" / "PlusJakarta.ttf"
W, H = 1080, 1920
FUNDO = (244, 242, 236)
PRETO = (17, 17, 17)
VERDE = (31, 92, 78)
VERDE_CLARO = (214, 229, 223)
CINZA = (128, 128, 124)
VERMELHO = (168, 58, 50)
BRANCO = (255, 255, 255)
PIP_Y, PIP_D = 1530, 500
_cache = {}


def fnt(tam, peso="Regular"):
    k = (tam, peso)
    if k not in _cache:
        f = ImageFont.truetype(str(FONTE), tam); f.set_variation_by_name(peso); _cache[k] = f
    return _cache[k]


def ease(x):
    x = min(max(x, 0.0), 1.0)
    return 1 - (1 - x) ** 3


def limpa(w): return w.lower().strip(".,!?:;\"'")


def back(x, k=1.9):
    """Ease com impulso (passa um pouco do alvo e volta)."""
    x = min(max(x, 0.0), 1.0) - 1
    return 1 + (k + 1) * x ** 3 + k * x ** 2


_fundo = None


def fundo():
    global _fundo
    if _fundo is None:
        im = Image.new("RGB", (W, H), FUNDO); d = ImageDraw.Draw(im)
        for y in range(40, H, 54):
            for x in range(27, W, 54):
                d.ellipse([x - 2, y - 2, x + 2, y + 2], fill=(222, 219, 211))
        _fundo = im
    return _fundo.copy()


def texto_rico(d, cx, y, txt, tam, negrito, cor=PRETO, alpha=1.0, maxw=900, anchor_mid=True):
    """Escreve centralizado em cx, quebrando linhas; retorna altura usada."""
    f, fb = fnt(tam, "Medium"), fnt(tam, "ExtraBold")
    esp = f.getlength(" ")
    linhas, atual, lw = [], [], 0
    for w in txt.split():
        ff = fb if limpa(w) in negrito else f
        ww = ff.getlength(w)
        if atual and lw + esp + ww > maxw: linhas.append((atual, lw)); atual, lw = [], 0
        lw += (esp if atual else 0) + ww; atual.append((w, ff))
    if atual: linhas.append((atual, lw))
    c = tuple(int(FUNDO[i] + (cor[i] - FUNDO[i]) * alpha) for i in range(3))
    alt = int(tam * 1.25)
    for li, (ws, larg) in enumerate(linhas):
        x = cx - larg / 2 if anchor_mid else cx
        for w, ff in ws:
            d.text((x, y + li * alt), w, font=ff, fill=c); x += ff.getlength(w) + esp
    return alt * len(linhas)


def mistura(cor, a, base=FUNDO):
    return tuple(int(base[i] + (cor[i] - base[i]) * a) for i in range(3))


def seta(d, p0, p1, u, cor=VERDE, larg=8):
    if u <= 0: return
    x = p0[0] + (p1[0] - p0[0]) * u; y = p0[1] + (p1[1] - p0[1]) * u
    d.line([p0, (x, y)], fill=cor, width=larg)
    if u > 0.85:
        a = math.atan2(p1[1] - p0[1], p1[0] - p0[0]); s = 26 * ease((u - 0.85) / 0.15)
        d.polygon([(x, y), (x - s * math.cos(a - 0.5), y - s * math.sin(a - 0.5)), (x - s * math.cos(a + 0.5), y - s * math.sin(a + 0.5))], fill=cor)


def caixa(d, box, u, texto, tam=54, negrito=(), cheia=False):
    """Caixa arredondada cujo contorno se desenha (u 0..1) e o texto aparece no fim."""
    if u <= 0: return
    x0, y0, x1, y1 = box
    a = ease(u / 0.3)
    fill = mistura(VERDE if cheia else BRANCO, a)
    borda = mistura(VERDE, a)
    sx = (x0 + x1) / 2; s = 0.55 + 0.45 * back(u / 0.4)
    bw, bh = (x1 - x0) * s, (y1 - y0) * s; cy = (y0 + y1) / 2
    d.rounded_rectangle([sx - bw / 2, cy - bh / 2, sx + bw / 2, cy + bh / 2], 22, fill=fill, outline=borda, width=5)
    ta = ease((u - 0.2) / 0.3)
    if ta > 0:
        cor = BRANCO if cheia else PRETO
        f = fnt(tam, "Bold")
        linhas = quebra_simples(texto, f, (x1 - x0) - 50)
        alt = int(tam * 1.2); y = cy - alt * len(linhas) / 2
        for ln in linhas:
            c = tuple(int(fill[i] + (cor[i] - fill[i]) * ta) for i in range(3))
            d.text((sx, y + alt / 2), ln, font=f, fill=c, anchor="mm"); y += alt


def quebra_simples(txt, f, maxw):
    linhas, atual = [], ""
    for w in txt.split():
        t = (atual + " " + w).strip()
        if atual and f.getlength(t) > maxw: linhas.append(atual); atual = w
        else: atual = t
    if atual: linhas.append(atual)
    return linhas


def check(d, cx, cy, u, r=34, cor=VERDE):
    if u <= 0: return
    a = ease(u / 0.4)
    d.ellipse([cx - r * a, cy - r * a, cx + r * a, cy + r * a], fill=cor)
    v = ease((u - 0.3) / 0.5)
    if v > 0:
        p0, p1, p2 = (cx - 15, cy + 1), (cx - 4, cy + 13), (cx + 17, cy - 12)
        if v < 0.4:
            k = v / 0.4; d.line([p0, (p0[0] + (p1[0] - p0[0]) * k, p0[1] + (p1[1] - p0[1]) * k)], fill=BRANCO, width=8)
        else:
            k = (v - 0.4) / 0.6
            d.line([p0, p1, (p1[0] + (p2[0] - p1[0]) * k, p1[1] + (p2[1] - p1[1]) * k)], fill=BRANCO, width=8, joint="curve")


def xis(d, cx, cy, u, r=34):
    if u <= 0: return
    a = ease(u / 0.4)
    d.ellipse([cx - r * a, cy - r * a, cx + r * a, cy + r * a], fill=VERMELHO)
    v = ease((u - 0.3) / 0.5)
    if v > 0:
        s = 13 * v
        d.line([(cx - s, cy - s), (cx + s, cy + s)], fill=BRANCO, width=8)
        d.line([(cx + s, cy - s), (cx - s, cy + s)], fill=BRANCO, width=8)


# ------------------------------------------------------------------ tipos
def _tempos(m, n, dur):
    """Instante (s, relativo ao início do motion) em que cada item começa a se desenhar."""
    ts = [it.get("t") for it in m["itens"]]
    if all(t is not None for t in ts): return ts
    ini, fim = 0.35, max(dur * 0.62, 0.8)
    return [ini + (fim - ini) * i / max(n - 1, 1) for i in range(n)]


def m_fluxo(d, m, t, dur, top):
    its = m["itens"]; n = len(its); ts = _tempos(m, n, dur)
    area = 1300 - top; bh = min(150, (area - 60 * (n - 1)) / n); gap = (area - bh * n) / max(n - 1, 1)
    gap = min(gap, 110)
    total = bh * n + gap * (n - 1); y = top + (area - total) / 2
    for i, it in enumerate(its):
        u = (t - ts[i])
        box = (170, y, 910, y + bh)
        caixa(d, box, u, it["texto"], 56 if bh >= 120 else 48, cheia=(i == n - 1 and m.get("destaca_ultimo", True)))
        if i < n - 1:
            su = (t - ts[i + 1] + 0.3) / 0.25
            seta(d, (540, y + bh + 10), (540, y + bh + gap - 12), ease(su))
        y += bh + gap


def m_lista(d, m, t, dur, top):
    its = m["itens"]; n = len(its); ts = _tempos(m, n, dur)
    alt = min(170, (1300 - top) / n); y = top + ((1300 - top) - alt * n) / 2
    for i, it in enumerate(its):
        u = t - ts[i]
        if u <= 0: y += alt; continue
        check(d, 190, y + alt / 2, u / 0.35)
        a = ease((u - 0.08) / 0.25)
        f = fnt(58, "Bold"); x = 260 + 80 * (1 - back((u - 0.08) / 0.35))
        d.text((x, y + alt / 2), it["texto"], font=f, fill=mistura(PRETO, a), anchor="lm")
        if it.get("sub"):
            d.text((x, y + alt / 2 + 52), it["sub"], font=fnt(38, "Regular"), fill=mistura(CINZA, a), anchor="lm")
        y += alt


def m_comparar(d, m, t, dur, top):
    its = m["itens"][:2]; ts = _tempos(m, 2, dur)
    cy = top + (1300 - top) / 2
    xs = [290, 790]
    lu = ease((t - 0.2) / 0.5)
    d.line([(540, cy - 300 * lu), (540, cy + 300 * lu)], fill=(205, 202, 194), width=4)
    for i, it in enumerate(its):
        u = t - ts[i]
        if u <= 0: continue
        a = ease(u / 0.25)
        cor = VERDE if it.get("marca") == "ok" else (VERMELHO if it.get("marca") == "x" else PRETO)
        r = 150 * (0.5 + 0.5 * back(u / 0.4))
        d.ellipse([xs[i] - r, cy - 120 - r, xs[i] + r, cy - 120 + r], outline=mistura(cor, a), width=6, fill=mistura(BRANCO, a))
        f = fnt(70 if len(it["texto"]) <= 6 else 56, "ExtraBold")
        d.text((xs[i], cy - 120), it["texto"], font=f, fill=mistura(cor, ease((u - 0.2) / 0.4)), anchor="mm")
        if it.get("sub"):
            sa = ease((u - 0.4) / 0.4); y = cy + 90
            for ln in quebra_simples(it["sub"], fnt(44, "Medium"), 400):
                d.text((xs[i], y), ln, font=fnt(44, "Medium"), fill=mistura(PRETO, sa), anchor="mm"); y += 56
        if it.get("marca") == "ok": check(d, xs[i] + 110, cy - 230, (u - 0.5) / 0.5)
        if it.get("marca") == "x": xis(d, xs[i] + 110, cy - 230, (u - 0.5) / 0.5)


def m_barras(d, m, t, dur, top):
    its = m["itens"]; n = len(its); ts = _tempos(m, n, dur)
    vmax = max(float(it["valor"]) for it in its)
    base_y = 1230; hmax = base_y - top - 160
    bw = min(220, 700 / n); gap = (800 - bw * n) / max(n - 1, 1) if n > 1 else 0
    x = 140 + (800 - (bw * n + gap * (n - 1))) / 2
    d.line([(120, base_y), (960, base_y)], fill=(190, 187, 179), width=4)
    for i, it in enumerate(its):
        u = back((t - ts[i]) / 0.55, 1.2)
        if u > 0:
            h = hmax * float(it["valor"]) / vmax * u
            cor = VERDE if i == n - 1 or it.get("destaque") else (150, 170, 162)
            d.rounded_rectangle([x, base_y - h, x + bw, base_y], 14, fill=cor)
            val = float(it["valor"]) * u
            s = (m.get("prefixo", "") + (f"{val:.0f}" if float(it["valor"]) >= 10 else f"{val:.1f}") + m.get("unidade", ""))
            d.text((x + bw / 2, base_y - h - 46), s, font=fnt(54, "ExtraBold"), fill=PRETO, anchor="mm")
            d.text((x + bw / 2, base_y + 52), it["texto"], font=fnt(40, "Medium"), fill=mistura(PRETO, u), anchor="mm")
        x += bw + gap


def m_funil(d, m, t, dur, top):
    its = m["itens"]; n = len(its); ts = _tempos(m, n, dur)
    area = 1280 - top; bh = min(150, area / n - 18); y = top + (area - (bh + 18) * n) / 2
    for i, it in enumerate(its):
        u = ease((t - ts[i]) / 0.3)
        w0 = 860 - i * (520 / max(n - 1, 1)); w1 = w0 - 520 / max(n - 1, 1) if i < n - 1 else w0 - 60
        if u > 0:
            cor = mistura(VERDE, (0.35 + 0.65 * (i + 1) / n) * u)
            pts = [(540 - w0 / 2, y), (540 + w0 / 2, y), (540 + w1 / 2, y + bh), (540 - w1 / 2, y + bh)]
            dy = 20 * (1 - u); pts = [(px, py - dy) for px, py in pts]
            d.polygon(pts, fill=cor)
            d.text((540, y + bh / 2 - dy), it["texto"], font=fnt(50, "Bold"), fill=mistura(BRANCO, u, cor), anchor="mm")
        y += bh + 18


def m_ciclo(d, m, t, dur, top):
    its = m["itens"]; n = len(its); ts = _tempos(m, n, dur)
    cx, cy = 540, top + (1300 - top) / 2; R = 300
    angs = [-math.pi / 2 + 2 * math.pi * i / n for i in range(n)]
    for i in range(n):
        su = ease((t - ts[i] - 0.2) / 0.4)
        if su > 0:
            a0 = angs[i] + 0.42; a1 = angs[i] + 2 * math.pi / n - 0.42
            a = a0 + (a1 - a0) * su
            box = [cx - R, cy - R, cx + R, cy + R]
            d.arc(box, math.degrees(a0), math.degrees(a), fill=VERDE, width=8)
            if su > 0.9:
                px, py = cx + R * math.cos(a), cy + R * math.sin(a); tg = a + math.pi / 2
                s = 26
                d.polygon([(px + s * 0.6 * math.cos(tg), py + s * 0.6 * math.sin(tg)),
                           (px - s * math.cos(tg) + 14 * math.cos(a), py - s * math.sin(tg) + 14 * math.sin(a)),
                           (px - s * math.cos(tg) - 14 * math.cos(a), py - s * math.sin(tg) - 14 * math.sin(a))], fill=VERDE)
    for i, it in enumerate(its):
        u = (t - ts[i])
        px, py = cx + R * math.cos(angs[i]), cy + R * math.sin(angs[i])
        caixa(d, (px - 165, py - 62, px + 165, py + 62), u, it["texto"], 46, cheia=(i == 0))
    if m.get("centro"):
        a = ease((t - ts[-1] - 0.4) / 0.5)
        if a > 0: d.text((cx, cy), m["centro"], font=fnt(40, "ExtraBold"), fill=mistura(VERDE, a), anchor="mm")


def m_numero(d, m, t, dur, top):
    it = m["itens"][0]; t0 = it.get("t", 0.3)
    u = ease((t - t0) / 1.1)
    if t < t0: return
    val = float(it["valor"]) * u
    txt = m.get("prefixo", "") + (f"{val:,.0f}".replace(",", ".")) + m.get("sufixo", "")
    cy = top + (1300 - top) / 2 - 80
    f = fnt(230, "ExtraBold")
    while f.getlength(txt) > 900: f = fnt(f.size - 10, "ExtraBold")
    d.text((540, cy), txt, font=f, fill=VERDE, anchor="mm")
    lu = ease((t - t0 - 0.3) / 0.6)
    d.line([(540 - 300 * lu, cy + 150), (540 + 300 * lu, cy + 150)], fill=VERDE, width=6)
    if it.get("texto"):
        a = ease((t - t0 - 0.6) / 0.5)
        texto_rico(d, 540, cy + 190, it["texto"], 56, {limpa(w) for w in m.get("negrito", [])}, alpha=a, maxw=860)


TIPOS = {"fluxo": m_fluxo, "lista": m_lista, "comparar": m_comparar, "barras": m_barras,
         "funil": m_funil, "ciclo": m_ciclo, "numero": m_numero}


def painel(m, t, dur):
    """Retorna o painel BGR (sem o PiP) do motion m no instante t (s desde o início)."""
    im = fundo(); d = ImageDraw.Draw(im)
    top = 300
    if m.get("titulo"):
        a = ease((t - 0.05) / 0.4)
        if m.get("rotulo"):
            f = fnt(34, "Bold"); txt = m["rotulo"].upper(); w = f.getlength(txt) + 48
            d.rounded_rectangle([540 - w / 2, 150, 540 + w / 2, 208], 29, fill=mistura(VERDE, a))
            d.text((540, 179), txt, font=f, fill=mistura(BRANCO, a, mistura(VERDE, a)), anchor="mm")
        h = texto_rico(d, 540, 236 - 30 * (1 - a), m["titulo"], 70, {limpa(w) for w in m.get("negrito", [])}, alpha=a, maxw=980)
        top = 236 + h + 90
    TIPOS[m["tipo"]](d, m, t, dur, top)
    out = cv2.cvtColor(np.array(im), cv2.COLOR_RGB2BGR)
    z = 1.0 + 0.045 * min(t / max(dur, 0.1), 1.0)          # empurrão lento contínuo
    M = np.array([[z, 0, W / 2 * (1 - z)], [0, z, 700 * (1 - z)]], np.float32)
    return cv2.warpAffine(out, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)


_mask = None


def pip_mask():
    global _mask
    if _mask is None:
        S = 4; big = np.zeros((PIP_D * S, PIP_D * S), np.uint8)
        cv2.circle(big, (PIP_D * S // 2, PIP_D * S // 2), PIP_D * S // 2 - 2, 255, -1, cv2.LINE_AA)
        _mask = cv2.resize(big, (PIP_D, PIP_D), interpolation=cv2.INTER_AREA).astype(np.float32)[..., None] / 255
    return _mask


def compor(painel_bgr, video_bgr, face, a_pip=1.0, esc=1.0):
    """Cola o vídeo do Douglas num círculo embaixo do painel. face=(fx, fy, fh) no quadro."""
    fx, fy, fh = face
    lado = int(max(fh * 2.3, 520)); lado = min(lado, W)
    x0 = int(min(max(fx - lado / 2, 0), W - lado)); y0 = int(min(max(fy - lado * 0.45, 0), H - lado))
    crop = cv2.resize(video_bgr[y0:y0 + lado, x0:x0 + lado], (PIP_D, PIP_D), interpolation=cv2.INTER_AREA)
    out = painel_bgr.copy()
    D = int(PIP_D * esc)
    if D < 8: return out
    crop = cv2.resize(crop, (D, D)); mk = cv2.resize(pip_mask(), (D, D))[..., None] * a_pip
    cx, cy = W // 2, PIP_Y
    ys, xs = cy - D // 2, cx - D // 2
    # anel verde + sombra
    cv2.circle(out, (cx, cy + 10), D // 2 + 10, (205, 203, 197), -1, cv2.LINE_AA)
    cv2.circle(out, (cx, cy), D // 2 + 8, VERDE[::-1], -1, cv2.LINE_AA)
    roi = out[ys:ys + D, xs:xs + D].astype(np.float32)
    out[ys:ys + D, xs:xs + D] = (crop * mk + roi * (1 - mk)).astype(np.uint8)
    return out
