"""Bateria de prova: sorteia ruas simuladas, mede e compara com a velocidade verdadeira.

Uso: python -m velocidade.provar --cenarios 6 --semente 2027 --saida exemplos/prova.json   (leva alguns minutos)
"""
import argparse
import json
import tempfile
from pathlib import Path

import numpy as np

from .medir import Calibracao, medir
from .simular import LONGE, PERTO, Carro, gerar


def sorteia(rng, duracao=26):
    carros, t = [], 1.5
    while t < duracao:
        vindo = bool(rng.integers(2))
        carros.append(Carro(t, float(rng.uniform(25, 95)), -2.0 if vindo else 2.0, vindo,
                            tuple(int(v) for v in rng.integers(30, 230, 3))))
        t += rng.uniform(1.2, 4)
    return carros


def passa_em(c, y):
    return c.entra_s + ((LONGE - y) if c.vindo else (y - PERTO + 3)) / (c.kmh / 3.6)


def casar(resultados, carros, fps, distancia, perto):
    """Liga cada medição ao carro verdadeiro pelo instante em que ele passou nas duas linhas."""
    pares = []
    for r in resultados:
        do_lado = [c for c in carros if c.vindo == (r["sentido"] == "A→B")]
        c = min(do_lado, key=lambda c: abs(passa_em(c, perto) - r["quadro_b"] / fps)
                + abs(passa_em(c, perto + distancia) - r["quadro_a"] / fps))
        pares.append((r, c))
    return pares


def main(argv=None):
    ap = argparse.ArgumentParser(description="Compara o medidor com velocidades conhecidas, em ruas simuladas.")
    ap.add_argument("--cenarios", type=int, default=6)
    ap.add_argument("--semente", type=int, default=2027)
    ap.add_argument("--saida", default="exemplos/prova.json")
    a = ap.parse_args(argv)
    rng, linhas, passaram, descartados = np.random.default_rng(a.semente), [], 0, 0
    with tempfile.TemporaryDirectory() as tmp:
        for k in range(a.cenarios):
            carros = sorteia(rng)
            video = Path(tmp) / f"{k}.mp4"
            cal, _ = gerar(video, carros, semente=a.semente + k)
            res, info = medir(video, Calibracao(**cal))
            passaram, descartados = passaram + len(carros), descartados + info["descartados"]
            for r, c in casar(res, carros, info["fps"], 30.0, 17.0):
                linhas.append({"cenario": k, "real_kmh": round(c.kmh, 2), "medido_kmh": round(r["kmh"], 2),
                               "erro_kmh": round(r["kmh"] - c.kmh, 2), "margem_kmh": round(r["margem"], 2),
                               "dentro_da_margem": r["kmh_min"] <= c.kmh <= r["kmh_max"]})
            video.unlink()
    e = np.abs([x["erro_kmh"] for x in linhas])
    resumo = {"semente": a.semente, "cenarios": a.cenarios, "carros_na_rua": passaram, "medidos": len(linhas),
              "descartados": descartados, "dentro_da_margem": sum(x["dentro_da_margem"] for x in linhas),
              "erro_medio_kmh": round(float(e.mean()), 2), "erro_maximo_kmh": round(float(e.max()), 2),
              "margem_media_kmh": round(float(np.mean([x["margem_kmh"] for x in linhas])), 2)}
    Path(a.saida).write_text(json.dumps({"resumo": resumo, "carros": linhas}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(resumo, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
