# PLAYBOOK: Velocidade na Rua, da pasta vazia ao medidor provado

Guia (o que é e para quem): https://inematds.github.io/velocidade-na-rua/guia/ · Projeto pronto: https://github.com/inematds/velocidade-na-rua

## 1. O que você vai construir

Um programa que lê um vídeo de câmera parada e diz a velocidade de cada carro, com a margem de erro, e uma rua simulada para
provar que ele acerta.

```text
vídeo ──> o que se mexeu (fundo) ──> trilha de cada carro ──> cruzou A? cruzou B? (fração de quadro)
calibração (linhas + metros + erro) ───────────────────────────────┐
                                     tempo no relógio do vídeo ──> km/h ± margem ──> vídeo · CSV · gráfico
                                     caminho estranho ──> descartado
                                     cruzou a linha de contagem ──> evento (hora, sentido, porte, foto borrada) ──> relatório
rua simulada com velocidade conhecida ──> mesma medição ──> compara com a verdade
```

## 2. Antes de começar

- Python 3.10 ou mais novo, `numpy` e `opencv-python-headless`. Testado em Linux, Python 3.12, em 16/12/2026.
- Custo: zero. Sem modelo de IA, sem internet na hora de medir.

## 3. A árvore final

```text
velocidade-na-rua/
├── velocidade/
│   ├── medir.py          # detectar, seguir, cruzar, calcular, anotar; linha de comando
│   ├── contar.py         # linha de contagem, sentido, porte, eventos, recortes, relatorio.html
│   ├── calibrar.py       # página para marcar as linhas com o mouse
│   ├── simular.py        # rua 3D com gabarito
│   ├── provar.py         # sorteia ruas e compara com a verdade
│   └── detector_yolo.py  # detector opcional, desligado
├── tests/test_medir.py   # 23 testes
├── exemplos/             # calibrações, gabarito e o resultado da prova
└── requirements.txt
```

## 4. Passos

Quem faz: 🧠 você · ⚙️ script · 🤖 Claude Code/Codex.

### Passo 1: preparar a pasta (⚙️)

```bash
mkdir -p ~/projetos/velocidade-na-rua && cd ~/projetos/velocidade-na-rua
mkdir -p velocidade tests exemplos && touch velocidade/__init__.py conftest.py
printf 'numpy>=1.26\nopencv-python-headless>=4.8\n' > requirements.txt
python3 -m venv .venv && . .venv/bin/activate && pip install -r requirements.txt pytest
```

Conferência: `python -c "import cv2, numpy; print('ok')"` → `ok`.

### Passo 2: a rua simulada, antes do medidor (🤖)

Comece pela prova: sem saber a resposta certa, não há como dizer que o medidor acerta.

```text
Crie velocidade/simular.py: uma rua em 3D vista por uma câmera com altura, inclinação e perspectiva, desenhada só com OpenCV e numpy. Carros são caixas com cor, faixa, sentido e velocidade em km/h que eu defino. Grave o vídeo, a calibração certa (duas linhas na rua, projetadas na imagem em fração do quadro, e a distância em metros) e, em outro arquivo, o gabarito. O medidor nunca lê o gabarito.
```

Arquivo pronto: [`velocidade/simular.py`](velocidade/simular.py).
Conferência: `python -m velocidade.simular --saida exemplos` → `simulação em exemplos/`.

### Passo 3: o medidor (🤖)

```text
Crie velocidade/medir.py para câmera parada, com OpenCV e sem modelo de IA. Detecte por subtração de fundo (MOG2) ignorando a sombra. Siga cada mancha pela previsão mais próxima, usando o último pixel da borda de baixo como ponto de contato com o chão. Ache o instante em que a trilha cruza cada linha em fração de quadro, com uma reta ajustada em alguns quadros, e use o relógio do vídeo, porque celular grava com intervalo variável. km/h = metros / segundos * 3,6. Exija na calibração o erro da distância e devolva o menor e o maior valor possíveis. Só diga "acima" do limite quando a faixa inteira passar dele. Se a trilha não couber na curva (a·t+b)/(c·t+1), descarte e conte. Saídas: vídeo anotado, CSV e gráfico.
```

