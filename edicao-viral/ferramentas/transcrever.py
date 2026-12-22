"""Transcreve com tempo por palavra. Uso: python3 transcrever.py video.mp4 palavras.json [modelo]
Modelo padrão: small (bom e rápido em CPU). Erros comuns ficam para o mapa corrigir (correcoes)."""
import sys, json, subprocess, numpy as np
from faster_whisper import WhisperModel
src, out = sys.argv[1], sys.argv[2]
raw = subprocess.run(["ffmpeg", "-v", "quiet", "-i", src, "-f", "f32le", "-ac", "1", "-ar", "16000", "-"], capture_output=True).stdout
m = WhisperModel(sys.argv[3] if len(sys.argv) > 3 else "small", device="cpu", compute_type="int8", cpu_threads=4)
segs, _ = m.transcribe(np.frombuffer(raw, np.float32), language="pt", word_timestamps=True,
    initial_prompt="Douglas Monteiro, marketing médico, consultório, clínica, pacientes, agenda, faturamento, agendamentos, secretária.")
words = [{"w": w.word.strip(), "s": round(w.start, 2), "e": round(w.end, 2)} for s in segs for w in s.words]
json.dump(words, open(out, "w"), ensure_ascii=False)
print(" ".join(f'{x["w"]}[{x["s"]:.2f}]' for x in words))
