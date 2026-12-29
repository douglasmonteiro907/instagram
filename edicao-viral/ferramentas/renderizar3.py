"""Renderizador v3, estilo B "Clínica clean" (escolhido pelo Douglas em 23/12/2026).

Uso: python3 renderizar3.py mapa.json saida.mp4 [--previa]

Mesma identidade dos carrosséis do @eusoudouglasmonteiro: caixas brancas, texto preto em
Plus Jakarta Sans (regular + extrabold nas palavras-chave), verde escuro de destaque, cor natural.
Dinâmica sofisticada: cortes a cada 1,3–1,9 s com zoom in/out suave, push-in nas ênfases,
transição de zoom leve nas emendas, sem flash, sem tremida, sem efeito cartunesco.

Mapa: o mesmo do renderizar2.py (segmentos, titulo, legendas, cards, overlays, enfase, rosto, semente,
musica, vol_musica). No título, "linhas" vira o texto da caixa e "destaque" as palavras em negrito.
Em "cards", a primeira linha é o número grande (verde) e as demais o texto; "negrito" lista palavras em negrito.
"""
import json, subprocess, sys, os, random
from pathlib import Path
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parent))
from renderizar import montar_base, Tempo, centro_rosto, ease, colar, run  # noqa: E402
from renderizar2 import mixar, zoom_blur, SONS  # noqa: E402
import motions as MO  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
FONTES = RAIZ / "fontes"
W, H, FPS = 1080, 1920, 30
PRETO = (17, 17, 17)
VERDE = (31, 92, 78)
BRANCO = (255, 255, 255)
Y_LEG = 1490


def fnt(tam, peso="Regular"):
    f = ImageFont.truetype(str(FONTES / "PlusJakarta.ttf"), tam)
    f.set_variation_by_name(peso)
    return f


def limpa(w): return w.lower().strip(".,!?:;\"'")


# ---------------------------------------------------------------- caixa branca com texto rico
def caixa_rgba(linhas, tam, negrito, ativa=None, pad=(44, 26), raio=10, lh=1.3, peso="Medium"):
    """linhas: lista de listas de palavras. negrito: set de palavras (minúsculas). ativa: (linha, idx) em verde."""
    f, fb = fnt(tam, peso), fnt(tam, "ExtraBold")
    esp = f.getlength(" ")
    medidas = []
    for ln in linhas:
        ws = [(w, fb if limpa(w) in negrito else f) for w in ln]
        medidas.append((ws, sum(ff.getlength(w) for w, ff in ws) + esp * (len(ws) - 1)))
    alt = int(tam * lh)
    bw = int(max(m[1] for m in medidas)) + 2 * pad[0]
    bh = alt * len(linhas) + 2 * pad[1] - int(alt - tam)
    m = 30
    img = Image.new("RGBA", (bw + 2 * m, bh + 2 * m), (0, 0, 0, 0))
    sh = Image.new("L", img.size, 0)
    ImageDraw.Draw(sh).rounded_rectangle([m, m + 8, m + bw, m + bh + 8], raio, fill=70)
    img.putalpha(sh.filter(ImageFilter.GaussianBlur(14)))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([m, m, m + bw, m + bh], raio, fill=BRANCO + (250,))
    asc = f.getmetrics()[0]
    for li, (ws, larg) in enumerate(medidas):
        x = m + (bw - larg) / 2
        y = m + pad[1] + li * alt + (tam - asc) * 0.2
        for wi, (w, ff) in enumerate(ws):
            cor = VERDE if ativa == (li, wi) else PRETO
            d.text((x, y), w, font=ff, fill=cor + (255,))
            x += ff.getlength(w) + esp
    return np.array(img)[:, :, [2, 1, 0, 3]]


def quebra(palavras, tam, negrito, maxw=880):
    f, fb = fnt(tam, "Medium"), fnt(tam, "ExtraBold")
    esp = f.getlength(" ")
    linhas, atual, lw = [], [], 0
    for w in palavras:
        ww = (fb if limpa(w) in negrito else f).getlength(w)
        if atual and lw + esp + ww > maxw:
            linhas.append(atual); atual, lw = [], 0
        lw += (esp if atual else 0) + ww; atual.append(w)
    if atual: linhas.append(atual)
    return linhas


def rotulo_rgba(txt):
    f = fnt(36, "Bold"); bb = f.getbbox(txt)
    w, h = bb[2] - bb[0] + 48, 62
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    d.rounded_rectangle([0, 0, w - 1, h - 1], 31, fill=VERDE + (255,))
    d.text((24 - bb[0], (h - (bb[3] - bb[1])) / 2 - bb[1]), txt, font=f, fill=BRANCO + (255,))
    return np.array(img)[:, :, [2, 1, 0, 3]]


