"""Renderizador v2 (padrão de 22/12 tarde): mais dinâmico, título legível, gancho visual forte.

Uso: python3 renderizar2.py mapa.json saida.mp4 [--previa]

Usa o mesmo mapa do renderizar.py (segmentos, titulo, legendas, overlays, enfase, rosto, semente) e mais:
  cards      [{"src": [ini, fim], "linhas": ["95%", "NÃO AGENDA"], "destaque": [0]}]
             cartão de texto em tela cheia (fundo do próprio vídeo desfocado e escurecido)
  musica     caminho da trilha (padrão: sons/trilha1.m4a); "musica": null desliga
  vol_musica volume da trilha sob a voz (padrão 0.10)

O que mudou em relação ao v1:
  - título em caixas sólidas (Anton, caixa alta), entrando linha a linha com impacto
  - gancho visual: abre com zoom-blur de 1,45x, flash e som de impacto
  - corte a cada 1,1–1,7 s, alternando plano aberto e fechado; whip/zoom-blur com som
  - legenda palavra a palavra: Montserrat Black com contorno, palavra falada em dourado
  - punch-in com tremida nas ênfases; cartões de texto em tela cheia
  - trilha baixa com sidechain sob a voz e efeitos sonoros discretos
Os sons ficam em edicao-viral/sons/ (fora do git: vêm do banco de áudio do Drive, ver sons/LEIA.md).
"""
import json, math, subprocess, sys, os, random
from pathlib import Path
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parent))
from renderizar import montar_base, Tempo, centro_rosto, ease, colar, cartao, run  # noqa: E402

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parent
FONTES = RAIZ / "fontes"
SONS = RAIZ / "sons"
W, H, FPS = 1080, 1920, 30
Y_LEG = 1470  # legenda abaixo da boca (o rosto fica no terço de cima)
OURO = (232, 190, 96)        # RGB, mais vivo que o v1 para ler no celular
BRANCO = (255, 255, 255)
PRETO = (12, 12, 12)


def fonte(nome, tam, peso=None):
    f = ImageFont.truetype(str(FONTES / nome), tam)
    if peso:
        try: f.set_variation_by_name(peso)
        except Exception: pass
    return f


def ease_back(x, s=1.9):
    x = min(max(x, 0), 1) - 1
    return x * x * ((s + 1) * x + s) + 1


# ---------------------------------------------------------------- elementos gráficos (RGBA em BGR)
def caixa_texto(linha, fnt, fundo, cor, pad=(34, 14), raio=18):
    """uma linha de título dentro de caixa sólida"""
    asc, desc = fnt.getmetrics()
    bb = fnt.getbbox(linha)
    tw, th = bb[2] - bb[0], asc
    w, h = tw + 2 * pad[0], th + 2 * pad[1] + 6
    img = Image.new("RGBA", (w + 40, h + 40), (0, 0, 0, 0))
    sh = Image.new("L", img.size, 0); ImageDraw.Draw(sh).rounded_rectangle([20, 28, 20 + w, 28 + h], raio, fill=150)
    img.putalpha(sh.filter(ImageFilter.GaussianBlur(10)))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([20, 20, 20 + w, 20 + h], raio, fill=fundo + (255,))
    d.text((20 + pad[0] - bb[0], 20 + pad[1] + 3), linha, font=fnt, fill=cor + (255,))
    return np.array(img)[:, :, [2, 1, 0, 3]]


