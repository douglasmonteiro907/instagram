"""Renderiza um Reel 1080x1920 a partir de um mapa de edição (JSON).

Uso: python3 renderizar.py mapa.json saida.mp4 [--previa]   (--previa = só 540x960, mais rápido)

O mapa (ver PADRAO.md e exemplo-mapa.json) diz:
  fonte          vídeo bruto
  palavras       transcrição com tempo por palavra (transcrever.py)
  segmentos      trechos do bruto [ini, fim] em segundos, NA ORDEM em que vão aparecer
                 (o gancho falado pode vir de qualquer ponto do vídeo)
  titulo         {"linhas": [...], "destaque": [...], "ate": 4.0}  título fixo no topo
  legendas       [{"src": [ini, fim], "texto": "...", "destaque": ["palavra"]}]  (tempo do bruto)
  overlays       [{"tipo": "prova"|"take"|"imagem", "src": [ini, fim], "arquivo": ..., ...}]
  enfase         [tempo_src, ...]  momentos de punch-in (zoom rápido) na fala
  transicoes     "auto" (zoom-blur nas emendas de segmento) ou lista de tempos de saída
Tudo que é tempo é do BRUTO (src); o renderizador converte para o tempo do vídeo final.
"""
import json, math, subprocess, sys, os, random
from pathlib import Path
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

AQUI = Path(__file__).resolve().parent
FONTES = AQUI.parent / "fontes"
W, H, FPS = 1080, 1920, 30
OURO = (201, 168, 106)
BRANCO = (246, 242, 234)

def fonte(nome, tam, peso=None):
    f = ImageFont.truetype(str(FONTES / nome), tam)
    if peso:
        try: f.set_variation_by_name(peso)
        except Exception: pass
    return f

def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode: raise SystemExit("ERRO " + " ".join(cmd[:6]) + "\n" + r.stderr[-1500:])
    return r.stdout

# ---------------------------------------------------------------- base (corte + cor + voz)
GRADE = ("scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30,"
         "eq=contrast=1.07:saturation=0.93:gamma=0.97,"
         "colorbalance=rs=-0.02:gs=0.0:bs=0.03:rh=0.03:gh=0.01:bh=-0.03,"
         "curves=all='0/0.02 0.25/0.22 0.75/0.79 1/0.98',unsharp=5:5:0.35")
VOZ = "highpass=f=80,lowpass=f=14000,afftdn=nf=-28,acompressor=threshold=0.08:ratio=3:attack=8:release=180:makeup=2"

