# Falhas

| data | o que quebrou | menor correção | prompt \| infra |
|---|---|---|---|
| 16/12/2026 | Celular grava com intervalo variável entre quadros; contar quadros ÷ taxa média daria velocidade errada | `instante()` lê o relógio do vídeo (`CAP_PROP_POS_MSEC`) | infra |
| 16/12/2026 | Carro que alcança outro vira uma mancha só e saiu 62,9 no lugar de 78,6 km/h, sem aviso | `desvio_do_caminho()` descarta o caminho que não cabe na curva de um carro firme | infra |
| 16/12/2026 | Câmera que muda de brilho sozinha: metade dos carros do vídeo real sumiu | `_brilho()` iguala a mediana da imagem e `limiar` maior na calibração | infra |
| 16/12/2026 | Todas as medidas ~1% baixas: a borda usada era o primeiro pixel depois do carro | `ponto_contato` usa o último pixel do carro (−1) | infra |
