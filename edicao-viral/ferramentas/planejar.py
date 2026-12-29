"""Ajuda a montar o mapa de edição.
- segmentos_por_fala(palavras, ini, fim): trechos sem silêncios longos dentro de [ini, fim]
- legendas_auto(palavras, segmentos, correcoes, destaques): blocos de 2 a 4 palavras
Uso por linha de comando (rascunho do mapa):
  python3 planejar.py palavras.json > rascunho.json
"""
import json, re, sys

def segmentos_por_fala(pal, ini=0, fim=1e9, gap=0.3, pad_a=0.06, pad_b=0.14):
    ws = [p for p in pal if p["s"] >= ini - 0.01 and p["e"] <= fim + 0.01]
    segs, cur = [], None
    for p in ws:
        if cur and p["s"] - cur[1] <= gap: cur[1] = p["e"]
        else:
            if cur: segs.append(cur)
            cur = [p["s"], p["e"]]
    if cur: segs.append(cur)
    out = []
    for i, (a, b) in enumerate(segs):
        a2 = max(a - pad_a, out[-1][1] if out else 0); b2 = b + pad_b
        if i + 1 < len(segs): b2 = min(b2, segs[i + 1][0] - 0.02)
        out.append([round(a2, 2), round(b2, 2)])
    return out

CURTAS = {"a","o","as","os","e","de","do","da","dos","das","que","um","uma","no","na","nos","nas","em","se","eu","te","seu","sua","pra","para","com","por","é","ou","mas","ele","ela","você","tanto"}

def legendas_auto(pal, segs, correcoes=None, destaques=(), max_pal=3, max_chars=20):
    correcoes = correcoes or {}
    dest = [d.lower() for d in destaques]
    legs = []
    for a, b in segs:
        ws = [p for p in pal if p["s"] >= a - 0.12 and p["s"] < b and p["e"] <= b + 0.05]
        grupo = []
        def fecha():
            if not grupo: return
            txt = " ".join(g["w"] for g in grupo)
            for k, v in correcoes.items(): txt = re.sub(rf"\b{re.escape(k)}\b", v, txt, flags=re.I)
            txt = txt.replace(",", "").rstrip(".")
            legs.append({"src": [grupo[0]["s"], grupo[-1]["e"]], "texto": txt,
                         "destaque": [w for w in txt.split() if w.lower().strip("?!") in dest]})
            grupo.clear()
        for p in ws:
            if grupo and (len(grupo) >= max_pal or len(" ".join(g["w"] for g in grupo + [p])) > max_chars):
                # não termina bloco com palavra solta (a, o, de, que...): leva ela para o próximo
                sobra = []
                while len(grupo) > 1 and grupo[-1]["w"].lower() in CURTAS:
                    sobra.insert(0, grupo.pop())
                fecha(); grupo.extend(sobra)
            grupo.append(p)
            if re.search(r"[.,?!]$", p["w"]): fecha()
        fecha()
    return legs

if __name__ == "__main__":
    pal = json.load(open(sys.argv[1]))
    segs = segmentos_por_fala(pal)
    print(json.dumps({"segmentos": segs, "legendas": legendas_auto(pal, segs)}, ensure_ascii=False, indent=1))
