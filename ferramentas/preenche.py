#!/usr/bin/env python3
"""Leva os números de exemplos/prova.json para um texto com @@MED@@ etc. Uso: preenche.py entrada saida"""
import json
import sys
from pathlib import Path

r = json.loads((Path(__file__).resolve().parent.parent / "exemplos/prova.json").read_text())["resumo"]
v = lambda x: str(x).replace(".", ",")
t = Path(sys.argv[1]).read_text()
for k, x in {"RUA": r["carros_na_rua"], "MED": r["medidos"], "DES": r["descartados"], "MAX": v(r["erro_maximo_kmh"]),
             "NAO": r["carros_na_rua"] - r["medidos"] - r["descartados"], "MEDIO": v(r["erro_medio_kmh"]),
             "MARG": v(r["margem_media_kmh"])}.items():
    t = t.replace(f"@@{k}@@", str(x))
assert r["medidos"] == r["dentro_da_margem"], "o texto diz que todos ficaram dentro da margem; confira"
Path(sys.argv[2]).write_text(t)
