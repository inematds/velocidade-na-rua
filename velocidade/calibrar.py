"""Cria a calibração clicando num quadro do vídeo (abre uma página no navegador, sem internet).

Uso: python -m velocidade.calibrar video.mp4 --saida calibrar.html [--segundo 2]
"""
import argparse
import base64
import sys

import cv2

PAGINA = """<!doctype html><html lang="pt-BR"><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<title>Calibrar: Velocidade na Rua</title>
<style>body{font:16px system-ui;background:#0c0c10;color:#e9e9ee;max-width:1100px;margin:auto;padding:20px}
canvas{width:100%;border-radius:12px;cursor:crosshair}input{width:8em;padding:8px;font:inherit}label{display:inline-block;margin:10px 18px 10px 0}
button{background:#FACC15;color:#1a1206;border:0;border-radius:10px;padding:10px 18px;font:600 16px system-ui;margin-right:8px}
#m{min-height:1.5em;color:#FACC15}</style>
<h1>Marque as duas linhas</h1><p id="m" role="status"></p><canvas id="c"></canvas>
<p><label>Distância real entre as linhas (m) <input id="d" type="number" min="0.1" step="0.01"></label>
<label>Sua medida pode errar até (± m) <input id="e" type="number" min="0" step="0.01"></label>
<label>Limite da via (km/h, opcional) <input id="l" type="number" min="1"></label>
<label>Como você mediu <input id="o" style="width:16em" placeholder="trena no local"></label></p>
<button id="b">Baixar calibração</button><button id="r">Recomeçar</button>
<script>
const im=new Image(),c=document.getElementById('c'),g=c.getContext('2d'),$=i=>document.getElementById(i);let p=[];
const passos=['Clique na ponta 1 da linha A','Clique na ponta 2 da linha A','Clique na ponta 1 da linha B','Clique na ponta 2 da linha B','Linhas prontas. Agora a distância, medida no chão.'];
function pinta(){g.drawImage(im,0,0);g.lineWidth=c.width/300;g.strokeStyle=g.fillStyle='#FACC15';g.font='bold '+c.width/40+'px system-ui';
 p.forEach(q=>{g.beginPath();g.arc(q[0]*c.width,q[1]*c.height,c.width/160,0,7);g.fill()});
 [0,2].forEach(i=>{if(p[i+1]){g.beginPath();g.moveTo(p[i][0]*c.width,p[i][1]*c.height);g.lineTo(p[i+1][0]*c.width,p[i+1][1]*c.height);g.stroke();g.fillText(i?'B':'A',p[i][0]*c.width,p[i][1]*c.height-c.width/90)}});
 $('m').textContent=passos[p.length]}
im.onload=()=>{c.width=im.width;c.height=im.height;pinta()};im.src='data:image/jpeg;base64,__IMG__';
c.onclick=e=>{if(p.length>3)return;const r=c.getBoundingClientRect();p.push([+((e.clientX-r.left)/r.width).toFixed(4),+((e.clientY-r.top)/r.height).toFixed(4)]);pinta()};
$('r').onclick=()=>{p=[];pinta()};
$('b').onclick=()=>{const d=+$('d').value,er=$('e').value;if(p.length<4)return $('m').textContent=passos[p.length];
 if(!(d>0))return $('m').textContent='Falta a distância real. Sem ela, qualquer velocidade é chute.';
 if(er===''||+er<0||+er>=d)return $('m').textContent='Diga quanto a sua medida pode errar (por exemplo, 0.2).';
 const o={linha_a:[p[0],p[1]],linha_b:[p[2],p[3]],distancia_m:d,erro_distancia_m:+er,origem_distancia:$('o').value||'não informada'};
 if($('l').value)o.limite_kmh=+$('l').value;
 const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([JSON.stringify(o,null,2)],{type:'application/json'}));a.download='calibracao.json';a.click();$('m').textContent='calibracao.json baixado.'};
</script></html>"""


def main(argv=None):
    ap = argparse.ArgumentParser(description="Gera a página para marcar as linhas com o mouse.")
    ap.add_argument("video")
    ap.add_argument("--saida", default="calibrar.html")
    ap.add_argument("--segundo", type=float, default=0)
    a = ap.parse_args(argv)
    cap = cv2.VideoCapture(a.video)
    cap.set(cv2.CAP_PROP_POS_MSEC, a.segundo * 1000)
    ok, im = cap.read()
    if not ok:
        print(f"erro: não consegui ler um quadro de {a.video}", file=sys.stderr)
        return 2
    ok, jpg = cv2.imencode(".jpg", im, [cv2.IMWRITE_JPEG_QUALITY, 88])
    with open(a.saida, "w", encoding="utf-8") as f:
        f.write(PAGINA.replace("__IMG__", base64.b64encode(jpg).decode()))
    print(f"abra {a.saida} no navegador, marque as linhas e baixe o calibracao.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
