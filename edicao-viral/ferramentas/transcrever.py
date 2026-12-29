"""Transcreve com tempo por palavra. Uso: python3 transcrever.py video.mp4 palavras.json [modelo]
Modelo padrão: small (bom e rápido em CPU). Erros comuns ficam para o mapa corrigir (correcoes)."""
import sys, json, subprocess, numpy as np
from faster_whisper import WhisperModel
src, out = sys.argv[1], sys.argv[2]
raw = subprocess.run(["ffmpeg", "-v", "quiet", "-i", src, "-f", "f32le", "-ac", "1", "-ar", "16000", "-"], capture_output=True).stdout
m = WhisperModel(sys.argv[3] if len(sys.argv) > 3 else "small", device="cpu", compute_type="int8", cpu_threads=4)
segs, _ = m.transcribe(np.frombuffer(raw, np.float32), language="pt", word_timestamps=True,
    condition_on_previous_text=False,
    initial_prompt="Ãh, é... eu, eu acho que, é, a gente, a gente vai, hum, então. Douglas Monteiro, marketing médico, consultório, clínica, pacientes, agenda, faturamento, agendamentos, secretária.")
# O áudio de alguns .MOV começa depois do vídeo (start_time > 0): soma esse atraso para os tempos baterem com o vídeo.
try:
    off = float(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a:0", "-show_entries", "stream=start_time",
        "-of", "csv=p=0", src], capture_output=True, text=True).stdout.strip() or 0)
except ValueError:
    off = 0.0
words = [{"w": w.word.strip(), "s": round(w.start + off, 2), "e": round(w.end + off, 2)} for s in segs for w in s.words]
json.dump(words, open(out, "w"), ensure_ascii=False)
print(" ".join(f'{x["w"]}[{x["s"]:.2f}]' for x in words))
