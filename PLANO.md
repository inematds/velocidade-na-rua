# Plano: Velocidade na Rua

**Pedido (Nei, 16/12/2026):** "um projeto que mede velocidade de trânsito olha esse projeto e planeje sobre ele construiu um
publique no portal publique no inema.vibe lives1e lives4"

## O que vamos construir
Um programa que recebe um vídeo de câmera parada e devolve a velocidade de cada carro, **com a margem de erro ao lado**.
Duas linhas no chão, a distância real entre elas medida com trena, e o tempo que o carro leva de uma à outra.

## Decisões
| Decisão | Por quê |
|---|---|
| OpenCV puro (subtração de fundo + rastreio), sem modelo de IA | Câmera parada não precisa de modelo; roda em computador comum, sem baixar pesos |
| Detector trocável (`detector_yolo.py`, opcional) | Chuva, noite e trânsito denso pedem mais; fica escrito, desligado e fora dos testes |
| Cruzamento em fração de quadro | Arredondar para o quadro inteiro joga fora precisão em carro rápido |
| Margem de erro em todo resultado | A distância errada estraga a conta sem dar nenhum sinal; a margem deixa isso à vista |
| Provar com simulação 3D de velocidade conhecida | Só dá para dizer "acerta" quando se sabe a resposta certa |

## Etapas
1. Núcleo: detectar, seguir, cruzar, calcular, margem.
2. Simulador com câmera em perspectiva e gabarito.
3. Testes: erro dentro da margem; distância errada dá resultado errado na mesma proporção.
4. Vídeo real de licença livre, rotulado como estimativa.
5. README, playbook e guia em PT/EN/ES; portal, INEMA.VIBE e dois Shorts diferentes.

## Fora do plano
Multa, leitura de placa, identificação de pessoa, radar homologado.
