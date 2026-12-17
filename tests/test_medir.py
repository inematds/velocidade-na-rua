import json
import subprocess
import sys
from dataclasses import replace
from pathlib import Path

import pytest

from velocidade.medir import Calibracao, ErroCalibracao, Trilha, calcular, cruzamento, instante, main, medir, situacao
from velocidade.provar import casar
from velocidade.simular import Carro, gerar

RAIZ = Path(__file__).resolve().parent.parent
CAL = dict(linha_a=[[0, .3], [1, .3]], linha_b=[[0, .7], [1, .7]], distancia_m=12, erro_distancia_m=.1)


@pytest.fixture(scope="module")
def rua(tmp_path_factory):
    """Três carros de velocidade conhecida; devolve o vídeo, a calibração certa e os carros."""
    v = tmp_path_factory.mktemp("rua") / "rua.mp4"
    carros = [Carro(1.5, 40, -2.0, True, (60, 60, 200)), Carro(5, 75, 2.0, False, (225, 225, 225)),
              Carro(9, 55, -2.0, True, (60, 160, 210))]
    cal, _ = gerar(v, carros, duracao=17)
    return v, Calibracao(**cal), carros


@pytest.fixture(scope="module")
def medicao(rua):
    return medir(rua[0], rua[1])


def test_acerta_dentro_da_margem(rua, medicao):
    res, info = medicao
    assert len(res) == 3
    for r, c in casar(res, rua[2], info["fps"], 30, 17):
        assert r["kmh_min"] <= c.kmh <= r["kmh_max"]
        assert abs(r["kmh"] - c.kmh) < 1.5
        assert r["margem"] < 4  # margem larga demais não prova nada


def test_distancia_errada_estraga_na_mesma_proporcao(rua, medicao):
    """Metade da distância, metade da velocidade, e o programa não tem como perceber."""
    errada, _ = medir(rua[0], replace(rua[1], distancia_m=15.0, erro_distancia_m=.15))
    for certo, ruim, (_, c) in zip(medicao[0], errada, casar(medicao[0], rua[2], 30, 30, 17)):
        assert ruim["kmh"] == pytest.approx(certo["kmh"] / 2, rel=1e-6)
        assert not ruim["kmh_min"] <= c.kmh <= ruim["kmh_max"]


def test_margem_grande_quando_a_medida_e_chute(rua, medicao):
    chute, _ = medir(rua[0], replace(rua[1], erro_distancia_m=10.0))
    assert all(a["margem"] > 5 * b["margem"] for a, b in zip(chute, medicao[0]))


def test_carro_que_passa_por_cima_do_outro_nao_vira_numero_errado(tmp_path):
    v = tmp_path / "junto.mp4"
    carros = [Carro(1.5, 43, -2.0, True, (60, 60, 200)), Carro(4.6, 79, -2.0, True, (225, 225, 225))]
    cal, _ = gerar(v, carros, duracao=12)
    res, info = medir(v, Calibracao(**cal))
    for r, c in casar(res, carros, info["fps"], 30, 17):
        assert r["kmh_min"] <= c.kmh <= r["kmh_max"]


def test_cruzamento_em_fracao_de_quadro():
    t = Trilha(1, list(range(8)), [(50, 10 * q + 3) for q in range(8)])
    quadro, v = cruzamento(t, ((0, 40), (100, 40)))
    assert quadro == pytest.approx(3.7)
    assert v == pytest.approx(10)


def test_passar_ao_lado_da_linha_nao_conta():
    t = Trilha(1, list(range(8)), [(500, 10 * q + 3) for q in range(8)])
    assert cruzamento(t, ((0, 40), (100, 40))) is None


def test_conta_de_velocidade():
    r = calcular((10, 5), (40, 5), 30, Calibracao(**CAL))  # 12 m em 1 s
    assert r["kmh"] == pytest.approx(43.2)
    assert r["kmh_min"] < 43.2 < r["kmh_max"]


def test_so_acusa_quando_a_margem_inteira_passa():
    assert situacao({"kmh_min": 51, "kmh_max": 55}, 50) == "acima"
    assert situacao({"kmh_min": 49, "kmh_max": 53}, 50) == "incerto"
    assert situacao({"kmh_min": 40, "kmh_max": 44}, 50) == "dentro"
    assert situacao({"kmh_min": 40, "kmh_max": 44}, None) == "medido"


@pytest.mark.parametrize("muda", [{"distancia_m": 0}, {"erro_distancia_m": -1}, {"erro_distancia_m": 12},
                                  {"linha_a": [[0, 3], [1, .3]]}, {"linha_b": [[0, .3], [0, .3]]}, {"contato": "meio"}])
def test_calibracao_impossivel_e_recusada(muda):
    with pytest.raises(ErroCalibracao):
        Calibracao(**{**CAL, **muda}).valida()


