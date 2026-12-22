"""Publica o vídeo viral do dia no feed (Reel normal, não é Reel de teste).
Regra do Douglas (22/12/2026): o vídeo é mandado na conversa pelo menos 3 horas antes e sai no horário se ele não vetar.
Fila: edicao-viral/fila.tsv  (slug  entregue_em_iso  status: pronto|vetado|publicado)
Vídeo: edicao-viral/videos/<slug>/reel.mp4 e legenda.txt, servidos pelo raw do GitHub (repo público) na branch atual.
Uso: python3 publicar_viral.py [--dry-run] [slug]"""
import json, os, sys, time, datetime, subprocess, urllib.request, urllib.parse
from pathlib import Path
BASE = Path(__file__).resolve().parents[1]
G = "https://graph.facebook.com/v24.0"
IG = os.environ.get("IG_USER_ID", "17841400375483539")
T = os.environ["INSTAGRAM_ACCESS_TOKEN"]; H = {"Authorization": "Bearer " + T}
BRANCH = os.environ.get("VIRAL_BRANCH") or subprocess.run(["git", "-C", str(BASE), "rev-parse", "--abbrev-ref", "HEAD"], capture_output=True, text=True).stdout.strip()
RAW = f"https://raw.githubusercontent.com/douglasmonteiro907/instagram/{BRANCH}/edicao-viral/videos"

# Douglas (22/12/2026): não postar em 24/12, 25/12, 31/12 e 01/01
SEM_POST = {"12-24", "12-25", "12-31", "01-01"}

def api(method, path, params=None):
    data = urllib.parse.urlencode(params or {}).encode() if method == "POST" else None
    url = G + path + ("" if method == "POST" or not params else "?" + urllib.parse.urlencode(params))
    try: return json.load(urllib.request.urlopen(urllib.request.Request(url, data=data, headers=H, method=method), timeout=90))
    except urllib.error.HTTPError as e: raise SystemExit(f"ERRO API {path}: {e.read().decode()[:400]}")

def fila():
    f = BASE / "fila.tsv"
    return [l.split("\t") for l in f.read_text().splitlines() if l.strip() and not l.startswith("#")] if f.exists() else []

def main():
    dry = "--dry-run" in sys.argv; args = [a for a in sys.argv[1:] if not a.startswith("--")]
    agora = datetime.datetime.now(datetime.timezone.utc)
    hoje = (agora - datetime.timedelta(hours=3)).strftime("%m-%d")  # dia em Brasília
    if not args and hoje in SEM_POST:
        print(f"SEM POST HOJE ({hoje} está em SEM_POST): o vídeo da fila fica para o próximo dia liberado"); return
    linhas = fila()
    if args: alvo = next(l for l in linhas if l[0] == args[0])
    else:
        pend = [l for l in linhas if l[2] == "pronto" and agora - datetime.datetime.fromisoformat(l[1]) >= datetime.timedelta(hours=3)]
        if not pend: print("NADA PARA PUBLICAR (fila vazia ou entregue há menos de 3h)"); return
        alvo = pend[0]
    slug = alvo[0]; pasta = BASE / "videos" / slug
    caption = (pasta / "legenda.txt").read_text().strip()
    url = f"{RAW}/{slug}/reel.mp4"
    if urllib.request.urlopen(urllib.request.Request(url, method="HEAD"), timeout=30).status != 200: raise SystemExit("ERRO vídeo não está no GitHub: " + url)
    c = api("POST", f"/{IG}/media", {"media_type": "REELS", "video_url": url, "caption": caption, "share_to_feed": "true"})["id"]
    for _ in range(60):
        s = api("GET", f"/{c}", {"fields": "status_code,status"})
        if s.get("status_code") == "FINISHED": break
        if s.get("status_code") in ("ERROR", "EXPIRED"): raise SystemExit(f"ERRO container {c}: {s}")
        time.sleep(10)
    if dry: print(f"DRY-RUN OK {slug}: container pronto, nada publicado"); return
    m = api("POST", f"/{IG}/media_publish", {"creation_id": c})["id"]
    link = api("GET", f"/{m}", {"fields": "permalink"}).get("permalink", "")
    novas = [(l[0], l[1], "publicado" if l[0] == slug else l[2]) for l in linhas]
    (BASE / "fila.tsv").write_text("".join("\t".join(l) + "\n" for l in novas))
    with (BASE / "publicados.log").open("a") as f: f.write(f"{agora.isoformat()}\t{slug}\t{m}\t{link}\n")
    print(f"PUBLICADO {slug} {link}")

main()