def montar_base(fonte_video, segs, pasta):
    chave = json.dumps([str(fonte_video), segs])
    if (pasta / "base.key").exists() and (pasta / "base.key").read_text() == chave and (pasta / "voz.wav").exists():
        return pasta / "base.mp4"
    parts, labels, entradas = [], [], []
    for i, (a, b) in enumerate(segs):
        d = b - a
        # uma entrada por trecho (-ss/-t): trechos fora de ordem ou repetidos não acumulam quadros na memória
        entradas += ["-ss", f"{a:.3f}", "-t", f"{d:.3f}", "-i", str(fonte_video)]
        parts.append(f"[{i}:v]setpts=PTS-STARTPTS[v{i}];"
                     f"[{i}:a]asetpts=PTS-STARTPTS,afade=t=in:d=0.012,afade=t=out:st={max(0,d-0.015):.3f}:d=0.015[a{i}];")
        labels.append(f"[v{i}][a{i}]")
    fc = "".join(parts) + "".join(labels) + f"concat=n={len(segs)}:v=1:a=1[vc][ac];[vc]{GRADE}[vo];[ac]{VOZ}[ao]"
    base = pasta / "base.mp4"
    run(["ffmpeg", "-y", "-v", "error", *entradas, "-filter_complex", fc, "-map", "[vo]", "-map", "[ao]",
         "-c:v", "libx264", "-crf", "16", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-c:a", "pcm_s16le", str(base)])
    run(["ffmpeg", "-y", "-v", "error", "-i", str(base), "-vn", "-ac", "2", "-ar", "48000", str(pasta / "voz.wav")])
    (pasta / "base.key").write_text(chave)
    return base

# ---------------------------------------------------------------- mapa de tempo
class Tempo:
    def __init__(self, segs):
        self.segs = segs; self.ini_out = []; t = 0
        for a, b in segs: self.ini_out.append(t); t += b - a
        self.total = t
    def out(self, src, prefer_fim=False):
        """tempo do bruto -> tempo final (None se o trecho foi cortado)"""
        best = None
        for (a, b), o in zip(self.segs, self.ini_out):
            if a - 0.05 <= src <= b + 0.05:
                return o + min(max(src - a, 0), b - a)
            # mais próximo, para tolerar cortes de silêncio
            dist = min(abs(src - a), abs(src - b))
            if best is None or dist < best[0]:
                best = (dist, o + (0 if src < a else b - a))
        return best[1] if best and best[0] < 0.6 else None
    def juncoes(self):
        return self.ini_out[1:]

# ---------------------------------------------------------------- rosto (âncora do zoom)
def centro_rosto(base):
    cap = cv2.VideoCapture(str(base)); n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    casc = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
    pts = []
    for k in range(12):
        cap.set(cv2.CAP_PROP_POS_FRAMES, int(n * (k + .5) / 12)); ok, f = cap.read()
        if not ok: continue
        g = cv2.cvtColor(cv2.resize(f, (540, 960)), cv2.COLOR_BGR2GRAY)
        fs = casc.detectMultiScale(g, 1.1, 5, minSize=(90, 90))
        if len(fs):
            x, y, w, h = max(fs, key=lambda r: r[2] * r[3]); pts.append((2 * (x + w / 2), 2 * (y + h / 2), 2 * h))
    cap.release()
    if not pts: return W / 2, H * 0.38, 500
    a = np.median(np.array(pts), axis=0); return float(a[0]), float(a[1]), float(a[2])

# ---------------------------------------------------------------- planos (corte a cada 1,5–2 s)
def planos(tempo, palavras_out, enfase_out, rnd):
    bordas = [0.0] + tempo.juncoes() + [tempo.total]
    fins_palavra = sorted(p["e"] for p in palavras_out)
    cortes = set()
    for a, b in zip(bordas, bordas[1:]):
        t = a
        while b - t > 2.3:
            alvo = t + rnd.uniform(1.5, 2.0)
            cands = [x for x in fins_palavra if t + 1.4 <= x <= t + 2.1]
            nt = min(cands, key=lambda x: abs(x - alvo)) if cands else alvo
            cortes.add(round(nt, 3)); t = nt
    cortes = sorted(cortes | set(round(x, 3) for x in bordas))
    niveis = [1.0, 1.2, 1.08, 1.3, 1.14, 1.24]
    res, ult = [], None
    for i, (a, b) in enumerate(zip(cortes, cortes[1:])):
        if b - a < 0.05: continue
        z = niveis[i % len(niveis)]
        if z == ult: z = niveis[(i + 1) % len(niveis)]
        ult = z
        res.append({"a": a, "b": b, "z": z, "dir": 1 if i % 2 == 0 else -1, "dx": rnd.uniform(-40, 40)})
    for p in res:
        p["punch"] = [e for e in enfase_out if p["a"] <= e < p["b"]]
    return res

def ease(x): x = min(max(x, 0), 1); return x * x * (3 - 2 * x)

# ---------------------------------------------------------------- textos
def texto_rgba(linhas, fnt, cores, sombra=True, espaco=1.08, contorno=0):
    """linhas: lista de lista de (palavra, cor). Retorna RGBA centralizado."""
    medidas = []
    for ln in linhas:
        ws = [fnt.getlength(w + " ") for w, _ in ln]; medidas.append(ws)
    asc, desc = fnt.getmetrics(); lh = int((asc + desc) * espaco)
    larg = int(max(sum(m) for m in medidas)) + 40
    alt = lh * len(linhas) + 40
    img = Image.new("RGBA", (larg, alt), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    for i, (ln, ms) in enumerate(zip(linhas, medidas)):
        x = (larg - sum(ms) + fnt.getlength(" ")) / 2; y = 20 + i * lh
        for (w, c), m in zip(ln, ms):
            d.text((x, y), w, font=fnt, fill=c + (255,), stroke_width=contorno, stroke_fill=(10, 10, 10, 255))
            x += m
    if sombra:
        a = np.array(img)[:, :, 3]
        sh = Image.fromarray(a).filter(ImageFilter.GaussianBlur(10))
        base = Image.new("RGBA", img.size, (0, 0, 0, 0)); base.putalpha(sh.point(lambda v: int(v * .75)))
        base.alpha_composite(img); img = base
    return np.array(img)

def quebra(palavras, fnt, maxw):
    linhas, atual = [], []
    for w in palavras:
        if atual and fnt.getlength(" ".join(x for x, _ in atual + [w])) > maxw:
            linhas.append(atual); atual = []
        atual.append(w)
    if atual: linhas.append(atual)
    return linhas

def colar(dst, rgba, cx, cy, alfa=1.0, escala=1.0):
    if escala != 1.0:
        rgba = cv2.resize(rgba, (max(1, int(rgba.shape[1] * escala)), max(1, int(rgba.shape[0] * escala))), interpolation=cv2.INTER_LINEAR)
    h, w = rgba.shape[:2]; x0, y0 = int(cx - w / 2), int(cy - h / 2)
    X0, Y0, X1, Y1 = max(x0, 0), max(y0, 0), min(x0 + w, dst.shape[1]), min(y0 + h, dst.shape[0])
    if X1 <= X0 or Y1 <= Y0: return
    src = rgba[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0]
    a = src[:, :, 3:4].astype(np.uint16) * int(alfa * 256) >> 8
    reg = dst[Y0:Y1, X0:X1]
    dst[Y0:Y1, X0:X1] = ((src[:, :, :3].astype(np.uint16) * a + reg.astype(np.uint16) * (255 - a)) // 255).astype(np.uint8)

def cartao(img_path, larg_max=940, alt_max=1100, raio=30):
    im = Image.open(img_path).convert("RGB")
    s = min(larg_max / im.width, alt_max / im.height); im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
    m = Image.new("L", im.size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, im.width - 1, im.height - 1], raio, fill=255)
    pad = 60; out = Image.new("RGBA", (im.width + 2 * pad, im.height + 2 * pad), (0, 0, 0, 0))
    sh = Image.new("L", out.size, 0); ImageDraw.Draw(sh).rounded_rectangle([pad, pad + 14, pad + im.width, pad + im.height + 14], raio, fill=170)
    sh = sh.filter(ImageFilter.GaussianBlur(24)); out.putalpha(sh)
    borda = Image.new("RGBA", (im.width + 4, im.height + 4), (0, 0, 0, 0))
    ImageDraw.Draw(borda).rounded_rectangle([0, 0, im.width + 3, im.height + 3], raio + 2, outline=OURO + (200,), width=2)
    rgba = im.convert("RGBA"); rgba.putalpha(m)
    out.alpha_composite(rgba, (pad, pad)); out.alpha_composite(borda, (pad - 2, pad - 2))
    return np.array(out)[:, :, [2, 1, 0, 3]]  # BGR

# ---------------------------------------------------------------- render
def main():
    mapa_path = Path(sys.argv[1]); saida = Path(sys.argv[2]); previa = "--previa" in sys.argv
    mapa = json.loads(mapa_path.read_text()); pasta_mapa = mapa_path.parent
    trab = pasta_mapa / "_trab"; trab.mkdir(exist_ok=True)
    rnd = random.Random(mapa.get("semente", 7))
    rel = lambda p: (pasta_mapa / p) if not os.path.isabs(p) else Path(p)
    segs = [tuple(s) for s in mapa["segmentos"]]
    tempo = Tempo(segs)
    base = montar_base(rel(mapa["fonte"]), segs, trab)
    fx, fy, fh = mapa["rosto"] if mapa.get("rosto") else centro_rosto(base)  # "rosto": [x, y, altura] quando o rosto está de perfil
    palavras = json.loads(rel(mapa["palavras"]).read_text())
    pal_out = []
    for p in palavras:
        s, e = tempo.out(p["s"]), tempo.out(p["e"])
        if s is not None and e is not None and e >= s: pal_out.append({"w": p["w"], "s": s, "e": e})
    enf = [x for x in (tempo.out(t) for t in mapa.get("enfase", [])) if x is not None]
    pls = planos(tempo, pal_out, enf, rnd)
    trans = tempo.juncoes() if mapa.get("transicoes", "auto") == "auto" else [tempo.out(t) for t in mapa["transicoes"]]
    trans = [t for t in trans if t]

    # legendas
    f_leg = fonte("Montserrat.ttf", 66, "ExtraBold")
    legs = []
    for L in mapa.get("legendas", []):
        a, b = L["out"] if L.get("out") else (tempo.out(L["src"][0]), tempo.out(L["src"][1]))  # "out": tempos do vídeo final (trecho repetido)
        if a is None or b is None: continue
        dest = {d.lower().strip(".,!?") for d in L.get("destaque", [])}
        ws = [(w.upper(), OURO if w.lower().strip(".,!?") in dest else BRANCO) for w in L["texto"].split()]
        rgba = texto_rgba(quebra(ws, f_leg, 900), f_leg, None, contorno=0)
        legs.append((a, b, rgba[:, :, [2, 1, 0, 3]]))
    legs.sort(key=lambda x: x[0])
    for i in range(len(legs) - 1):  # cada legenda fica até a próxima entrar (sem piscar)
        a, b, r = legs[i]; nxt = legs[i + 1][0]
        if 0 < nxt - b < 0.6: legs[i] = (a, nxt, r)

    # título fixo
    T = mapa.get("titulo")
    tit = None; kick = None
    if T:
        f_t = fonte("Playfair.ttf", 96, "Bold")
        dest = {d.lower() for d in T.get("destaque", [])}
        linhas = [[(w, OURO if w.lower().strip(".,!?") in dest else BRANCO) for w in ln.split()] for ln in T["linhas"]]
        trgba = texto_rgba(linhas, f_t, None, espaco=1.12)[:, :, [2, 1, 0, 3]]
        if trgba.shape[1] > 1000:  # título sempre cabe na tela
            k = 1000 / trgba.shape[1]; trgba = cv2.resize(trgba, (1000, int(trgba.shape[0] * k)), interpolation=cv2.INTER_AREA)
        tit = (trgba, float(T.get("ate", 4.0)))
        f_k = fonte("Montserrat.ttf", 36, "SemiBold")
        kicker = T.get("rotulo")
        kick = texto_rgba([[(c, OURO) for c in kicker.upper().split()]], f_k, None, sombra=True)[:, :, [2, 1, 0, 3]] if kicker else None

    # overlays
    ovs = []
    for o in mapa.get("overlays", []):
        a, b = tempo.out(o["src"][0]), tempo.out(o["src"][1])
        if a is None or b is None: print("AVISO overlay fora do corte:", o); continue
        o = dict(o, a=a, b=b)
        if o["tipo"] in ("prova", "imagem_cartao"):
            o["rgba"] = cartao(rel(o["arquivo"]), larg_max=o.get("largura", 940))
            if o.get("rotulo"):
                fr = fonte("Playfair.ttf", 64, "Bold")
                o["rot"] = texto_rgba([[(w, OURO) for w in o["rotulo"].split()]], fr, None)[:, :, [2, 1, 0, 3]]
        elif o["tipo"] == "imagem":
            im = cv2.imread(str(rel(o["arquivo"])))
            s = max(W / im.shape[1], H / im.shape[0]) * 1.12
            o["img"] = cv2.resize(im, (int(im.shape[1] * s), int(im.shape[0] * s)), interpolation=cv2.INTER_AREA)
        elif o["tipo"] == "take":
            o["cap"] = cv2.VideoCapture(str(rel(o["arquivo"])))
            o["cap"].set(cv2.CAP_PROP_POS_MSEC, 1000 * o.get("take_ini", 0))
        ovs.append(o)

    # encoder
    ow, oh = (540, 960) if previa else (W, H)
    vf = f"vignette=angle=PI/5.2:mode=forward,noise=alls=3:allf=t,scale={ow}:{oh}:flags=lanczos,format=yuv420p"
    enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                            "-i", str(trab / "voz.wav"), "-filter:v", vf,
                            "-af", "loudnorm=I=-14:TP=-1.2:LRA=9,apad", "-shortest",
                            "-c:v", "libx264", "-preset", "veryfast" if previa else "medium", "-crf", "23" if previa else "21",
                            "-maxrate", "5M", "-bufsize", "10M", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(saida)],
                           stdin=subprocess.PIPE)
    cap = cv2.VideoCapture(str(base))
    n = int(round(tempo.total * FPS))
    pi = 0; prev_out = None
    for k in range(n):
        t = k / FPS
        ok, fr = cap.read()
        if not ok: fr = prev_out if prev_out is not None else np.zeros((H, W, 3), np.uint8)
        while pi < len(pls) - 1 and t >= pls[pi]["b"]: pi += 1
        p = pls[pi]; u = (t - p["a"]) / max(p["b"] - p["a"], 1e-3)
        z = p["z"] * (1 + 0.035 * (u if p["dir"] > 0 else 1 - u))
        for e in p["punch"]:
            z *= 1 + 0.16 * ease((t - e) / 0.28) if t >= e else 1
        # crop em torno do rosto (rosto fica no terço superior)
        cw, ch = W / z, H / z
        cx = min(max(fx + p["dx"] * (z - 1), cw / 2), W - cw / 2)
        cy = min(max(fy + ch * 0.04, ch / 2), H - ch / 2) if z > 1.01 else H / 2
        M = np.array([[z, 0, W / 2 - z * cx], [0, z, H / 2 - z * cy]], np.float32)
        out = cv2.warpAffine(fr, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

        # transição zoom-blur nas emendas
        for tj in trans:
            dtj = t - tj
            if -0.1 <= dtj < 0.17:
                force = 1 - abs(dtj) / 0.17
                acc = out.astype(np.uint16); m = 1
                for s in (1.03, 1.06, 1.1):
                    ss = 1 + (s - 1) * force
                    Mz = np.array([[ss, 0, W / 2 * (1 - ss)], [0, ss, H * .4 * (1 - ss)]], np.float32)
                    acc += cv2.warpAffine(out, Mz, (W, H), borderMode=cv2.BORDER_REFLECT); m += 1
                out = (acc // m).astype(np.uint8)
                if dtj >= 0 and dtj < 0.07:  # flash dourado sutil
                    out = cv2.addWeighted(out, 0.85, np.full_like(out, (150, 190, 230)), 0.15, 0)

        # overlays
        for o in ovs:
            if not (o["a"] - 0.01 <= t < o["b"]): continue
            ui = (t - o["a"]); uo = (o["b"] - t); dur = o["b"] - o["a"]
            fade = min(ease(ui / 0.22), ease(uo / 0.15))
            if o["tipo"] in ("prova", "imagem_cartao"):
                small = cv2.resize(out, (W // 4, H // 4)); small = cv2.GaussianBlur(small, (0, 0), 9)
                bg = cv2.resize(small, (W, H)); bg = cv2.convertScaleAbs(bg, alpha=0.42)
                out = cv2.addWeighted(bg, fade, out, 1 - fade, 0)
                esc = (0.88 + 0.12 * ease(ui / 0.3)) * (1 + 0.035 * ui / dur)
                cy = o.get("y", 0.42) * H
                colar(out, o["rgba"], W / 2, cy, fade, esc)
                if "rot" in o:
                    colar(out, o["rot"], W / 2, cy - o["rgba"].shape[0] * esc / 2 - 20, ease((ui - .15) / .25) * fade)
            elif o["tipo"] == "imagem":
                im = o["img"]; zz = 1 + 0.06 * ui / dur
                M = np.array([[zz, 0, W / 2 - zz * im.shape[1] / 2], [0, zz, H / 2 - zz * im.shape[0] / 2]], np.float32)
                lay = cv2.warpAffine(im, M, (W, H), borderMode=cv2.BORDER_REFLECT)
                out = cv2.addWeighted(lay, fade, out, 1 - fade, 0)
            elif o["tipo"] == "take":
                ok2, tf = o["cap"].read()
                if ok2:
                    s = max(W / tf.shape[1], H / tf.shape[0]) * (1.05 + 0.05 * ui / dur)
                    M = np.array([[s, 0, W / 2 - s * tf.shape[1] / 2], [0, s, H / 2 - s * tf.shape[0] / 2]], np.float32)
                    lay = cv2.warpAffine(tf, M, (W, H), borderMode=cv2.BORDER_REFLECT)
                    lay = cv2.convertScaleAbs(lay, alpha=1.05, beta=-6)
                    out = cv2.addWeighted(lay, fade, out, 1 - fade, 0)

        # gradiente escuro embaixo das legendas e em cima do título
        out[1180:1600] = (out[1180:1600].astype(np.uint16) * GRAD_BAIXO // 255).astype(np.uint8)
        if tit and t < tit[1] + 0.3:
            ft = min(ease(t / 0.3), ease((tit[1] - t) / 0.25) if t > tit[1] - 0.25 else 1)
            g = (255 - (255 - GRAD_TOPO) * ft).astype(np.uint16)
            out[:640] = (out[:640].astype(np.uint16) * g // 255).astype(np.uint8)
            if ft > 0:
                ytit = 300 - 18 * (1 - ease(t / 0.35))
                if kick is not None: colar(out, kick, W / 2, ytit - tit[0].shape[0] / 2 - 18, ft)
                colar(out, tit[0], W / 2, ytit, ft)
        # legenda ativa
        for a, b, r in legs:
            if a <= t < b:
                pop = 1 + 0.07 * (1 - ease((t - a) / 0.12))
                colar(out, r, W / 2, 1370, min(1, ease((t - a) / 0.06)), pop)
                break
        prev_out = out
        enc.stdin.write(out.tobytes())
    enc.stdin.close(); enc.wait()
    print("OK", saida, f"{tempo.total:.1f}s", len(pls), "planos")

_gy = np.linspace(0, 1, 420)
GRAD_BAIXO = (255 - 150 * np.sin(np.clip(_gy, 0, 1) * math.pi) ** 1.2).astype(np.uint16)[:, None, None]
_gt = np.linspace(1, 0, 640)
GRAD_TOPO = (255 - 170 * _gt ** 1.5)[:, None, None]

if __name__ == "__main__":
    main()