Arquivo pronto: [`velocidade/medir.py`](velocidade/medir.py). O trecho que decide:

```python
def situacao(r, limite):
    if limite is None:
        return "medido"
    if r["kmh_min"] > limite:
        return "acima"
    return "dentro" if r["kmh_max"] <= limite else "incerto"
```

Conferência: `python -m velocidade.medir exemplos/simulacao.mp4 --calibracao exemplos/simulacao.calibracao.json --saida saida`
→ `10 seguidos, 9 medidos`. Compare com `exemplos/simulacao.gabarito.json`.

### Passo 4: marcar as linhas com o mouse (🤖)

```text
Crie velocidade/calibrar.py: tira um quadro do vídeo e gera uma página HTML única, sem internet, onde eu clico nas pontas das linhas A e B, digito a distância, o erro da minha medida e o limite, e baixo o calibracao.json. Não deixe baixar sem a distância e sem o erro.
```

Arquivo pronto: [`velocidade/calibrar.py`](velocidade/calibrar.py).
Conferência: `python -m velocidade.calibrar exemplos/simulacao.mp4 --segundo 5` → `abra calibrar.html no navegador…`.

### Passo 5: testes e prova (🤖 e ⚙️)

```text
Crie tests/test_medir.py. Inclua: três carros simulados dentro da margem; metade da distância dá metade da velocidade e cai fora da margem; um carro que alcança o outro não pode gerar número fora da margem; calibração sem erro_distancia_m é recusada. Crie velocidade/provar.py: sorteia várias ruas com semente fixa, mede e grava quantos carros ficaram dentro da margem, o erro médio e o maior erro.
```

Conferência: `python -m pytest -q` → `18 passed`. `python -m velocidade.provar` → `"medidos"` igual a `"dentro_da_margem"`.

### Passo 5b: contar e registrar (🤖)

Prompt para o Claude Code ou Codex:

```text
Crie velocidade/contar.py que usa o medir() com um callback por quadro: quando uma trilha cruza a linha de contagem (ou a do
meio entre A e B), anote o quadro, o sentido (ida = de A para B, pelo lado da linha A em que a trilha começou e terminou), a
altura da caixa e um recorte de até 160 px com a metade de baixo borrada. No fim, junte com as velocidades medidas: comprimento
aparente = altura da caixa × (m por quadro ÷ px por quadro); acima de porte_limite_m é "grande". Grave eventos.csv,
contagem.csv por intervalo e um relatorio.html sem internet, com filtro por sentido e porte. Apague recortes com mais de
recortes_dias. Teste numa rua simulada com 2 carros e 2 ônibus, um de cada em cada sentido.
```

Cuidado ao montar o teste: veículo da cor do asfalto some no fundo, e dois veículos passando juntos viram uma mancha só. Use
cores claras e espace as entradas.

### Passo 6: a sua rua (🧠)

Grave com a câmera parada, meça com trena pela calçada, calibre, meça. Peça para alguém passar numa velocidade constante e
permitida, com o GPS ligado, e compare antes de confiar no resto.

## 5. Agendamento

Não há: o programa roda quando você chama. Para comparar horários, grave um vídeo por horário e use uma pasta de saída para cada um.

## 6. Quando der errado

| Sintoma | Causa | O que fazer |
|---|---|---|
| Velocidade absurda em todos os carros | distância errada ou câmera lenta | meça de novo; grave em velocidade normal |
| Nenhum carro medido | linhas fora do caminho dos carros, ou câmera que se mexe | refaça a calibração; apoie a câmera |
| Caixa muito maior que o carro | a câmera muda o brilho sozinha ou a sombra entrou | suba `limiar` (120 no vídeo real do projeto) e desça `sombra` para 0,3 |
| Muitos descartados | trânsito denso, carros encobertos | filme de mais alto |

Os erros que apareceram na construção estão em [`FALHAS.md`](FALHAS.md).

## 7. Próximos passos

Separar carro, moto, caminhão e ônibus (só com o detector YOLO, depois de aprovado e com a licença conferida), rua vista de lado (`contato`), outro detector (`--yolo`, com a licença conferida), ou medir bicicletas com `area_min` menor.