def card_rgba(linhas, negrito):
    numero, resto = linhas[0], linhas[1:]
    fN = fnt(220, "ExtraBold")
    while fN.getlength(numero) > 760: fN = fnt(fN.size - 10, "ExtraBold")
    f, fb = fnt(60, "Regular"), fnt(60, "ExtraBold")
    bw = 860
    nb = fN.getbbox(numero)
    hN = nb[3] - nb[1]
    bh = 90 + hN + 50 + 74 * len(resto) + 70
    m = 34
    img = Image.new("RGBA", (bw + 2 * m, bh + 2 * m), (0, 0, 0, 0))
    sh = Image.new("L", img.size, 0); ImageDraw.Draw(sh).rounded_rectangle([m, m + 12, m + bw, m + bh + 12], 12, fill=90)
    img.putalpha(sh.filter(ImageFilter.GaussianBlur(18)))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([m, m, m + bw, m + bh], 12, fill=BRANCO + (252,))
    d.text((m + bw / 2, m + 90 - nb[1] + hN / 2), numero, font=fN, fill=VERDE + (255,), anchor="mm")
    y = m + 90 + hN + 50 + 54
    for ln in resto:
        ws = ln.split(); esp = f.getlength(" ")
        larg = sum((fb if limpa(w) in negrito else f).getlength(w) for w in ws) + esp * (len(ws) - 1)
        x = m + (bw - larg) / 2
        for w in ws:
            ff = fb if limpa(w) in negrito else f
            d.text((x, y), w, font=ff, fill=PRETO + (255,), anchor="ls"); x += ff.getlength(w) + esp
        y += 74
    return np.array(img)[:, :, [2, 1, 0, 3]]


def prova_rgba(path, larg_max=900, alt_max=1000):
    im = Image.open(path).convert("RGB")
    s = min(larg_max / im.width, alt_max / im.height); im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
    pad, m = 18, 34
    bw, bh = im.width + 2 * pad, im.height + 2 * pad
    out = Image.new("RGBA", (bw + 2 * m, bh + 2 * m), (0, 0, 0, 0))
    sh = Image.new("L", out.size, 0); ImageDraw.Draw(sh).rounded_rectangle([m, m + 12, m + bw, m + bh + 12], 14, fill=100)
    out.putalpha(sh.filter(ImageFilter.GaussianBlur(18)))
    ImageDraw.Draw(out).rounded_rectangle([m, m, m + bw, m + bh], 14, fill=BRANCO + (255,))
    mask = Image.new("L", im.size, 0); ImageDraw.Draw(mask).rounded_rectangle([0, 0, im.width - 1, im.height - 1], 8, fill=255)
    rgba = im.convert("RGBA"); rgba.putalpha(mask)
    out.alpha_composite(rgba, (m + pad, m + pad))
    return np.array(out)[:, :, [2, 1, 0, 3]]


# ---------------------------------------------------------------- cor natural (LUT, barato)
_x = np.arange(256) / 255.0
LUT = np.clip(255 * (0.015 + 0.985 * (_x + 0.06 * np.sin(np.pi * _x) * (1 - _x))), 0, 255).astype(np.uint8)


