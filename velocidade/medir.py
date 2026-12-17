"""Mede a velocidade de veículos num vídeo de câmera parada.

Duas linhas no chão + a distância real entre elas + o tempo de uma à outra. Sem modelo de IA.
Uso: python -m velocidade.medir video.mp4 --calibracao cal.json --saida saida/
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import sys
from dataclasses import dataclass, field
from pathlib import Path

import cv2
import numpy as np

AMARELO, VERMELHO, VERDE, BRANCO, PRETO = (21, 204, 250), (68, 68, 239), (129, 185, 16), (255, 255, 255), (16, 12, 12)


class ErroCalibracao(ValueError):
    """A calibração não permite medir."""


@dataclass
class Calibracao:
    linha_a: tuple  # ((x, y), (x, y)) em fração da largura/altura do quadro
    linha_b: tuple
    distancia_m: float
    erro_distancia_m: float  # quanto a sua medida pode estar errada (± metros)
    limite_kmh: float | None = None
    origem_distancia: str = "não informada"
    erro_pixel: float = 2.0  # incerteza da borda do carro, em pixels
    area_min: float = 0.0008  # menor mancha aceita, em fração do quadro
    limiar: float = 32.0  # quanto o pixel precisa mudar para contar como carro; suba se a câmera muda de brilho
    sombra: float = 0.5  # 0 a 1; desça se a sombra escura estiver entrando na caixa do carro
    contato: str = "baixo"  # ponto seguido: "baixo" (borda de baixo do carro), "cima", "esquerda" ou "direita"
    # contagem (velocidade/contar.py)
    linha_contagem: tuple | None = None  # sem ela, conta no meio entre A e B
    porte_limite_m: float = 12.0  # comprimento aparente (a caixa inclui a altura do veículo) acima disso = "grande"
    intervalo_s: float = 60.0  # largura de cada intervalo no total por tempo
    recortes_dias: int = 7  # fotos de cada passagem são apagadas depois disso
    inicio: str | None = None  # hora de início da gravação, ISO (2026-12-16T08:00:00); sem ela, segundos do vídeo

    @classmethod
    def de_json(cls, caminho):
        d = json.loads(Path(caminho).read_text(encoding="utf-8"))
        faltam = [k for k in ("linha_a", "linha_b", "distancia_m", "erro_distancia_m") if k not in d]
        if faltam:
            raise ErroCalibracao(f"faltou na calibração: {', '.join(faltam)}")
        sobra = set(d) - set(cls.__dataclass_fields__)
        if sobra:
            raise ErroCalibracao(f"campo desconhecido na calibração: {', '.join(sorted(sobra))}")
        c = cls(**d)
        c.valida()
        return c

    def valida(self):
        if not self.distancia_m > 0:
            raise ErroCalibracao("distancia_m precisa ser maior que zero: meça com trena ou pelas faixas da pista")
        if not 0 <= self.erro_distancia_m < self.distancia_m:
            raise ErroCalibracao("erro_distancia_m precisa ser zero ou mais, e menor que a distância")
        if self.contato not in ("baixo", "cima", "esquerda", "direita"):
            raise ErroCalibracao("contato precisa ser baixo, cima, esquerda ou direita")
        if self.porte_limite_m <= 0 or self.intervalo_s <= 0 or self.recortes_dias < 0:
            raise ErroCalibracao("porte_limite_m e intervalo_s precisam ser maiores que zero; recortes_dias, zero ou mais")
        for nome in ("linha_a", "linha_b") + (("linha_contagem",) if self.linha_contagem else ()):
            p, q = getattr(self, nome)
            if not all(0 <= v <= 1 for v in (*p, *q)):
                raise ErroCalibracao(f"{nome}: use fração do quadro, de 0 a 1")
            if tuple(p) == tuple(q):
                raise ErroCalibracao(f"{nome}: os dois pontos são iguais")


@dataclass
class Trilha:
    id: int
    quadros: list = field(default_factory=list)
    pontos: list = field(default_factory=list)  # ponto de contato com o chão
    caixas: list = field(default_factory=list)
    perdidos: int = 0

    def soma(self, quadro, caixa, contato):
        self.quadros.append(quadro), self.caixas.append(caixa), self.pontos.append(ponto_contato(caixa, contato))
        self.perdidos = 0

    def previsto(self, quadro):
        if len(self.pontos) < 2:
            return np.array(self.pontos[-1])
        k = min(4, len(self.pontos) - 1)
        dt = self.quadros[-1] - self.quadros[-1 - k]
        v = (np.array(self.pontos[-1]) - np.array(self.pontos[-1 - k])) / dt
        return np.array(self.pontos[-1]) + v * (quadro - self.quadros[-1])


class DetectorFundo:
    """Subtração de fundo: o que se mexe numa câmera parada."""

    def __init__(self, area_min=0.0008, limiar=32.0, sombra=0.5):
        self.mog = cv2.createBackgroundSubtractorMOG2(history=400, varThreshold=limiar, detectShadows=True)
        self.mog.setShadowThreshold(sombra)
        self.area_min = area_min
        self.referencia = None

    def _brilho(self, quadro):
        """Desfaz a exposição automática: traz a rua (a mediana da imagem) de volta ao brilho do começo."""
        m = np.median(quadro[::8, ::8].reshape(-1, 3), axis=0) + 1.0
        if self.referencia is None:
            self.referencia = m
        ganho = self.referencia / m
        return quadro if np.all(np.abs(ganho - 1) < 0.02) else cv2.convertScaleAbs(quadro * ganho)

    def aprende(self, quadro):
        self.mog.apply(self._brilho(quadro))

    def __call__(self, quadro):
        h, w = quadro.shape[:2]
        m = self.mog.apply(self._brilho(quadro), learningRate=0.0015)
        m = np.where(m > 200, 255, 0).astype(np.uint8)  # 127 é sombra
        m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
        k = max(5, int(w * 0.011)) | 1
        m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((k, k), np.uint8))
        contornos, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        return [cv2.boundingRect(c) for c in contornos if cv2.contourArea(c) >= self.area_min * w * h]


def ponto_contato(caixa, contato):
    x, y, w, h = caixa
    # -1: último pixel do carro, não o primeiro depois dele (senão a linha de longe é cruzada cedo demais)
    return {"baixo": (x + w / 2, y + h - 1), "cima": (x + w / 2, y),
            "esquerda": (x, y + h - 1), "direita": (x + w - 1, y + h - 1)}[contato]


def cortado(caixa, contato, largura, altura, folga=2):
    """A borda que seguimos está fora do quadro: o ponto não é confiável."""
    x, y, w, h = caixa
    return {"baixo": y + h >= altura - folga, "cima": y <= folga,
            "esquerda": x <= folga, "direita": x + w >= largura - folga}[contato]


def associar(trilhas, caixas, quadro, contato, alcance):
    """Liga cada caixa à trilha de previsão mais próxima (do par mais perto ao mais longe)."""
    pares = []
    for i, t in enumerate(trilhas):
        p = t.previsto(quadro)
        for j, c in enumerate(caixas):
            d = math.dist(p, ponto_contato(c, contato))
            if d <= max(alcance, 0.6 * max(c[2], c[3])):
                pares.append((d, i, j))
    usados_t, usados_c, saida = set(), set(), []
    for _, i, j in sorted(pares):
        if i not in usados_t and j not in usados_c:
            usados_t.add(i), usados_c.add(j), saida.append((i, j))
    return saida, [j for j in range(len(caixas)) if j not in usados_c]


def distancia_a_linha(p, linha):
    (x1, y1), (x2, y2) = linha
    return ((x2 - x1) * (p[1] - y1) - (y2 - y1) * (p[0] - x1)) / math.hypot(x2 - x1, y2 - y1)


def cruzamento(trilha, linha, janela=3):
    """Quadro (com fração) em que a trilha cruza a linha e a velocidade em px/quadro ali. None se não cruza."""
    d = [distancia_a_linha(p, linha) for p in trilha.pontos]
    q = trilha.quadros
    for i in range(1, len(d)):
        if d[i - 1] == d[i] or d[i - 1] * d[i] > 0 or d[i - 1] == 0:
            continue
        f = d[i - 1] / (d[i - 1] - d[i])
        p = [a + f * (b - a) for a, b in zip(trilha.pontos[i - 1], trilha.pontos[i])]
        (x1, y1), (x2, y2) = linha
        t = ((p[0] - x1) * (x2 - x1) + (p[1] - y1) * (y2 - y1)) / ((x2 - x1) ** 2 + (y2 - y1) ** 2)
        if not -0.02 <= t <= 1.02:
            continue  # passou pelo prolongamento da linha, não por ela
        a, b = max(0, i - janela), min(len(d), i + janela)
        quadro = q[i - 1] + f * (q[i] - q[i - 1])
        incl = (d[i] - d[i - 1]) / (q[i] - q[i - 1])
        if b - a >= 4:  # reta por vários quadros: tira o tremor da borda
            incl_r, base = np.polyfit(q[a:b], d[a:b], 1)
            if abs(incl_r) > 1e-6 and q[a] - 1 <= -base / incl_r <= q[b - 1] + 1:
                quadro, incl = -base / incl_r, incl_r
        return float(quadro), abs(float(incl))
    return None


def desvio_do_caminho(trilha, linha, inicio, fim, tempos):
    """Quanto a trilha foge, em pixels, de um carro só andando firme entre as duas linhas (99% dos pontos).

    Em perspectiva, quem anda com velocidade constante descreve (a·n + b) / (c·n + 1). Quando dois carros viram uma
    mancha só, o caminho ganha um cotovelo e não cabe nessa curva.
    """
    pts = [(q, distancia_a_linha(p, linha)) for q, p in zip(trilha.quadros, trilha.pontos) if inicio - 2 <= q <= fim + 2]
    if len(pts) < 6:
        return 0.0
    q, d = np.array([(tempos[q], v) for q, v in pts], float).T
    n = (q - q.mean()) / max(np.ptp(q), 1e-6)
    a, b, c = np.linalg.lstsq(np.stack([n, np.ones_like(n), -n * d], 1), d, rcond=None)[0]
    return float(np.percentile(np.abs((a * n + b) / (c * n + 1) - d), 99))


def instante(tempos, quadro):
    """Segundo do vídeo num quadro com fração. Celular grava com intervalo variável: contar quadros não basta."""
    return float(np.interp(quadro, np.arange(len(tempos)), tempos))


def calcular(cruz_a, cruz_b, fps, cal, tempos=None):
    """km/h e a margem (pior caso): erro da distância + erro do instante de cada cruzamento."""
    (qa, va), (qb, vb) = cruz_a, cruz_b
    quadros = abs(qb - qa)
    if quadros < 1:
        return None
    tempo = quadros / fps if tempos is None else abs(instante(tempos, qb) - instante(tempos, qa))
    if tempo <= 0:
        return None
    fps = quadros / tempo  # a taxa de verdade neste trecho
    kmh = cal.distancia_m / tempo * 3.6
    erro_quadros = cal.erro_pixel / max(va, 1e-6) + cal.erro_pixel / max(vb, 1e-6)
    erro_quadros = min(erro_quadros, quadros * 0.95)
    pior = (cal.distancia_m + cal.erro_distancia_m) / ((quadros - erro_quadros) / fps) * 3.6
    menor = (cal.distancia_m - cal.erro_distancia_m) / ((quadros + erro_quadros) / fps) * 3.6
    return {"tempo_s": tempo, "kmh": kmh, "kmh_min": menor, "kmh_max": pior, "margem": max(pior - kmh, kmh - menor)}


def situacao(r, limite):
    """Só afirma que passou do limite quando a margem inteira está acima dele."""
    if limite is None:
        return "medido"
    if r["kmh_min"] > limite:
        return "acima"
    return "dentro" if r["kmh_max"] <= limite else "incerto"


def medir(video, cal, detector=None, aquecer=25, ao_quadro=None):
    """Devolve (resultados, info). `ao_quadro(indice, imagem, trilhas, resultados)` é chamado a cada quadro."""
    cal.valida()
    cap = cv2.VideoCapture(str(video))
    if not cap.isOpened():
        raise FileNotFoundError(f"não consegui abrir o vídeo: {video}")
    fps = cap.get(cv2.CAP_PROP_FPS)
    w, h = int(cap.get(3)), int(cap.get(4))
    if not 1 <= fps <= 1000:
        raise ValueError(f"o vídeo informa {fps} quadros por segundo; sem isso não dá para medir o tempo")
    linhas = [tuple((x * w, y * h) for x, y in lin) for lin in (cal.linha_a, cal.linha_b)]
    det = detector or DetectorFundo(cal.area_min, cal.limiar, cal.sombra)
    if hasattr(det, "aprende"):  # aprende a rua com os primeiros quadros e volta ao começo
        for _ in range(aquecer):
            ok, im = cap.read()
            if not ok:
                break
            det.aprende(im)
        cap.release()
        cap = cv2.VideoCapture(str(video))
    vivas, resultados, proximo, seguidos, n = [], {}, 1, 0, 0
    descartados, tempos = set(), []
    while True:
        ok, im = cap.read()
        if not ok:
            break
        ms = cap.get(cv2.CAP_PROP_POS_MSEC) / 1000
        tempos.append(ms if not tempos or ms > tempos[-1] else tempos[-1] + 1 / fps)
        caixas = [c for c in det(im) if not cortado(c, cal.contato, w, h)]
        pares, novas = associar(vivas, caixas, n, cal.contato, 0.05 * w)
        vistos = set()
        for i, j in pares:
            vivas[i].soma(n, caixas[j], cal.contato)
            vistos.add(i)
        for i, t in enumerate(vivas):
            if i not in vistos:
                t.perdidos += 1
        for j in novas:
            vivas.append(Trilha(proximo))
            vivas[-1].soma(n, caixas[j], cal.contato)
            proximo += 1
        vivas = [t for t in vivas if t.perdidos <= max(3, fps * 0.3)]
        for t in vivas:
            if len(t.quadros) == 5 and t.perdidos == 0:
                seguidos += 1
            if t.id in resultados or t.id in descartados or len(t.quadros) < 4:
                continue
            a, b = (cruzamento(t, lin) for lin in linhas)
            # espera 2 quadros depois do cruzamento para a reta ter pontos dos dois lados
            if a and b and t.quadros[-1] >= max(a[0], b[0]) + 2:
                ini, fim = sorted((a[0], b[0]))
                desvio = desvio_do_caminho(t, linhas[0], ini, fim, tempos)
                if desvio > 4 * cal.erro_pixel:
                    descartados.add(t.id)  # dois carros viraram uma mancha só: melhor não dizer nada do que errar
                    continue
                r = calcular(a, b, fps, cal, tempos)
                if r:
                    r.update(id=t.id, quadro_a=a[0], quadro_b=b[0], desvio_px=desvio, sentido="A→B" if a[0] < b[0] else "B→A",
                             situacao=situacao(r, cal.limite_kmh))
                    resultados[t.id] = r
        if ao_quadro:
            ao_quadro(n, im, vivas, resultados)
        n += 1
    cap.release()
    lista = sorted(resultados.values(), key=lambda r: max(r["quadro_a"], r["quadro_b"]))
    return lista, {"fps": fps, "largura": w, "altura": h, "quadros": n, "seguidos": seguidos, "descartados": len(descartados)}


def _etiqueta(im, texto, x, y, fundo, esc, cor=PRETO):
    (tw, th), base = cv2.getTextSize(texto, cv2.FONT_HERSHEY_DUPLEX, esc, max(1, round(esc * 1.6)))
    x = int(min(max(0, x), max(0, im.shape[1] - tw - 14)))
    y = int(max(th + 14, y))
    cv2.rectangle(im, (x, y - th - 12), (x + tw + 14, y + base - 2), fundo, -1)
    cv2.putText(im, texto, (x + 7, y - 5), cv2.FONT_HERSHEY_DUPLEX, esc, cor, max(1, round(esc * 1.6)), cv2.LINE_AA)


def anotador(caminho, cal, fps, tamanho, rotulo=None):
    """Escreve o vídeo anotado. As fontes do OpenCV não têm acento nem ±, por isso 'mais ou menos' vira +-."""
    w, h = tamanho
    saida = cv2.VideoWriter(str(caminho), cv2.VideoWriter_fourcc(*"mp4v"), fps, (w, h))
    esc = max(0.5, w / 1500)
    cores = {"acima": VERMELHO, "dentro": VERDE, "incerto": AMARELO, "medido": VERDE}

    def desenha(_n, im, trilhas, resultados):
        im = im.copy()
        for nome, lin in (("A", cal.linha_a), ("B", cal.linha_b)):
            p, q = ((int(x * w), int(y * h)) for x, y in lin)
            cv2.line(im, p, q, AMARELO, max(2, w // 480), cv2.LINE_AA)
            _etiqueta(im, nome, p[0], p[1] + 6, AMARELO, esc)
        for t in trilhas:
            if t.perdidos or len(t.quadros) < 4:
                continue
            x, y, cw, ch = t.caixas[-1]
            r = resultados.get(t.id)
            cor = cores[r["situacao"]] if r else BRANCO
            cv2.rectangle(im, (x, y), (x + cw, y + ch), cor, max(2, w // 500), cv2.LINE_AA)
            texto = f"{r['kmh']:.0f} km/h +-{math.ceil(r['margem'])}" if r else f"carro {t.id}"
            _etiqueta(im, texto, x, y - 4, cor, esc, BRANCO if r and r["situacao"] == "acima" else PRETO)
        if resultados:
            r = list(resultados.values())[-1]
            _etiqueta(im, f"ultimo: carro {r['id']}  {r['kmh']:.0f} km/h +-{math.ceil(r['margem'])}", w, int(40 * esc) + 14,
                      cores[r["situacao"]], esc * 1.15, BRANCO if r["situacao"] == "acima" else PRETO)
        if rotulo:
            _etiqueta(im, rotulo, 12, h - 14, PRETO, esc * 0.9, BRANCO)
        saida.write(im)

    return desenha, saida


def grafico(resultados, cal, caminho):
    """Barras de velocidade com a margem de erro, em PNG."""
    L, A, x0, y0 = 1280, 720, 90, 620
    im = np.full((A, L, 3), PRETO, np.uint8)
    cv2.putText(im, "km/h por carro (traco = margem de erro)", (x0, 60), cv2.FONT_HERSHEY_DUPLEX, 1, BRANCO, 1, cv2.LINE_AA)
    if resultados:
        topo = max([r["kmh_max"] for r in resultados] + [cal.limite_kmh or 0]) * 1.1
        ypx = lambda v: int(y0 - v / topo * (y0 - 100))
        passo = (L - x0 - 40) / len(resultados)
        cores = {"acima": VERMELHO, "dentro": VERDE, "incerto": AMARELO, "medido": AMARELO}
        for i, r in enumerate(resultados):
            cx = int(x0 + passo * (i + 0.5))
            lar = int(min(60, passo * 0.35))
            cv2.rectangle(im, (cx - lar, ypx(r["kmh"])), (cx + lar, y0), cores[r["situacao"]], -1)
            cv2.line(im, (cx, ypx(r["kmh_min"])), (cx, ypx(r["kmh_max"])), BRANCO, 3)
            for v in (r["kmh_min"], r["kmh_max"]):
                cv2.line(im, (cx - 10, ypx(v)), (cx + 10, ypx(v)), BRANCO, 3)
            cv2.putText(im, f"{r['kmh']:.0f}", (cx - 18, y0 + 36), cv2.FONT_HERSHEY_DUPLEX, 0.9, BRANCO, 1, cv2.LINE_AA)
        if cal.limite_kmh:
            cv2.line(im, (x0, ypx(cal.limite_kmh)), (L - 30, ypx(cal.limite_kmh)), BRANCO, 1, cv2.LINE_AA)
            cv2.putText(im, f"limite {cal.limite_kmh:.0f}", (L - 190, ypx(cal.limite_kmh) - 8),
                        cv2.FONT_HERSHEY_DUPLEX, 0.7, BRANCO, 1, cv2.LINE_AA)
    cv2.line(im, (x0, y0), (L - 30, y0), BRANCO, 1)
    cv2.imwrite(str(caminho), im)


CAMPOS = ["id", "sentido", "tempo_s", "kmh", "margem", "kmh_min", "kmh_max", "situacao", "quadro_a", "quadro_b"]


def gravar_csv(resultados, caminho):
    with open(caminho, "w", newline="", encoding="utf-8") as f:
        g = csv.DictWriter(f, CAMPOS)
        g.writeheader()
        for r in resultados:
            g.writerow({k: round(r[k], 3) if isinstance(r[k], float) else r[k] for k in CAMPOS})


def main(argv=None):
    ap = argparse.ArgumentParser(description="Mede a velocidade de veículos num vídeo de câmera parada.")
    ap.add_argument("video")
    ap.add_argument("--calibracao", required=True, help="JSON com as duas linhas e a distância real")
    ap.add_argument("--saida", default="saida")
    ap.add_argument("--rotulo", help="texto no rodapé do vídeo anotado (sem acento)")
    ap.add_argument("--yolo", metavar="PESOS", help="detector opcional; exige instalar ultralytics por sua conta")
    a = ap.parse_args(argv)
    try:
        cal = Calibracao.de_json(a.calibracao)
        detector = None
        if a.yolo:
            from .detector_yolo import DetectorYolo
            detector = DetectorYolo(a.yolo)
        cap = cv2.VideoCapture(a.video)
        if not cap.isOpened():
            raise FileNotFoundError(f"não consegui abrir o vídeo: {a.video}")
        fps, tam = cap.get(cv2.CAP_PROP_FPS), (int(cap.get(3)), int(cap.get(4)))
        cap.release()
        pasta = Path(a.saida)
        pasta.mkdir(parents=True, exist_ok=True)
        desenha, escritor = anotador(pasta / "anotado.mp4", cal, fps, tam, a.rotulo)
        res, info = medir(a.video, cal, detector, ao_quadro=desenha)
        escritor.release()
    except (ErroCalibracao, FileNotFoundError, ValueError, json.JSONDecodeError, ImportError) as e:
        print(f"erro: {e}", file=sys.stderr)
        return 2
    gravar_csv(res, pasta / "velocidades.csv")
    grafico(res, cal, pasta / "grafico.png")
    print(f"{info['seguidos']} seguidos, {len(res)} medidos, {info['descartados']} descartados (carros juntos, encobertos ou freada brusca)")
    print(f"distância: {cal.distancia_m:g} m ± {cal.erro_distancia_m:g} m ({cal.origem_distancia})")
    for r in res:
        print(f"  carro {r['id']:>3}  {r['kmh']:6.1f} km/h  (de {r['kmh_min']:.1f} a {r['kmh_max']:.1f})  {r['situacao']}")
    if not res:
        print("nenhum carro cruzou as duas linhas: confira a posição delas e se a câmera está parada")
    print(f"arquivos em {pasta}/: anotado.mp4, velocidades.csv, grafico.png")
    return 0


if __name__ == "__main__":
    sys.exit(main())