def test_calibracao_sem_margem_de_medida_e_recusada(tmp_path, capsys):
    p = tmp_path / "c.json"
    p.write_text(json.dumps({k: v for k, v in CAL.items() if k != "erro_distancia_m"}))
    assert main(["x.mp4", "--calibracao", str(p)]) == 2
    assert "erro_distancia_m" in capsys.readouterr().err


def test_linha_de_comando_gera_os_arquivos(rua, tmp_path):
    p = tmp_path / "c.json"
    p.write_text(json.dumps({k: v for k, v in rua[1].__dict__.items()}))
    assert main([str(rua[0]), "--calibracao", str(p), "--saida", str(tmp_path / "s")]) == 0
    linhas = (tmp_path / "s/velocidades.csv").read_text().splitlines()
    assert len(linhas) == 4
    assert (tmp_path / "s/anotado.mp4").stat().st_size > 10000 and (tmp_path / "s/grafico.png").exists()


def test_yolo_fica_de_fora(tmp_path):
    """O programa roda sem ultralytics/torch e recusa peso que não existe, sem baixar nada."""
    fora = subprocess.run([sys.executable, "-c", "import velocidade.medir,sys;print('torch' in sys.modules or 'ultralytics' in sys.modules)"],
                          cwd=RAIZ, capture_output=True, text=True).stdout
    assert fora.strip() == "False"
    from velocidade.detector_yolo import DetectorYolo
    with pytest.raises(FileNotFoundError):
        DetectorYolo(tmp_path / "nao-existe.pt")


def test_tempo_vem_do_relogio_do_video():
    """Vídeo de celular com quadros em intervalos desiguais: 30 quadros que duraram 2 s valem 2 s, não 1 s."""
    tempos = [q / 15 for q in range(50)]
    assert instante(tempos, 10.5) == pytest.approx(0.7)
    r = calcular((10, 5), (40, 5), 30, Calibracao(**CAL), tempos)  # 12 m em 2 s
    assert r["kmh"] == pytest.approx(21.6)


# ---- contagem (velocidade/contar.py) ----
import os
import time

from velocidade.contar import apagar_antigos, borra_placa, contar, main as contar_main


@pytest.fixture(scope="module")
def contagem(tmp_path_factory):
    """Dois carros e dois ônibus, um de cada em cada sentido: a contagem verdadeira é conhecida."""
    pasta = tmp_path_factory.mktemp("cont")
    carros = [Carro(1.5, 40, -2.0, True, (60, 60, 200)),
              Carro(4, 50, 2.0, False, (225, 225, 225), comprimento=11, largura=2.5, altura=3.2),
              Carro(8, 55, -2.0, True, (60, 160, 210), comprimento=11, largura=2.5, altura=3.2),
              Carro(15, 60, 2.0, False, (60, 160, 210))]
    cal, _ = gerar(pasta / "v.mp4", carros, duracao=21)
    ev, it, info = contar(pasta / "v.mp4", Calibracao(**cal, intervalo_s=5), pasta / "s")
    return ev, it, pasta / "s"


def test_conta_por_sentido_e_porte(contagem):
    ev, it, _ = contagem
    assert len(ev) == 4
    assert sorted((e["sentido"], e["porte"]) for e in ev) == [("ida", "grande"), ("ida", "pequeno"),
                                                              ("volta", "grande"), ("volta", "pequeno")]
    assert all(e["kmh"] != "" for e in ev)
    assert sum(i["total"] for i in it) == 4 and sum(i["ida"] for i in it) == 2


def test_relatorio_e_recortes(contagem):
    ev, _, pasta = contagem
    html = (pasta / "relatorio.html").read_text(encoding="utf-8")
    assert "Contagem" in html and '"sentido": "ida"' in html and "http" not in html.split("<script>")[1]
    assert all((pasta / e["recorte"]).exists() for e in ev)
    assert len((pasta / "eventos.csv").read_text().splitlines()) == 5 and (pasta / "contagem.csv").exists()


def test_recorte_antigo_e_apagado(tmp_path):
    velho, novo = tmp_path / "a.jpg", tmp_path / "b.jpg"
    velho.write_bytes(b"x"), novo.write_bytes(b"x")
    os.utime(velho, (time.time() - 8 * 86400,) * 2)
    assert apagar_antigos(tmp_path, 7) == 1
    assert not velho.exists() and novo.exists()


def test_placa_borrada():
    import numpy as np
    im = np.zeros((80, 160, 3), np.uint8)
    im[60:70, 40:120] = 255  # "placa": borda nítida
    antes = np.abs(np.diff(im[:, :, 0].astype(int), axis=1)).max()
    depois = np.abs(np.diff(borra_placa(im.copy())[40:, :, 0].astype(int), axis=1)).max()
    assert depois < antes / 2


def test_contagem_recusa_calibracao_ruim(tmp_path, capsys):
    p = tmp_path / "c.json"
    p.write_text(json.dumps({**CAL, "porte_limite_m": 0}))
    assert contar_main(["x.mp4", "--calibracao", str(p)]) == 2
