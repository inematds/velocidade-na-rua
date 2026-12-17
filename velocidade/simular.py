"""Rua simulada em 3D, com velocidade conhecida: serve para provar (ou reprovar) o medidor.

Uso: python -m velocidade.simular --saida exemplos/
A câmera tem altura, inclinação e perspectiva; o medidor só recebe o vídeo, nunca o gabarito.
"""
import argparse
import json
from dataclasses import dataclass
from pathlib import Path

import cv2
import numpy as np


@dataclass
class Camera:
    largura: int = 1280
    altura_px: int = 720
    altura_m: float = 6.5
    inclinacao: float = 15.0  # graus para baixo
    foco: float = 1150.0

    def projeta(self, pts):
        """Mundo (x direita, y para frente, z para cima) em pixels."""
        p = np.asarray(pts, float)
        a = np.radians(self.inclinacao)
        x, y, z = p[:, 0], p[:, 1], p[:, 2] - self.altura_m
        prof = y * np.cos(a) - z * np.sin(a)
        baixo = -y * np.sin(a) - z * np.cos(a)
        prof = np.maximum(prof, 0.5)
        return np.stack([self.largura / 2 + self.foco * x / prof, self.altura_px / 2 + self.foco * baixo / prof], 1)


@dataclass
class Carro:
    entra_s: float
    kmh: float
    x: float  # centro da faixa, em metros
    vindo: bool  # True: vem na direção da câmera
    cor: tuple
    comprimento: float = 4.3
    largura: float = 1.8
    altura: float = 1.45


LONGE, PERTO = 95.0, 6.0


def cenario():
    """Dez carros, dois sentidos. As velocidades são o gabarito."""
    cores = [(60, 60, 200), (225, 225, 225), (150, 90, 40), (60, 160, 210), (90, 90, 95), (70, 130, 60)]
    esquema = [(1.5, 38, True), (3.0, 52, False), (6.5, 61, True), (8.5, 33, False), (12.5, 47, True),
               (15.0, 72, False), (17.5, 84, True), (20.0, 44, False), (22.5, 56, True), (25.5, 29, False)]
    return [Carro(t, v, -2.0 if vindo else 2.0, vindo, cores[i % len(cores)]) for i, (t, v, vindo) in enumerate(esquema)]


def _poli(im, pts, cor):
    cv2.fillPoly(im, [np.round(pts * 16).astype(np.int32)], cor, cv2.LINE_AA, 4)


def _fundo(cam, semente=7):
    rng = np.random.default_rng(semente)
    h, w = cam.altura_px, cam.largura
    im = np.zeros((h, w, 3), np.uint8)
    horizonte = int(cam.projeta([[0, 5000, 0]])[0][1])
    for y in range(h):
        f = min(1, max(0, y / max(1, horizonte)))
        im[y] = (np.array([205, 165, 120]) * (1 - f) + np.array([235, 220, 200]) * f) if y < horizonte else (66, 92, 78)
    for lado in (-1, 1):  # casario e árvores ao fundo
        for y in range(150, 8, -9):
            alt, larg = rng.uniform(4, 9), rng.uniform(5, 8)
            x1, x2 = lado * 9.5, lado * (9.5 + larg)
            tom = rng.uniform(0.55, 1.0)
            cor = tuple(int(c * tom) for c in [(150, 170, 190), (120, 150, 200), (165, 160, 150)][rng.integers(3)])
            f = cam.projeta([[x1, y, 0], [x1, y, alt], [x2, y, alt], [x2, y, 0]])
            l = cam.projeta([[x1, y, 0], [x1, y, alt], [x1, y + 8, alt], [x1, y + 8, 0]])
            _poli(im, l, tuple(int(c * 0.72) for c in cor))
            _poli(im, f, cor)
            for k in range(1, 4):
                j = cam.projeta([[x1, y + 2 * k - .6, 1.4], [x1, y + 2 * k - .6, 2.8], [x1, y + 2 * k + .6, 2.8], [x1, y + 2 * k + .6, 1.4]])
                _poli(im, j, (70, 62, 55))
    _poli(im, cam.projeta([[-7.5, 3, 0], [-7.5, 900, 0], [7.5, 900, 0], [7.5, 3, 0]]), (148, 152, 155))  # calçada
    _poli(im, cam.projeta([[-4.6, 3, 0], [-4.6, 900, 0], [4.6, 900, 0], [4.6, 3, 0]]), (74, 72, 70))  # asfalto
    for x in (-4.3, 4.3):
        _poli(im, cam.projeta([[x - .07, 3, 0], [x - .07, 900, 0], [x + .07, 900, 0], [x + .07, 3, 0]]), (215, 215, 215))
    for y in range(4, 300, 6):  # tracejado da simulação: 2 m pintados, 4 m de vão
        _poli(im, cam.projeta([[-.07, y, 0], [-.07, y + 2, 0], [.07, y + 2, 0], [.07, y, 0]]), (40, 190, 235))
    grao = rng.normal(0, 4, (h, w, 1))
    return np.clip(im + grao, 0, 255).astype(np.uint8)


