#!/bin/bash
# Baixa um arquivo do Drive (pasta com link aberto). Uso: baixar.sh <file_id> <destino>
set -e
curl -sfL --retry 3 -o "$2" "https://drive.usercontent.google.com/download?id=$1&export=download&confirm=t"
if file "$2" | grep -qi html; then echo "ERRO: o Drive devolveu HTML (pasta sem link aberto?)"; rm -f "$2"; exit 1; fi
ls -la "$2"