def grade(fr):
    fr = cv2.LUT(fr, LUT)
    g = cv2.cvtColor(cv2.cvtColor(fr, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR)
    return cv2.addWeighted(fr, 0.9, g, 0.1, 0)


# ---------------------------------------------------------------- planos
def cover(img, cy=0.5, z=1.0):
    h, w = img.shape[:2]
    s = max(W / w, H / h) * z
    nw, nh = int(w * s + 0.5), int(h * s + 0.5)
    r = cv2.resize(img, (nw, nh), interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_LINEAR)
    x0 = (nw - W) // 2; y0 = int(min(max((nh - H) * cy, 0), nh - H))
    return r[y0:y0 + H, x0:x0 + W]


def planos(tempo, pal_out, enf_out, rnd, tit_ate):
    bordas = [0.0] + tempo.juncoes() + [tempo.total]
    fins = sorted(p["e"] for p in pal_out)
    cortes = set()
    for a, b in zip(bordas, bordas[1:]):
        t = a
        while b - t > 2.4:
            alvo = t + rnd.uniform(1.3, 1.9)
            cands = [x for x in fins if t + 1.2 <= x <= t + 2.1]
            nt = min(cands, key=lambda x: abs(x - alvo)) if cands else alvo
            cortes.add(round(nt, 3)); t = nt
    cortes = sorted(cortes | set(round(x, 3) for x in bordas))
    niveis = [1.0, 1.2, 1.07, 1.26, 1.12, 1.03, 1.22]
    juncs = set(round(x, 3) for x in tempo.juncoes())
    res = []
    for i, (a, b) in enumerate(zip(cortes, cortes[1:])):
        if b - a < 0.05: continue
        z = niveis[i % len(niveis)]
        if a < tit_ate: z = max(z, 1.1)
        res.append({"a": a, "b": b, "z": z, "dir": 1 if i % 2 == 0 else -1, "dx": rnd.uniform(-30, 30),
                    "trans": round(a, 3) in juncs and i > 0,
                    "punch": [e for e in enf_out if a <= e < b]})
    return res


def main():
    mapa_path = Path(sys.argv[1]); saida = Path(sys.argv[2]); previa = "--previa" in sys.argv
    mapa = json.loads(mapa_path.read_text()); pasta = mapa_path.parent
    trab = pasta / "_trab"; trab.mkdir(exist_ok=True)
    rnd = random.Random(mapa.get("semente", 7))
    rel = lambda p: (pasta / p) if not os.path.isabs(p) else Path(p)
    segs = [tuple(s) for s in mapa["segmentos"]]
    tempo = Tempo(segs)
    base = montar_base(rel(mapa["fonte"]), segs, trab)
    fx, fy, fh = mapa["rosto"] if mapa.get("rosto") else centro_rosto(base)
    palavras = json.loads(rel(mapa["palavras"]).read_text())
    pal_out = []
    for p in palavras:
        s, e = tempo.out(p["s"]), tempo.out(p["e"])
        if s is not None and e is not None and e >= s: pal_out.append({"w": p["w"], "s": s, "e": e})
    enf = [x for x in (tempo.out(t) for t in mapa.get("enfase", [])) if x is not None]
    T = mapa.get("titulo") or {}
    tit_ate = float(T.get("ate", 3.8)) if T else 0
    pls = planos(tempo, pal_out, enf, rnd, tit_ate)
    eventos = []

    # ---- legendas: junta pedaços curtos em frases de até ~28 caracteres (2 linhas no máximo)
    brutas = []
    for L in mapa.get("legendas", []):
        a, b = L["out"] if L.get("out") else (tempo.out(L["src"][0]), tempo.out(L["src"][1]))
        if a is None or b is None: continue
        brutas.append({"a": a, "b": b, "ws": L["texto"].split(), "neg": {limpa(d) for d in L.get("destaque", [])}})
    brutas.sort(key=lambda x: x["a"])
    neg_global = {limpa(w) for w in mapa.get("negrito", [])}
    grupos = []
    for L in brutas:
        g = grupos[-1] if grupos else None
        if g and L["a"] - g["b"] < 0.22 and len(" ".join(g["ws"] + L["ws"])) <= 24 and not g.get("fecha"):
            g["ws"] += L["ws"]; g["b"] = L["b"]; g["neg"] |= L["neg"]
        else:
            grupos.append(dict(L, ws=list(L["ws"]), neg=set(L["neg"])))
        if L["ws"] and L["ws"][-1][-1] in ".?!": grupos[-1]["fecha"] = True
    legs = []
    for g in grupos:
        neg = g["neg"] | neg_global
        linhas = quebra(g["ws"], 64, neg)
        dentro = [p for p in pal_out if g["a"] - 0.08 <= p["s"] < g["b"] - 0.02]
        n = len(g["ws"])
        tempos = [p["s"] for p in dentro] if len(dentro) == n else [g["a"] + (g["b"] - g["a"]) * i / n for i in range(n)]
        pos = [(li, wi) for li, ln in enumerate(linhas) for wi in range(len(ln))]
        imgs = [caixa_rgba(linhas, 64, neg, ativa=pos[i], pad=(38, 22)) for i in range(n)]
        legs.append({"a": g["a"], "b": g["b"], "t": tempos, "imgs": imgs})
    for i in range(len(legs) - 1):
        nxt = legs[i + 1]["a"]
        if 0 < nxt - legs[i]["b"] < 0.6: legs[i]["b"] = nxt

    # ---- título
    tit = rot = None
    if T:
        neg = {limpa(d) for d in T.get("destaque", [])}
        tit = caixa_rgba([ln.split() for ln in T["linhas"]], 84, neg, pad=(54, 34), peso="Regular")
        if T.get("rotulo"): rot = rotulo_rgba(T["rotulo"].upper())
        eventos.append((0.05, "whoosh1.wav", 0.12))

    cards = []
    for c in mapa.get("cards", []):
        a, b = tempo.out(c["src"][0]), tempo.out(c["src"][1])
        if a is None or b is None: continue
        cards.append({"a": a, "b": b, "img": card_rgba(c["linhas"], {limpa(w) for w in c.get("negrito", [])})})
        eventos.append((max(a - 0.15, 0), "whoosh1.wav", 0.10))

    ovs = []
    for o in mapa.get("overlays", []):
        a, b = tempo.out(o["src"][0]), tempo.out(o["src"][1])
        if a is None or b is None or o["tipo"] != "prova": continue
        o = dict(o, a=a, b=b, img=prova_rgba(rel(o["arquivo"]), larg_max=o.get("largura", 900)))
        if o.get("rotulo"): o["rot"] = caixa_rgba([o["rotulo"].split()], 50, {limpa(w) for w in o["rotulo"].split()}, pad=(30, 16))
        ovs.append(o); eventos.append((max(a - 0.15, 0), "whoosh1.wav", 0.10))

    mots = []
    for m in mapa.get("motions", []):
        a, b = tempo.out(m["src"][0]), tempo.out(m["src"][1])
        if a is None or b is None: continue
        m = dict(m, a=a, b=b, itens=[dict(it) for it in m.get("itens", [])])
        for it in m["itens"]:
            if it.get("src") is not None:
                o = tempo.out(it["src"]); it["t"] = (o - a) if o is not None else None
        mots.append(m); eventos.append((max(a - 0.15, 0), "whoosh1.wav", 0.10))

    brs = []
    for b_ in mapa.get("broll", []):
        a, b = tempo.out(b_["src"][0]), tempo.out(b_["src"][1])
        if a is None or b is None: continue
        arq = rel(b_["arquivo"]); d = dict(b_, a=a, b=b)
        if arq.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp"):
            d["img"] = cv2.imread(str(arq))
        else:
            cv = cv2.VideoCapture(str(arq)); fps_b = cv.get(cv2.CAP_PROP_FPS) or 30
            cv.set(cv2.CAP_PROP_POS_MSEC, 1000 * b_.get("inicio", 0.5))
            d["cap"], d["fps"], d["lidos"], d["ult"] = cv, fps_b, 0, None
        brs.append(d)

    mixado = trab / "mix3.wav"
    mus = mapa.get("musica", str(SONS / "trilha1.m4a"))
    mixar(trab / "voz.wav", mixado, tempo.total, eventos, rel(mus) if mus else None, mapa.get("vol_musica", 0.08))

    ow, oh = (540, 960) if previa else (W, H)
    vf = f"scale={ow}:{oh}:flags=lanczos,format=yuv420p"
    enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                            "-i", str(mixado), "-filter:v", vf, "-af", "loudnorm=I=-14:TP=-1.2:LRA=9,apad", "-shortest",
                            "-c:v", "libx264", "-preset", "veryfast" if previa else "medium", "-crf", "23" if previa else "20",
                            "-maxrate", "5M", "-bufsize", "10M", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(saida)],
                           stdin=subprocess.PIPE)
    cap = cv2.VideoCapture(str(base))
    n = int(round(tempo.total * FPS)); pi = 0; prev = None
    for k in range(n):
        t = k / FPS
        ok, fr = cap.read()
        if not ok: fr = prev if prev is not None else np.zeros((H, W, 3), np.uint8)
        fr = grade(fr)
        fr_cheio = fr
        while pi < len(pls) - 1 and t >= pls[pi]["b"]: pi += 1
        p = pls[pi]; u = (t - p["a"]) / max(p["b"] - p["a"], 1e-3)
        z = p["z"] * (1 + 0.04 * (ease(u) if p["dir"] > 0 else 1 - ease(u)))
        for e in p["punch"]:
            if t >= e: z *= 1 + 0.07 * ease((t - e) / 0.4)
        if t < 0.7: z *= 1 + 0.12 * (1 - ease(t / 0.7))          # abertura: assenta no plano
        cw, ch = W / z, H / z
        cx = min(max(fx + p["dx"] * (z - 1), cw / 2), W - cw / 2)
        if z > 1.01:
            alvo = fy - ch * (0.12 if t < tit_ate + 0.3 else -0.02)
            cy = min(max(alvo, ch / 2), H - ch / 2)
        else:
            cy = H / 2
        M = np.array([[z, 0, W / 2 - z * cx], [0, z, H / 2 - z * cy]], np.float32)
        out = cv2.warpAffine(fr, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        if t < 0.25:
            out = cv2.addWeighted(out, ease(t / 0.25), np.zeros_like(out), 1 - ease(t / 0.25), 0)
        for q in (pls[pi], pls[pi + 1] if pi + 1 < len(pls) else None):
            if q and q["trans"]:
                d = t - q["a"]
                if -0.08 <= d < 0.12:
                    out = zoom_blur(out, 0.6 * (1 - abs(d) / (0.08 if d < 0 else 0.12)), passos=(1.02, 1.04))

        for d in brs:
            if not (d["a"] <= t < d["b"]): continue
            u = (t - d["a"]) / max(d["b"] - d["a"], 1e-3)
            if "img" in d:
                z = 1.0 + 0.10 * (u if d.get("zoom", 1) > 0 else 1 - u)
                bimg = cover(d["img"], 0.5, z)
            else:
                k = int((t - d["a"]) * d["fps"])
                while d["lidos"] <= k:
                    ok, f = d["cap"].read()
                    if not ok: break
                    d["ult"] = f; d["lidos"] += 1
                bimg = cover(d["ult"], d.get("cy", 0.5), 1.0 + 0.05 * u)
            bimg = grade(bimg)
            ui = t - d["a"]
            if ui < 0.12: bimg = zoom_blur(bimg, 0.6 * (1 - ui / 0.12), passos=(1.02, 1.04))
            out = bimg

        cheio = False
        for o in ovs + cards:
            if not (o["a"] - 0.01 <= t < o["b"]): continue
            cheio = True
            ui, uo = t - o["a"], o["b"] - t
            fade = min(ease(ui / 0.25), ease(uo / 0.2))
            small = cv2.GaussianBlur(cv2.resize(out, (W // 4, H // 4)), (0, 0), 6)
            bg = cv2.convertScaleAbs(cv2.resize(small, (W, H)), alpha=0.55, beta=8)
            out = cv2.addWeighted(bg, fade, out, 1 - fade, 0)
            esc = 0.94 + 0.06 * ease(ui / 0.35) + 0.02 * ui / max(o["b"] - o["a"], 1)
            cy = o.get("y", 0.45) * H + 24 * (1 - ease(ui / 0.35))
            colar(out, o["img"], W / 2, cy, fade, esc)
            if "rot" in o:
                colar(out, o["rot"], W / 2, cy - o["img"].shape[0] * esc / 2 - 10, fade * ease((ui - 0.12) / 0.25))

        for m in mots:
            if not (m["a"] - 0.01 <= t < m["b"]): continue
            cheio = True
            ui, uo, dur = t - m["a"], m["b"] - t, m["b"] - m["a"]
            fade = min(ease(ui / 0.3), ease(uo / 0.25))
            P = MO.painel(m, ui, dur)
            esc = 0.4 + 0.6 * MO.back((ui - 0.05) / 0.45)
            comp = MO.compor(P, fr_cheio, (fx, fy, fh), 1.0, esc)
            if fade < 1:
                r = int(np.hypot(W, H) / 2 * fade)
                mk = np.zeros((H, W), np.uint8); cv2.circle(mk, (W // 2, MO.PIP_Y), max(r, 1), 255, -1, cv2.LINE_AA)
                mk = mk.astype(np.float32)[..., None] / 255
                out = (comp * mk + out * (1 - mk)).astype(np.uint8)
            else:
                out = comp

        if tit is not None and t < tit_ate + 0.3:
            fi = ease((t - 0.15) / 0.35); fo = ease((tit_ate + 0.3 - t) / 0.3) if t > tit_ate else 1
            a = min(fi, fo)
            if a > 0:
                y = 380 + 26 * (1 - fi)
                colar(out, tit, W / 2, y, a)
                if rot is not None: colar(out, rot, W / 2, y - tit.shape[0] / 2 - 10, a)

        if not cheio:
            for L in legs:
                if L["a"] <= t < L["b"]:
                    i = max([j for j, tt in enumerate(L["t"]) if tt <= t + 0.02] or [0])
                    fi = ease((t - L["a"]) / 0.14)
                    colar(out, L["imgs"][i], W / 2, Y_LEG + 10 * (1 - fi), fi)
                    break
        prev = out
        enc.stdin.write(out.tobytes())
    enc.stdin.close(); enc.wait()
    print("OK", saida, f"{tempo.total:.1f}s", len(pls), "planos")


if __name__ == "__main__":
    main()