def legenda_rgba(palavras, ativa, fnt, maxw=940):
    """palavras em caixa alta, contorno preto grosso; a palavra ativa em dourado"""
    esp = fnt.getlength(" ")
    larg = [fnt.getlength(w) for w in palavras]
    linhas, atual, lw = [], [], 0
    for i, w in enumerate(palavras):
        add = larg[i] + (esp if atual else 0)
        if atual and lw + add > maxw:
            linhas.append(atual); atual, lw = [], 0; add = larg[i]
        atual.append(i); lw += add
    if atual: linhas.append(atual)
    asc, desc = fnt.getmetrics(); lh = int((asc + desc) * 0.98)
    st = 9
    Wd = int(max(sum(larg[i] for i in ln) + esp * (len(ln) - 1) for ln in linhas)) + 2 * st + 40
    Hd = lh * len(linhas) + 2 * st + 40
    img = Image.new("RGBA", (Wd, Hd), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    for li, ln in enumerate(linhas):
        tot = sum(larg[i] for i in ln) + esp * (len(ln) - 1)
        x = (Wd - tot) / 2; y = 20 + st + li * lh
        for i in ln:
            cor = OURO if i == ativa else BRANCO
            d.text((x, y), palavras[i], font=fnt, fill=cor + (255,), stroke_width=st, stroke_fill=PRETO + (255,))
            x += larg[i] + esp
    a = np.array(img)
    sh = cv2.GaussianBlur(a[:, :, 3], (0, 0), 8)
    out = np.zeros_like(a); out[:, :, 3] = (sh * 0.55).astype(np.uint8)
    al = a[:, :, 3:4].astype(np.uint16)
    out[:, :, :3] = (a[:, :, :3].astype(np.uint16) * al // 255).astype(np.uint8)
    out[:, :, 3] = np.maximum(out[:, :, 3], a[:, :, 3])
    return out[:, :, [2, 1, 0, 3]]


def card_rgba(linhas, destaque, maxw=960):
    f_big = fonte("Anton-Regular.ttf", 230); f_med = fonte("Anton-Regular.ttf", 120)
    partes = []
    for i, ln in enumerate(linhas):
        f = f_big if i == 0 else f_med
        while f.getlength(ln.upper()) > maxw and f.size > 60: f = fonte("Anton-Regular.ttf", f.size - 8)
        cor = OURO if i in destaque else BRANCO
        bb = f.getbbox(ln.upper())
        im = Image.new("RGBA", (int(bb[2] - bb[0]) + 60, int(bb[3]) + 40), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((30 - bb[0], 10), ln.upper(), font=f, fill=cor + (255,), stroke_width=4, stroke_fill=PRETO + (255,))
        partes.append(np.array(im)[:, :, [2, 1, 0, 3]])
    return partes


# ---------------------------------------------------------------- planos
def planos(tempo, pal_out, enf_out, rnd, titulo_ate):
    bordas = [0.0] + tempo.juncoes() + [tempo.total]
    fins = sorted(p["e"] for p in pal_out)
    cortes = set()
    for a, b in zip(bordas, bordas[1:]):
        t = a
        while b - t > 1.9:
            alvo = t + rnd.uniform(1.15, 1.6)
            cands = [x for x in fins if t + 1.0 <= x <= t + 1.8]
            nt = min(cands, key=lambda x: abs(x - alvo)) if cands else alvo
            cortes.add(round(nt, 3)); t = nt
    cortes = sorted(cortes | set(round(x, 3) for x in bordas))
    niveis = [1.0, 1.34, 1.1, 1.42, 1.04, 1.26, 1.16, 1.38]
    res = []
    for i, (a, b) in enumerate(zip(cortes, cortes[1:])):
        if b - a < 0.05: continue
        z = niveis[i % len(niveis)]
        if a < titulo_ate: z = max(z, 1.12)
        res.append({"a": a, "b": b, "z": z, "dir": 1 if i % 2 == 0 else -1, "dx": rnd.uniform(-50, 50),
                    "trans": None})
    juncs = set(round(x, 3) for x in tempo.juncoes())
    k = 0
    for i, p in enumerate(res[1:], 1):
        if round(p["a"], 3) in juncs or i % 3 == 0:
            p["trans"] = "whip" if k % 2 == 0 else "zoom"; k += 1
    for p in res:
        p["punch"] = [e for e in enf_out if p["a"] <= e < p["b"]]
    return res


def zoom_blur(img, force, cy_frac=0.42, passos=(1.03, 1.07, 1.12)):
    acc = img.astype(np.uint16); m = 1
    for s in passos:
        ss = 1 + (s - 1) * force
        Mz = np.array([[ss, 0, W / 2 * (1 - ss)], [0, ss, H * cy_frac * (1 - ss)]], np.float32)
        acc += cv2.warpAffine(img, Mz, (W, H), borderMode=cv2.BORDER_REFLECT); m += 1
    return (acc // m).astype(np.uint8)


def whip(img, force, sentido):
    k = int(10 + 150 * force) | 1
    kern = np.zeros((1, k), np.float32); kern[0, :] = 1 / k
    sm = cv2.resize(img, (W // 2, H // 2))
    sm = cv2.filter2D(sm, -1, cv2.resize(kern, (k // 2 | 1, 1)))
    bl = cv2.resize(sm, (W, H))
    M = np.float32([[1, 0, sentido * 220 * force], [0, 1, 0]])
    return cv2.warpAffine(bl, M, (W, H), borderMode=cv2.BORDER_REFLECT)


# ---------------------------------------------------------------- áudio
def mixar(voz, saida_wav, total, eventos, musica, vol_musica):
    ins = ["-i", str(voz)]; fc = []; mix = ["[v]"]
    fc.append("[0:a]aformat=sample_rates=48000:channel_layouts=stereo,asplit=2[v][sc]")
    idx = 1
    if musica and Path(musica).exists():
        ins += ["-stream_loop", "-1", "-i", str(musica)]
        fc.append(f"[{idx}:a]aformat=sample_rates=48000:channel_layouts=stereo,atrim=0:{total:.3f},"
                  f"volume={vol_musica},afade=t=in:d=0.6,afade=t=out:st={max(0, total - 1.2):.3f}:d=1.2[m0];"
                  f"[m0][sc]sidechaincompress=threshold=0.02:ratio=6:attack=20:release=450[m]")
        mix.append("[m]"); idx += 1
    else:
        fc.append("[sc]anullsink")
    for j, (t, arq, gan) in enumerate(eventos):
        p = SONS / arq
        if not p.exists() or t >= total: continue
        ins += ["-i", str(p)]
        ms = int(max(t, 0) * 1000)
        fc.append(f"[{idx}:a]aformat=sample_rates=48000:channel_layouts=stereo,volume={gan},adelay={ms}|{ms}[s{j}]")
        mix.append(f"[s{j}]"); idx += 1
    fc.append("".join(mix) + f"amix=inputs={len(mix)}:normalize=0:duration=first,atrim=0:{total:.3f}[out]")
    run(["ffmpeg", "-y", "-v", "error", *ins, "-filter_complex", ";".join(fc), "-map", "[out]", "-ar", "48000", str(saida_wav)])


# ---------------------------------------------------------------- render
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
    tit_ate = float(T.get("ate", 4.0)) if T else 0
    pls = planos(tempo, pal_out, enf, rnd, tit_ate)
    eventos = [(0.0, "impact1.wav", 0.55), (0.0, "whoosh1.wav", 0.35)]

    # ---- legendas palavra a palavra
    f_leg = fonte("Montserrat.ttf", 82, "Black")
    legs = []
    for L in mapa.get("legendas", []):
        a, b = L["out"] if L.get("out") else (tempo.out(L["src"][0]), tempo.out(L["src"][1]))
        if a is None or b is None: continue
        ws = [w.upper() for w in L["texto"].split()]
        dentro = [p for p in pal_out if a - 0.08 <= p["s"] < b - 0.02]
        if len(dentro) == len(ws):
            tempos = [p["s"] for p in dentro]
        else:
            tempos = [a + (b - a) * i / len(ws) for i in range(len(ws))]
        imgs = [legenda_rgba(ws, i, f_leg) for i in range(len(ws))]
        legs.append({"a": a, "b": b, "t": tempos, "imgs": imgs})
    legs.sort(key=lambda x: x["a"])
    for i in range(len(legs) - 1):
        nxt = legs[i + 1]["a"]
        if 0 < nxt - legs[i]["b"] < 0.6: legs[i]["b"] = nxt

    # ---- título em caixas
    tit = []
    if T:
        f_t = fonte("Anton-Regular.ttf", 138)
        dest = {d.lower().strip(".,!?") for d in T.get("destaque", [])}
        for i, ln in enumerate(T["linhas"]):
            ws = ln.split()
            ouro = any(w.lower().strip(".,!?") in dest for w in ws)
            fnt = f_t
            while fnt.getlength(ln.upper()) > 940: fnt = fonte("Anton-Regular.ttf", fnt.size - 6)
            fundo, cor = (OURO, PRETO) if ouro else (BRANCO, PRETO)
            tit.append(caixa_texto(ln.upper(), fnt, fundo, cor))
        if T.get("rotulo"):
            f_k = fonte("Montserrat.ttf", 48, "ExtraBold")
            kick = caixa_texto(T["rotulo"].upper(), f_k, PRETO, OURO, pad=(22, 8), raio=12)
            tit.insert(0, kick)
        for i in range(len(tit)): eventos.append((0.12 + 0.14 * i, "zoom1.wav" if i % 2 else "whip1.wav", 0.25))

    # ---- cartões de texto
    cards = []
    for c in mapa.get("cards", []):
        a, b = tempo.out(c["src"][0]), tempo.out(c["src"][1])
        if a is None or b is None: continue
        cards.append({"a": a, "b": b, "partes": card_rgba(c["linhas"], set(c.get("destaque", [0])))})
        eventos.append((max(a - 0.05, 0), "impact2.wav", 0.32))

    # ---- overlays (provas)
    ovs = []
    for o in mapa.get("overlays", []):
        a, b = tempo.out(o["src"][0]), tempo.out(o["src"][1])
        if a is None or b is None: continue
        o = dict(o, a=a, b=b)
        if o["tipo"] in ("prova", "imagem_cartao"):
            o["rgba"] = cartao(rel(o["arquivo"]), larg_max=o.get("largura", 960))
            if o.get("rotulo"):
                o["rot"] = caixa_texto(o["rotulo"].upper(), fonte("Anton-Regular.ttf", 76), OURO, PRETO)
            eventos.append((max(a - 0.08, 0), "whip2.wav", 0.3))
        ovs.append(o)

    for p in pls:
        if p["trans"]: eventos.append((max(p["a"] - 0.12, 0), "whip3.wav" if p["trans"] == "whip" else "zoom2.wav", 0.16))
        for e in p["punch"]: eventos.append((max(e - 0.05, 0), "zoom1.wav", 0.14))

    # ---- áudio
    mixado = trab / "mix.wav"
    mus = mapa.get("musica", str(SONS / "trilha1.m4a"))
    mixar(trab / "voz.wav", mixado, tempo.total, eventos, rel(mus) if mus else None, mapa.get("vol_musica", 0.10))

    # ---- vídeo
    ow, oh = (540, 960) if previa else (W, H)
    vf = f"vignette=angle=PI/5.5:mode=forward,scale={ow}:{oh}:flags=lanczos,format=yuv420p"
    enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                            "-i", str(mixado), "-filter:v", vf, "-af", "loudnorm=I=-14:TP=-1.2:LRA=9,apad", "-shortest",
                            "-c:v", "libx264", "-preset", "veryfast" if previa else "medium", "-crf", "23" if previa else "21",
                            "-maxrate", "5M", "-bufsize", "10M", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(saida)],
                           stdin=subprocess.PIPE)
    cap = cv2.VideoCapture(str(base))
    n = int(round(tempo.total * FPS)); pi = 0; prev = None
    shake_rnd = random.Random(5)
    for k in range(n):
        t = k / FPS
        ok, fr = cap.read()
        if not ok: fr = prev if prev is not None else np.zeros((H, W, 3), np.uint8)
        while pi < len(pls) - 1 and t >= pls[pi]["b"]: pi += 1
        p = pls[pi]; u = (t - p["a"]) / max(p["b"] - p["a"], 1e-3)
        z = p["z"] * (1 + 0.05 * (u if p["dir"] > 0 else 1 - u))
        sx = sy = 0.0
        for e in p["punch"]:
            if t >= e:
                q = (t - e) / 0.22
                z *= 1 + 0.18 * ease(q)
                if q < 1.6:
                    amp = 14 * (1 - q / 1.6)
                    sx += shake_rnd.uniform(-amp, amp); sy += shake_rnd.uniform(-amp, amp)
        # gancho visual: abre em 1,45x e bate no plano
        if t < 0.38:
            z *= 1 + 0.45 * (1 - ease_back(t / 0.38, 1.2))
        cw, ch = W / z, H / z
        cx = min(max(fx + p["dx"] * (z - 1), cw / 2), W - cw / 2)
        if z > 1.01:
            alvo_y = fy - ch * (0.13 if t < tit_ate + 0.2 else -0.03)  # durante o título o rosto desce
            cy = min(max(alvo_y, ch / 2), H - ch / 2)
        else:
            cy = H / 2
        M = np.array([[z, 0, W / 2 - z * cx + sx], [0, z, H / 2 - z * cy + sy]], np.float32)
        out = cv2.warpAffine(fr, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

        if t < 0.3:
            out = zoom_blur(out, 1 - t / 0.3)
        if t < 0.1:
            out = cv2.addWeighted(out, 0.4 + 6 * t, np.full_like(out, 255), 0.6 - 6 * t, 0)
        # transições
        for q in (pls[pi], pls[pi + 1] if pi + 1 < len(pls) else None):
            if not q or not q["trans"]: continue
            d = t - q["a"]
            if -0.1 <= d < 0.14:
                force = 1 - abs(d) / (0.1 if d < 0 else 0.14)
                out = whip(out, force, 1 if q["dir"] > 0 else -1) if q["trans"] == "whip" else zoom_blur(out, force)

        # provas
        for o in ovs:
            if not (o["a"] - 0.01 <= t < o["b"]): continue
            ui = t - o["a"]; uo = o["b"] - t; dur = o["b"] - o["a"]
            fade = min(ease(ui / 0.18), ease(uo / 0.15))
            small = cv2.GaussianBlur(cv2.resize(out, (W // 4, H // 4)), (0, 0), 7)
            bg = cv2.convertScaleAbs(cv2.resize(small, (W, H)), alpha=0.38)
            out = cv2.addWeighted(bg, fade, out, 1 - fade, 0)
            esc = (0.7 + 0.3 * ease_back(ui / 0.32)) * (1 + 0.04 * ui / dur)
            cy = o.get("y", 0.46) * H
            colar(out, o["rgba"], W / 2, cy, fade, esc)
            if "rot" in o:
                colar(out, o["rot"], W / 2, cy - o["rgba"].shape[0] * esc / 2 - 30, fade, ease_back((ui - .1) / .3))

        # cartões em tela cheia
        em_card = False
        for c in cards:
            if not (c["a"] - 0.01 <= t < c["b"]): continue
            em_card = True
            ui = t - c["a"]; uo = c["b"] - t
            fade = min(ease(ui / 0.12), ease(uo / 0.12))
            small = cv2.GaussianBlur(cv2.resize(out, (W // 4, H // 4)), (0, 0), 9)
            bg = cv2.convertScaleAbs(cv2.resize(small, (W, H)), alpha=0.28)
            out = cv2.addWeighted(bg, fade, out, 1 - fade, 0)
            hs = [pp.shape[0] for pp in c["partes"]]
            y = H * 0.44 - sum(hs) / 2
            for j, pp in enumerate(c["partes"]):
                s = ease_back((ui - 0.1 * j) / 0.28)
                if s > 0: colar(out, pp, W / 2, y + hs[j] / 2, fade, max(s, 0.01))
                y += hs[j] - 10

        # título
        if tit and t < tit_ate + 0.25:
            sai = ease((tit_ate + 0.25 - t) / 0.25) if t > tit_ate else 1
            hs = [x.shape[0] for x in tit]
            y = 360 - sum(hs) / 2 + hs[0] / 2
            for j, img in enumerate(tit):
                s = ease_back((t - 0.12 - 0.14 * j) / 0.3)
                if s > 0: colar(out, img, W / 2, y, sai, max(s, 0.01) * (0.9 + 0.1 * sai))
                y += hs[j] / 2 + (hs[j + 1] / 2 if j + 1 < len(hs) else 0) - 26

        # legenda
        if not em_card:
            for L in legs:
                if L["a"] <= t < L["b"]:
                    i = max([j for j, tt in enumerate(L["t"]) if tt <= t + 0.02] or [0])
                    pop = 1 + 0.25 * (1 - ease((t - L["a"]) / 0.1))
                    colar(out, L["imgs"][i], W / 2, Y_LEG, 1.0, pop)
                    break
        prev = out
        enc.stdin.write(out.tobytes())
    enc.stdin.close(); enc.wait()
    print("OK", saida, f"{tempo.total:.1f}s", len(pls), "planos")


if __name__ == "__main__":
    main()