def _carro(im, cam, c, y_frente):
    """y_frente: borda do carro mais perto da câmera."""
    x1, x2, L, H = c.x - c.largura / 2, c.x + c.largura / 2, c.comprimento, c.altura
    y1, y2 = y_frente, y_frente + L
    s = im.copy()
    _poli(s, cam.projeta([[x1 - .1, y1 + .15, 0], [x1 - .1, y2, 0], [x2 + .35, y2, 0], [x2 + .35, y1 + .15, 0]]), (30, 30, 30))
    cv2.addWeighted(s, .55, im, .45, 0, im)
    esc = lambda k: tuple(int(v * k) for v in c.cor)
    meio = H * .55
    lado = x2 if c.x < 0 else x1
    _poli(im, cam.projeta([[lado, y1, .1], [lado, y2, .1], [lado, y2, meio], [lado, y1, meio]]), esc(.6))
    _poli(im, cam.projeta([[x1, y1, meio], [x1, y2, meio], [x2, y2, meio], [x2, y1, meio]]), esc(1.0))
    a, b, r = y1 + L * .22, y2 - L * .12, .14
    _poli(im, cam.projeta([[lado, a, meio], [lado, b, meio], [lado, b - .3, H], [lado, a + .5, H]]), (48, 42, 38))
    _poli(im, cam.projeta([[x1 + r, a, meio], [x2 - r, a, meio], [x2 - r, a + .5, H], [x1 + r, a + .5, H]]), (70, 60, 50))
    _poli(im, cam.projeta([[x1 + r, a + .5, H], [x1 + r, b - .3, H], [x2 - r, b - .3, H], [x2 - r, a + .5, H]]), esc(.92))
    _poli(im, cam.projeta([[x1, y1, .0], [x2, y1, .0], [x2, y1, meio], [x1, y1, meio]]), esc(.8))
    luz = (225, 250, 255) if c.vindo else (40, 40, 220)
    for q in (x1 + .12, x2 - .47):
        _poli(im, cam.projeta([[q, y1, .42], [q + .35, y1, .42], [q + .35, y1, .62], [q, y1, .62]]), luz)
    for q in (x1 + .08, x2 - .33):
        _poli(im, cam.projeta([[q, y1, 0], [q + .25, y1, 0], [q + .25, y1, .3], [q, y1, .3]]), (25, 25, 25))


def posicao(c, t):
    """Onde está a borda mais próxima da câmera no instante t (None fora da cena)."""
    d = (t - c.entra_s) * c.kmh / 3.6
    if d < 0 or d > LONGE - PERTO + 8:
        return None
    return LONGE - d if c.vindo else PERTO - 3 + d


def gerar(video, carros=None, fps=30.0, duracao=33.0, cam=None, semente=7, distancia=30.0, perto=17.0, ruido=3.0):
    """Grava o vídeo e devolve (calibração certa, gabarito)."""
    cam, carros = cam or Camera(), carros if carros is not None else cenario()
    fundo, rng = _fundo(cam, semente), np.random.default_rng(semente + 1)
    ruidos = [rng.normal(0, ruido, fundo.shape) for _ in range(8)]
    w = cv2.VideoWriter(str(video), cv2.VideoWriter_fourcc(*"mp4v"), fps, (cam.largura, cam.altura_px))
    for n in range(int(duracao * fps)):
        im = fundo.copy()
        for y, c in sorted(((posicao(c, n / fps), c) for c in carros if posicao(c, n / fps) is not None), key=lambda p: -p[0]):
            _carro(im, cam, c, y)
        w.write(np.clip(im + ruidos[n % 8], 0, 255).astype(np.uint8))
    w.release()

    def linha(y):
        p = cam.projeta([[-4.6, y, 0], [4.6, y, 0]]) / [cam.largura, cam.altura_px]
        return [[round(float(v), 5) for v in q] for q in p]

    cal = {"linha_a": linha(perto + distancia), "linha_b": linha(perto), "distancia_m": distancia,
           "erro_distancia_m": round(distancia * .01, 3), "limite_kmh": 50,
           "origem_distancia": "simulação: distância exata da cena"}
    return cal, [{"entra_s": c.entra_s, "kmh": c.kmh, "sentido": "A→B" if c.vindo else "B→A"} for c in carros]


def main(argv=None):
    ap = argparse.ArgumentParser(description="Gera a rua simulada com gabarito.")
    ap.add_argument("--saida", default="exemplos")
    a = ap.parse_args(argv)
    p = Path(a.saida)
    p.mkdir(parents=True, exist_ok=True)
    cal, gab = gerar(p / "simulacao.mp4")
    (p / "simulacao.calibracao.json").write_text(json.dumps(cal, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (p / "simulacao.gabarito.json").write_text(json.dumps(gab, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"simulação em {p}/")


if __name__ == "__main__":
    main()
