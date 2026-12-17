"""Conta veículos numa linha, por sentido e por porte, e guarda um registro de cada passagem.

Uso: python -m velocidade.contar video.mp4 --calibracao cal.json --saida saida/
Gera: eventos.csv, contagem.csv (total por intervalo), recortes/ (foto pequena de cada passagem, placa borrada,
apagada depois de `recortes_dias`) e relatorio.html (abre no navegador, sem internet).
Porte é só "pequeno" ou "grande", pelo comprimento aparente. Carro, moto, caminhão e ônibus separados exigem o
detector YOLO opcional (velocidade/detector_yolo.py), que não vem instalado.
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
import time
from datetime import datetime, timedelta
from pathlib import Path

import cv2
import numpy as np

from .medir import Calibracao, ErroCalibracao, cruzamento, distancia_a_linha, medir

CAMPOS = ["evento", "id", "hora", "segundo", "sentido", "porte", "comprimento_m", "kmh", "margem", "recorte"]


def linha_de_contagem(cal):
    if cal.linha_contagem:
        return cal.linha_contagem
    return tuple(tuple((a + b) / 2 for a, b in zip(pa, pb)) for pa, pb in zip(cal.linha_a, cal.linha_b))


def borra_placa(recorte):
    """Borra a metade de baixo do recorte (onde fica a placa) quando o recorte é grande o bastante para lê-la."""
    h, w = recorte.shape[:2]
    if w >= 60 and h >= 20:
        y = h // 2
        k = max(9, (w // 6) | 1)
        recorte[y:] = cv2.GaussianBlur(recorte[y:], (k, k), 0)
    return recorte


def apagar_antigos(pasta, dias, agora=None):
    """Apaga recortes com mais de `dias` dias. Devolve quantos apagou."""
    pasta = Path(pasta)
    if not pasta.is_dir():
        return 0
    limite = (agora or time.time()) - dias * 86400
    n = 0
    for f in pasta.glob("*.jpg"):
        if f.stat().st_mtime < limite:
            f.unlink()
            n += 1
    return n


class Contador:
    """Vai junto do medidor, quadro a quadro: anota quem cruzou a linha de contagem."""

    def __init__(self, cal, largura, altura, pasta_recortes=None, prefixo=""):
        self.cal = cal
        px = lambda lin: tuple((x * largura, y * altura) for x, y in lin)
        self.linha = px(linha_de_contagem(cal))
        self.linhas = (np.array(px(cal.linha_a)), np.array(px(cal.linha_b)))
        self.pasta = Path(pasta_recortes) if pasta_recortes else None
        self.prefixo = prefixo
        self.eventos = {}  # id da trilha -> evento

    def __call__(self, n, im, trilhas, resultados):
        for t in trilhas:
            if t.id in self.eventos or len(t.quadros) < 4:
                continue
            c = cruzamento(t, self.linha)
            if not c or t.quadros[-1] < c[0] + 2:
                continue
            i = min(range(len(t.quadros)), key=lambda k: abs(t.quadros[k] - c[0]))
            x, y, w, h = t.caixas[i]
            # "ida" = andando no mesmo sentido que vai da linha A para a linha B
            la = self.linhas[0]
            rumo_b = distancia_a_linha(np.mean(self.linhas[1], axis=0), la)
            andou = distancia_a_linha(t.pontos[-1], la) - distancia_a_linha(t.pontos[0], la)
            sentido = "ida" if andou * rumo_b > 0 else "volta"
            ev = {"id": t.id, "quadro": c[0], "px_quadro": c[1], "altura_px": h, "sentido": sentido, "recorte": ""}
            if self.pasta and im is not None:
                self.pasta.mkdir(parents=True, exist_ok=True)
                rec = im[max(0, y):y + h, max(0, x):x + w].copy()
                if rec.size:
                    esc = min(1.0, 160 / max(rec.shape[1], 1))
                    rec = cv2.resize(rec, (max(1, int(rec.shape[1] * esc)), max(1, int(rec.shape[0] * esc))))
                    nome = f"{self.prefixo}evento_{t.id:05d}.jpg"
                    cv2.imwrite(str(self.pasta / nome), borra_placa(rec), [cv2.IMWRITE_JPEG_QUALITY, 80])
                    ev["recorte"] = f"recortes/{nome}"
            self.eventos[t.id] = ev


def fechar(contador, resultados, info, cal, tempos=None):
    """Completa os eventos com km/h, comprimento aparente, porte e hora. Devolve a lista em ordem de passagem."""
    fps = info["fps"]
    por_id = {r["id"]: r for r in resultados}
    inicio = datetime.fromisoformat(cal.inicio) if cal.inicio else None
    saida = []
    for k, ev in enumerate(sorted(contador.eventos.values(), key=lambda e: e["quadro"]), 1):
        r = por_id.get(ev["id"])
        seg = ev["quadro"] / fps
        comp = None
        if r:  # escala local pelo próprio movimento: metros por quadro ÷ pixels por quadro
            m_por_quadro = r["kmh"] / 3.6 / fps
            comp = ev["altura_px"] * m_por_quadro / max(ev["px_quadro"], 1e-6)
        saida.append({
            "evento": k, "id": ev["id"], "segundo": round(seg, 2),
            "hora": (inicio + timedelta(seconds=seg)).isoformat(timespec="seconds") if inicio else f"{seg:.1f}s",
            "sentido": ev["sentido"],
            "porte": ("grande" if comp > cal.porte_limite_m else "pequeno") if comp is not None else "sem medida",
            "comprimento_m": round(comp, 1) if comp is not None else "",
            "kmh": round(r["kmh"], 1) if r else "", "margem": round(r["margem"], 1) if r else "",
            "recorte": ev["recorte"]})
    return saida


def por_intervalo(eventos, intervalo_s, duracao_s):
    linhas = []
    for i in range(max(1, int(np.ceil(duracao_s / intervalo_s)))):
        a, b = i * intervalo_s, (i + 1) * intervalo_s
        dentro = [e for e in eventos if a <= e["segundo"] < b]
        linha = {"de_s": a, "ate_s": b, "total": len(dentro)}
        for s in ("ida", "volta"):
            linha[s] = sum(e["sentido"] == s for e in dentro)
        for p in ("pequeno", "grande", "sem medida"):
            linha[p] = sum(e["porte"] == p for e in dentro)
        linhas.append(linha)
    return linhas


def gravar(eventos, intervalos, pasta):
    with open(pasta / "eventos.csv", "w", newline="", encoding="utf-8") as f:
        g = csv.DictWriter(f, CAMPOS)
        g.writeheader()
        g.writerows({k: e[k] for k in CAMPOS} for e in eventos)
    with open(pasta / "contagem.csv", "w", newline="", encoding="utf-8") as f:
        g = csv.DictWriter(f, list(intervalos[0]))
        g.writeheader()
        g.writerows(intervalos)


RELATORIO = """<!doctype html><html lang="pt-BR"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Contagem de veículos</title>
<style>
body{margin:0;background:#0c0c10;color:#eee;font:15px/1.5 system-ui,sans-serif}main{max-width:1100px;margin:auto;padding:24px}
h1{font-family:Sora,system-ui;margin:.2em 0}h1 b{color:#FACC15}.aviso{color:#aaa;font-size:13px}
.tot{display:flex;gap:12px;flex-wrap:wrap;margin:18px 0}.tot div{background:#17171d;border-radius:10px;padding:12px 18px;min-width:110px}
.tot strong{display:block;font-size:28px;color:#FACC15}select{background:#17171d;color:#eee;border:1px solid #333;border-radius:6px;padding:6px;margin-right:8px}
#graf{background:#17171d;border-radius:10px;margin:16px 0;width:100%}.fotos{display:grid;grid-template-columns:repeat(auto-fill,minmax(170px,1fr));gap:10px}
.f{background:#17171d;border-radius:8px;overflow:hidden;font-size:13px}.f img{width:100%;height:110px;object-fit:contain;background:#000}.f p{margin:6px 8px}
</style><main>
<h1>Contagem de <b>veículos</b></h1>
<p class="aviso">Gerado por velocidade-na-rua. Não é radar homologado nem serve para multa. Placas borradas; fotos apagadas em __DIAS__ dias.</p>
<div class="tot" id="tot"></div>
<label>Sentido <select id="fs"><option value="">todos</option><option>ida</option><option>volta</option></select></label>
<label>Porte <select id="fp"><option value="">todos</option><option>pequeno</option><option>grande</option><option>sem medida</option></select></label>
<svg id="graf" viewBox="0 0 1000 240"></svg>
<div class="fotos" id="fotos"></div>
</main><script>
const E=__EVENTOS__,INT=__INTERVALO__,DUR=__DURACAO__;
function vê(){const s=fs.value,p=fp.value,L=E.filter(e=>(!s||e.sentido==s)&&(!p||e.porte==p));
const c=k=>L.filter(e=>e.sentido==k||e.porte==k).length;
tot.innerHTML=[["total",L.length],["ida",c("ida")],["volta",c("volta")],["pequeno",c("pequeno")],["grande",c("grande")]]
.map(([n,v])=>`<div>${n}<strong>${v}</strong></div>`).join("");
const n=Math.max(1,Math.ceil(DUR/INT)),b=Array(n).fill(0);L.forEach(e=>b[Math.min(n-1,Math.floor(e.segundo/INT))]++);
const m=Math.max(1,...b),w=940/n;graf.innerHTML=b.map((v,i)=>`<rect x="${40+i*w+2}" y="${210-v/m*180}" width="${w-4}" height="${v/m*180}" fill="#FACC15"/><text x="${40+i*w+w/2}" y="230" fill="#aaa" font-size="12" text-anchor="middle">${Math.round(i*INT)}s</text><text x="${40+i*w+w/2}" y="${204-v/m*180}" fill="#eee" font-size="12" text-anchor="middle">${v||""}</text>`).join("");
fotos.innerHTML=L.map(e=>`<div class="f">${e.recorte?`<img src="${e.recorte}" alt="">`:""}<p>#${e.evento} · ${e.hora.split("T").pop()}<br>${e.sentido} · ${e.porte}${e.kmh!==""?` · ${e.kmh} km/h ±${Math.ceil(e.margem)}`:""}</p></div>`).join("")}
fs.onchange=fp.onchange=vê;vê();
</script></html>
"""


def relatorio(eventos, cal, duracao_s, caminho):
    html = (RELATORIO.replace("__EVENTOS__", json.dumps(eventos, ensure_ascii=False).replace("</", "<\\/"))
            .replace("__INTERVALO__", str(cal.intervalo_s)).replace("__DURACAO__", str(duracao_s))
            .replace("__DIAS__", str(cal.recortes_dias)))
    Path(caminho).write_text(html, encoding="utf-8")


def contar(video, cal, pasta, detector=None):
    """Roda medição e contagem juntas. Devolve (eventos, intervalos, info)."""
    pasta = Path(pasta)
    pasta.mkdir(parents=True, exist_ok=True)
    apagar_antigos(pasta / "recortes", cal.recortes_dias)
    cap = cv2.VideoCapture(str(video))
    if not cap.isOpened():
        raise FileNotFoundError(f"não consegui abrir o vídeo: {video}")
    w, h = int(cap.get(3)), int(cap.get(4))
    cap.release()
    cont = Contador(cal, w, h, pasta / "recortes")
    res, info = medir(video, cal, detector, ao_quadro=cont)
    eventos = fechar(cont, res, info, cal)
    duracao = info["quadros"] / info["fps"]
    intervalos = por_intervalo(eventos, cal.intervalo_s, duracao)
    gravar(eventos, intervalos, pasta)
    relatorio(eventos, cal, duracao, pasta / "relatorio.html")
    return eventos, intervalos, info


def main(argv=None):
    ap = argparse.ArgumentParser(description="Conta veículos por sentido e porte numa linha da rua.")
    ap.add_argument("video")
    ap.add_argument("--calibracao", required=True)
    ap.add_argument("--saida", default="saida")
    a = ap.parse_args(argv)
    try:
        cal = Calibracao.de_json(a.calibracao)
        eventos, _, _ = contar(a.video, cal, a.saida)
    except (ErroCalibracao, FileNotFoundError, ValueError, json.JSONDecodeError) as e:
        print(f"erro: {e}", file=sys.stderr)
        return 2
    soma = lambda k, v: sum(e[k] == v for e in eventos)
    print(f"{len(eventos)} passagens: ida {soma('sentido', 'ida')}, volta {soma('sentido', 'volta')}; "
          f"pequeno {soma('porte', 'pequeno')}, grande {soma('porte', 'grande')}, sem medida {soma('porte', 'sem medida')}")
    print(f"arquivos em {a.saida}/: eventos.csv, contagem.csv, recortes/, relatorio.html")
    return 0


if __name__ == "__main__":
    sys.exit(main())
