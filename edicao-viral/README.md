# Edição viral automática (@eusoudouglasmonteiro)

- `PADRAO.md`: as regras de edição combinadas com o Douglas e o passo a passo de cada vídeo.
- `ferramentas/`: baixar do Drive, transcrever, planejar, esconder nome/foto das provas, renderizar e publicar.
- `provas/catalogo.tsv` e `takes/catalogo.tsv`: o que tem em cada arquivo das pastas do Drive (sem nomes de clientes).
- `estado.json`: brutos do Drive já vistos e o que foi feito com cada um.
- `fila.tsv`: vídeos prontos esperando o horário (status pronto|vetado|publicado).
- `videos/<slug>/`: reel.mp4, legenda.txt e mapa.json de cada vídeo publicado.

Dependências: `pip install faster-whisper "opencv-python-headless<5" pillow-heif` e ffmpeg.
As imagens de prova social NÃO ficam neste repositório (é público): são baixadas da pasta privada na hora e só entram no vídeo já censuradas.
