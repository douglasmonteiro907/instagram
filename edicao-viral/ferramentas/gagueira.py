"""Corta gaguejadas (pedido do Douglas, 29/12/2026: "Precisa cortar as partes que eu gaguejo").

cortar(pal, segs) devolve novos segmentos sem:
  - palavra ou par de palavras repetido logo em seguida ("eu eu", "a gente a gente"): fica só a última vez;
  - hesitações ("é...", "ãh", "hum", "ahn", "éé") e palavras cortadas pelo whisper (terminam em "-" ou "...").
Também devolve a lista do que cortou, para conferir.
"""
import re

HESIT = {"ãh", "ah", "ahn", "hum", "hmm", "éé", "eh", "é...", "ã", "uh"}


def limpa(w): return re.sub(r"[^\wà-ú]", "", w.lower())


def hesit(w):
    t = w["w"].strip().lower()
    return limpa(t) in HESIT or t in HESIT or t in ("é,", "é...", "é…")


def verbatim(src, segs):
    """Retranscreve cada segmento sozinho (o whisper só mostra a gaguejada em trechos curtos)."""
    import subprocess, json, tempfile, os
    aqui = os.path.dirname(os.path.abspath(__file__))
    pal = []
    for a, b in segs:
        with tempfile.TemporaryDirectory() as td:
            wav, js = os.path.join(td, "s.wav"), os.path.join(td, "s.json")
            subprocess.run(["ffmpeg", "-v", "error", "-ss", str(max(a - 0.05, 0)), "-to", str(b + 0.05), "-i", src, "-vn", "-ac", "1", "-y", wav])
            subprocess.run(["python3", os.path.join(aqui, "transcrever.py"), wav, js], capture_output=True)
            for w in json.load(open(js)):
                pal.append({"w": w["w"], "s": round(w["s"] + max(a - 0.05, 0), 2), "e": round(w["e"] + max(a - 0.05, 0), 2)})
    return pal


def cortar(pal, segs, gap_max=0.9):
    ws = [w for w in pal if any(a <= w["s"] < b for a, b in segs)]
    tirar = []
    for i, w in enumerate(ws):
        t = w["w"].strip()
        if hesit(w) or (t.endswith("-") and len(t) > 1):
            tirar.append((w["s"] - 0.03, (ws[i + 1]["s"] - 0.03) if i + 1 < len(ws) else w["e"], t)); continue
        for n in (1, 2, 3):
            if i + 2 * n > len(ws): break
            a = [limpa(x["w"]) for x in ws[i:i + n]]
            feito = False
            for pulo in (0, 1):
                j = i + n + pulo
                if pulo and not (j - 1 < len(ws) and hesit(ws[j - 1])): continue
                b = [limpa(x["w"]) for x in ws[j:j + n]]
                if j + n <= len(ws) and a == b and all(a) and ws[j]["s"] - ws[j - 1]["e"] < gap_max and ws[j]["s"] - ws[i]["s"] < 3.0:
                    if n == 1 and not pulo and a[0] in {"não", "muito", "isso", "sim"}: continue   # repetição de ênfase
                    tirar.append((w["s"] - 0.03, ws[j]["s"] - 0.03, " ".join(x["w"] for x in ws[i:j])))
                    feito = True; break
            if feito: break
    novos = []
    for a, b in segs:
        cur = a
        for x0, x1, _ in sorted(tirar):
            if cur <= x0 < b:
                if x0 - cur > 0.15: novos.append([round(cur, 2), round(x0, 2)])
                cur = max(cur, x1)
        if b - cur > 0.15: novos.append([round(cur, 2), round(b, 2)])
    return novos, tirar
