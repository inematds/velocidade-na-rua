# Velocidade na Rua

[![Velocidade na Rua: meça os carros da sua rua com um vídeo](guia/assets/banner.jpg)](https://inematds.github.io/velocidade-na-rua/guia/)

**🇧🇷 [Português](README.md) · 🇺🇸 [English](README.en.md) · 🇪🇸 [Español](README.es.md)**

## O que é

O Velocidade na Rua é um programa gratuito que mostra a quantos km/h cada carro passou num vídeo de câmera parada. Serve para
quem mora numa rua onde os carros correm e quer um número para mostrar. Você filma com o celular parado e mede com trena a
distância entre dois pontos do chão; o programa conta o tempo de cada carro entre eles e entrega o vídeo anotado, uma planilha e
um gráfico, sempre com a margem de erro. Não é radar oficial e não serve para multa.

## 📖 Guia de uso

Guia completo, sem nada técnico: **https://inematds.github.io/velocidade-na-rua/guia/**

Construir do zero: [PLAYBOOK.md](PLAYBOOK.md)

## Para começar sem programar

Abra o Claude Code ou o Codex numa pasta sua e cole:

```text
Leia o repositório https://github.com/inematds/velocidade-na-rua (comece pelo README). Me explique em linguagem simples o que ele mede, como, e o que ele não garante. Não instale nada antes do meu sim. Com o meu sim: baixe o projeto numa pasta minha, instale o que ele pede, rode os testes, gere a rua simulada e me mostre o vídeo com as velocidades ao lado das velocidades verdadeiras. Depois me ajude com o meu vídeo, um passo de cada vez: confira se a câmera está parada, me diga quais dois pontos do chão marcar, me pergunte a distância que eu medi com trena e quanto essa medida pode errar, e só então meça. Se eu não tiver medido a distância, não chute: me avise que o resultado é só uma estimativa. No fim, me explique quais carros ficaram acima, dentro ou incertos, e o que eu posso e o que eu não posso afirmar com isso.
```

## O que ele não faz

- **Não é radar homologado e não serve para multa** nem como prova oficial. Use o número para pedir a medição oficial.
- **Não lê placa e não identifica pessoa**, de propósito.
- **Não percebe distância errada.** Metade da distância dá metade da velocidade, sem nenhum aviso.
- Não mede todos: noite, chuva, carro da cor do asfalto, trânsito parado e carro encoberto atrapalham.
- A margem conta o erro da sua medida e da borda do carro. Ela não conta câmera que se mexe nem vídeo em câmera lenta.

**Privacidade (LGPD).** Placa e rosto podem identificar alguém e são dados pessoais. Aponte para o asfalto, guarde a planilha,
apague o vídeo e não publique imagem com placa legível. Isto é um cuidado geral, não orientação jurídica.

---

## Instalação técnica

### Pré-requisitos

- Python 3.10 ou mais novo. Testado em Linux com Python 3.12, em 16/12/2026.
- `numpy` e `opencv-python-headless`. **Nenhum modelo de IA é baixado ou usado.** Custo: zero.

```bash
git clone https://github.com/inematds/velocidade-na-rua.git
cd velocidade-na-rua
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
```

### Ver funcionando (rua simulada, com gabarito)

```bash
python -m velocidade.simular --saida exemplos
python -m velocidade.medir exemplos/simulacao.mp4 --calibracao exemplos/simulacao.calibracao.json --saida saida
cat exemplos/simulacao.gabarito.json      # as velocidades verdadeiras
```

### Medir o seu vídeo

```bash
python -m velocidade.calibrar rua.mp4 --saida calibrar.html   # abra no navegador, marque as linhas, baixe calibracao.json
python -m velocidade.medir rua.mp4 --calibracao calibracao.json --saida saida
```

Saem `saida/anotado.mp4`, `saida/velocidades.csv` e `saida/grafico.png`. O `calibracao.json`:

| Campo | O que é |
|---|---|
| `linha_a`, `linha_b` | dois pontos cada, em fração do quadro (0 a 1) |
| `distancia_m` | metros entre as linhas, medidos no chão |
| `erro_distancia_m` | quanto a sua medida pode errar; obrigatório |
| `limite_kmh` | opcional; liga as respostas `acima`, `dentro` e `incerto` |
| `contato` | borda do carro a seguir: `baixo` (padrão), `cima`, `esquerda` ou `direita` |
| `erro_pixel` | incerteza da borda do carro, em pixels (padrão 2) |
| `area_min`, `limiar`, `sombra` | ajustes finos: menor mancha, sensibilidade e corte da sombra |
| `origem_distancia` | texto livre que sai no relatório |

Rua vista de lado: use linhas em pé e `"contato": "direita"` ou `"esquerda"`.

### Como funciona por dentro

1. **Detectar:** subtração de fundo (OpenCV MOG2), com a exposição automática da câmera desfeita antes.
2. **Seguir:** cada mancha é ligada à trilha de previsão mais próxima; o ponto seguido é a borda junto ao chão.
3. **Cruzar:** uma reta ajustada em até 6 quadros dá o instante do cruzamento em fração de quadro, no relógio do vídeo.
4. **Calcular:** `km/h = distância ÷ tempo × 3,6`. A margem é o pior caso entre o erro da distância e o da borda do carro.
5. **Descartar:** em perspectiva, um carro firme descreve a curva `(a·t + b) ÷ (c·t + 1)`. Se a trilha foge dela, são dois
   carros juntos, um encoberto ou uma freada forte, e não sai número.

### O que foi medido (16/12/2026)

`python -m velocidade.provar` sorteia ruas simuladas em 3D e compara com a velocidade verdadeira. O resultado está em
[`exemplos/prova.json`](exemplos/prova.json):

| Medida | Resultado |
|---|---|
| Carros que passaram, em 6 ruas | 58 |
| Medidos | 48 |
| Dentro da margem | 48 de 48 |
| Erro médio e maior erro | 0,25 e 0,64 km/h (margem média de 1,93) |
| Descartados / não seguidos | 3 / 7 |

Trocar 30 m por 15 m no mesmo vídeo muda um carro de 83,5 para 41,8 km/h (`exemplos/simulacao.distancia-errada.json`).

A simulação é mais limpa que a rua de verdade: distância exata, câmera imóvel, dia claro. Na sua rua o erro pode ser maior.

**Vídeo real.** `car-detection.mp4`, de [intel-iot-devkit/sample-videos](https://github.com/intel-iot-devkit/sample-videos)
(Intel, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)): os 4 carros foram seguidos, entre 10 e 17 km/h. É
**estimativa**: ninguém mediu a distância no local, então supusemos um comprimento de carro (4,5 m ± 0,5 m). O trecho em
`guia/assets/demo-real.mp4` foi cortado e recebeu as nossas marcações.

```bash
curl -LO https://github.com/intel-iot-devkit/sample-videos/raw/master/car-detection.mp4
python -m velocidade.medir car-detection.mp4 --calibracao exemplos/real.calibracao.json --saida saida/real
```

### Detector opcional (desligado)

`velocidade/detector_yolo.py` aceita um peso de detecção para chuva, noite ou trânsito denso (`--yolo peso.pt`). Não foi testado
aqui, não vem instalado e o projeto não baixa modelo. Confira a licença do `ultralytics` e do peso antes de usar.

### Testes

```bash
pip install pytest && python -m pytest -q      # 18 testes, cerca de 1 minuto
```

Cobrem: velocidade dentro da margem nos dois sentidos, distância errada, medida chutada, carros juntos, cruzamento em fração de
quadro, relógio do vídeo, calibração impossível, linha de comando e o detector opcional fora do caminho.

## O processo, do início ao fim

Quem faz: 🧠 você · ⚙️ script · 🤖 Claude Code/Codex.

1. 🧠 Grave a rua de dia, com a câmera parada e sem câmera lenta.
2. 🧠 Meça com trena, pela calçada, a distância entre dois pontos que aparecem no vídeo.
3. ⚙️ `python -m velocidade.calibrar rua.mp4` e 🧠 marque as linhas e informe a distância e o erro dela.
4. ⚙️ `python -m velocidade.medir rua.mp4 --calibracao calibracao.json --saida saida`
5. 🧠 Assista ao `anotado.mp4`: as caixas seguem os carros? Compare com um carro de velocidade conhecida.
6. 🧠 Leia a planilha pela margem, guarde-a e apague o vídeo.
7. 🤖 Mudou o código? `python -m pytest -q` e `python -m velocidade.provar`, e atualize os números do README e do guia.

## Licença

Código sob [MIT](LICENSE). O vídeo da Intel segue a CC BY 4.0.
