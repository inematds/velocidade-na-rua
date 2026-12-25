# Velocidade na Rua

[![Velocidade na Rua: meça os carros da sua rua com um vídeo](guia/assets/banner.jpg)](https://inematds.github.io/velocidade-na-rua/guia/)

**🇧🇷 [Português](README.md) · 🇺🇸 [English](README.en.md) · 🇪🇸 [Español](README.es.md)**

## O que é

O Velocidade na Rua é um programa gratuito que mostra a quantos km/h cada carro passou num vídeo de câmera parada. Serve para
quem mora numa rua onde os carros correm e quer um número para mostrar. Você filma com o celular parado e mede com trena a
distância entre dois pontos do chão; o programa conta o tempo de cada carro entre eles e entrega o vídeo anotado, uma planilha e
um gráfico, sempre com a margem de erro. Também conta os veículos numa linha, por sentido (ida e volta) e por porte (pequeno e
grande), guarda uma foto pequena de cada passagem com a placa borrada e monta um relatório que abre no navegador. Não é radar
oficial e não serve para multa.

## 📖 Guia de uso

Guia completo, sem nada técnico: **https://inematds.github.io/velocidade-na-rua/guia/**

Construir do zero: [PLAYBOOK.md](PLAYBOOK.md)

Vídeos: [Meça a sua rua](https://www.youtube.com/watch?v=1otUoY3iDqI) · [84 ou 42 km/h?](https://www.youtube.com/watch?v=7yzHXX-5awU)

## Para começar sem programar

Abra o Claude Code ou o Codex numa pasta sua e cole:

```text
Leia o repositório https://github.com/inematds/velocidade-na-rua (comece pelo README). Me explique em linguagem simples o que ele mede, como, e o que ele não garante. Não instale nada antes do meu sim. Com o meu sim: baixe o projeto numa pasta minha, instale o que ele pede, rode os testes, gere a rua simulada e me mostre o vídeo com as velocidades ao lado das velocidades verdadeiras. Se eu quiser, conte também quantos passam em cada sentido e de que porte, e abra o relatório. Depois me ajude com o meu vídeo, um passo de cada vez: confira se a câmera está parada, me diga quais dois pontos do chão marcar, me pergunte a distância que eu medi com trena e quanto essa medida pode errar, e só então meça. Se eu não tiver medido a distância, não chute: me avise que o resultado é só uma estimativa. No fim, me explique quais carros ficaram acima, dentro ou incertos, e o que eu posso e o que eu não posso afirmar com isso.
```

## O que ele não faz

- **Não é radar homologado e não serve para multa** nem como prova oficial. Use o número para pedir a medição oficial.
- **Não lê placa e não identifica pessoa**, de propósito. A foto de cada passagem sai pequena, com a parte de baixo (a placa)
  borrada, fica só no seu computador e é apagada sozinha depois de `recortes_dias` (7 por padrão).
- **Não diz se é carro, moto, caminhão ou ônibus.** Separa só "pequeno" e "grande" pelo comprimento aparente. Separar por tipo
  exige o detector YOLO opcional, que não vem instalado e não foi aprovado neste projeto.
- **Não percebe distância errada.** Metade da distância dá metade da velocidade, sem nenhum aviso.
- Não mede todos: noite, chuva, carro da cor do asfalto, trânsito parado e carro encoberto atrapalham.
- A margem conta o erro da sua medida e da borda do carro. Ela não conta câmera que se mexe nem vídeo em câmera lenta.

**Privacidade (LGPD).** Placa e rosto podem identificar alguém e são dados pessoais. Aponte para o asfalto, guarde a planilha,
apague o vídeo e não publique imagem com placa legível. Isto é um cuidado geral, não orientação jurídica.

## Quanto custa

O guia e o kit são grátis, e medir os carros não tem cobrança por uso. Você precisa ter celular, apoio firme, trena e computador. Só paga a assinatura do Claude Code ou do Codex se quiser a ajuda da IA; confira o preço no site oficial.

- **🧠 IA:** Explica o projeto, instala com o seu sim e ajuda você a medir e a ler o resultado. Isso gasta o limite do seu plano. É opcional.
- **⚙️ Programa, sem IA:** Cria a página para você marcar as linhas, mede a velocidade, conta os veículos e monta vídeo, planilha, gráfico e relatório. Roda no seu computador, sem gastar IA.

## O que vem no kit

Este kit serve para você estimar a velocidade dos carros da sua rua, com a margem de erro, a partir de um vídeo de câmera parada e de uma medida feita no chão. Para isso, você recebe:

**O que o programa faz**

- **[Página para marcar as linhas](velocidade/calibrar.py)**: abre um quadro do seu vídeo para você clicar nas duas linhas e informar a distância e o erro da medida.
- **[Medidor de velocidade](velocidade/medir.py)**: calcula os km/h dos carros que consegue seguir entre as linhas e gera vídeo anotado, planilha e gráfico, com a margem.
- **[Contador de veículos](velocidade/contar.py)**: conta quem cruza uma linha, por sentido e porte, e monta um relatório com fotos pequenas, borradas na parte de baixo.
- **[Rua simulada](velocidade/simular.py)**: cria um vídeo de rua desenhada, com dez carros de velocidade conhecida, para você testar o medidor antes de filmar.
- **[Prova de acerto](velocidade/provar.py)**: sorteia ruas simuladas, mede os carros e compara cada resultado com a velocidade verdadeira.

**O que vem junto**

- **[Passo a passo para construir](PLAYBOOK.md)**: ensina a montar o programa do zero, com prompts (pedidos prontos para a sua IA) e conferências ao longo das etapas.
- **[Exemplos de calibração](exemplos)**: mostra fichas prontas com linhas e distância: a rua simulada, um vídeo real estimado e uma distância errada de propósito.
- **[Resultado da prova](exemplos/prova.json)**: traz os números já medidos em seis ruas simuladas: 48 de 58 carros medidos, todos dentro da margem de erro.
- **[Testes automáticos](tests/test_medir.py)**: confere se a conta, a margem, a contagem e o borrão das fotos continuam certos depois de uma mudança no programa.
- **[Encaixe para detector de IA](velocidade/detector_yolo.py)**: permite ligar ao medidor um detector de veículos por IA, instalado por você; é opcional e não foi testado aqui.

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

### Contar veículos (linha, sentido, porte, relatório)

```bash
python -m velocidade.contar exemplos/simulacao.mp4 --calibracao exemplos/simulacao.calibracao.json --saida saida/contagem
# 10 passagens: ida 5, volta 5; pequeno 9, grande 0, sem medida 1
```

Demonstração com ônibus (a imagem do guia): rua simulada com 9 veículos, 2 deles ônibus de 11 m, intervalo de 5 s. Resultado:
8 contados, sentido certo em todos, os 2 ônibus marcados como "grande"; o carro de 84 km/h se perdeu.

Usa a mesma calibração e conta quem cruza a `linha_contagem` (sem ela, a linha do meio entre A e B). Para cada passagem anota
hora, sentido ("ida" = de A para B), porte e km/h quando o veículo também cruzou as duas linhas. Gera:

- `eventos.csv`: uma linha por passagem; `contagem.csv`: total por intervalo (`intervalo_s`, 60 s por padrão), por sentido e porte;
- `recortes/`: foto de até 160 px de cada passagem, placa borrada, apagada depois de `recortes_dias`;
- `relatorio.html`: totais, gráfico por tempo e as fotos, com filtro por sentido e porte. Abre sem internet.

O porte vem do comprimento aparente da caixa, convertido em metros pelo próprio movimento do veículo (metros por quadro ÷
pixels por quadro). A caixa inclui a altura vista de cima, por isso o número passa do comprimento real: na rua simulada, carro de
4,3 m dá cerca de 8 m e ônibus de 11 m dá cerca de 17 m. O corte padrão é `porte_limite_m: 12`; ajuste olhando o relatório da sua
rua. Sem km/h (o veículo não cruzou as duas linhas) o porte fica "sem medida". Campos novos da calibração, todos opcionais:
`linha_contagem`, `porte_limite_m`, `intervalo_s`, `recortes_dias` e `inicio` (hora de início da gravação, para a coluna hora).

### Detector opcional (desligado)

`velocidade/detector_yolo.py` aceita um peso de detecção para chuva, noite, trânsito denso ou para separar carro, moto, caminhão e
ônibus (`--yolo peso.pt`). Não foi testado
aqui, não vem instalado e o projeto não baixa modelo. Confira a licença do `ultralytics` e do peso antes de usar.

### Testes

```bash
pip install pytest && python -m pytest -q      # 23 testes, cerca de 1 minuto
```

Cobrem: velocidade dentro da margem nos dois sentidos, distância errada, medida chutada, carros juntos, cruzamento em fração de
quadro, relógio do vídeo, calibração impossível, linha de comando, o detector opcional fora do caminho e a contagem (rua
simulada com 2 carros e 2 ônibus, um de cada em cada sentido: total, sentido, porte, relatório, recorte apagado e placa borrada).

## O processo, do início ao fim

Quem faz: 🧠 você · ⚙️ script · 🤖 Claude Code/Codex.

1. 🧠 Grave a rua de dia, com a câmera parada e sem câmera lenta.
2. 🧠 Meça com trena, pela calçada, a distância entre dois pontos que aparecem no vídeo.
3. ⚙️ `python -m velocidade.calibrar rua.mp4` e 🧠 marque as linhas e informe a distância e o erro dela.
4. ⚙️ `python -m velocidade.medir rua.mp4 --calibracao calibracao.json --saida saida`
5. ⚙️ (contagem) `python -m velocidade.contar rua.mp4 --calibracao calibracao.json --saida saida` e 🧠 abra o `relatorio.html`.
6. 🧠 Assista ao `anotado.mp4`: as caixas seguem os carros? Compare com um carro de velocidade conhecida.
7. 🧠 Leia a planilha pela margem, guarde-a e apague o vídeo.
8. 🤖 Mudou o código? `python -m pytest -q` e `python -m velocidade.provar`, e atualize os números do README e do guia.

## Licença

Código sob [MIT](LICENSE). O vídeo da Intel segue a CC BY 4.0.
