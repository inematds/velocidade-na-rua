# Velocidade na Rua

[![Velocidade na Rua, mide la velocidad de los autos de tu calle con un video](guia/assets/banner-es.jpg)](https://inematds.github.io/velocidade-na-rua/guia/es/)

**🇧🇷 [Português](README.md) · 🇺🇸 [English](README.en.md) · 🇪🇸 [Español](README.es.md)**

## Qué es

Velocidade na Rua es un programa gratuito que muestra a cuántos km/h pasó cada auto en un video grabado con una cámara fija. Sirve
para quienes viven en una calle donde los autos van rápido y quieren una cifra que puedan mostrar. Graba con el celular fijo y mide
con una cinta métrica la distancia entre dos puntos del suelo. El programa calcula cuánto tarda cada auto en pasar de un punto al
otro y entrega el video con marcas, una hoja de cálculo y un gráfico, siempre con el margen de error. También cuenta los vehículos
que cruzan una línea, por sentido (ida y vuelta) y por tamaño (pequeño y grande), guarda una foto pequeña de cada paso con la placa
difuminada y genera un informe que se abre en el navegador. No es un radar oficial y no sirve para imponer multas.

## 📖 Guía de uso

Consulta la guía completa, sin tecnicismos, en **https://inematds.github.io/velocidade-na-rua/guia/es/**

Para construir el proyecto desde cero, consulta [PLAYBOOK.es.md](PLAYBOOK.es.md).

## Para empezar sin programar

Abre Claude Code o Codex en una carpeta tuya y pega lo siguiente.

```text
Lee el repositorio https://github.com/inematds/velocidade-na-rua (empieza por el README). Explícame en palabras sencillas qué mide, cómo lo mide y qué no garantiza. No instales nada hasta que te diga que sí. Cuando te dé permiso, descarga el proyecto en una carpeta mía, instala lo que necesite, ejecuta las pruebas, genera la calle simulada y muéstrame el video con las velocidades medidas junto a las velocidades reales. Después ayúdame con mi video, un paso a la vez. Verifica que la cámara esté fija, dime qué dos puntos del suelo debo marcar, pregúntame qué distancia medí con la cinta métrica y cuánto podría variar esa medida, y solo entonces mide las velocidades. Si no he medido la distancia, no la inventes. Avísame que el resultado es solo una estimación. Al final, explícame qué autos superaron el límite, cuáles quedaron dentro del límite, en cuáles el resultado fue incierto y qué puedo afirmar con esos datos.
```

## Qué no hace

- **No es un radar homologado y no sirve para imponer multas** ni como prueba oficial. Usa la cifra para solicitar una medición oficial.
- **No lee placas ni identifica personas**, por diseño. La foto de cada paso es pequeña, tiene difuminada la parte inferior (donde
  está la placa), se guarda solo en tu computadora y se borra automáticamente después de `recortes_dias` (7 por defecto).
- **No distingue entre autos, motos, camiones y autobuses.** Solo los clasifica como pequeños o grandes según su longitud aparente.
  Distinguirlos por tipo requiere el detector opcional YOLO, que no viene instalado y no fue aprobado para este proyecto.
- **No detecta una distancia incorrecta.** Si ingresas la mitad de la distancia, obtendrás la mitad de la velocidad, sin ningún aviso.
- No mide todos los vehículos. La noche, la lluvia, los autos del color del asfalto, el tráfico detenido y los autos tapados por
  otros dificultan la medición.
- El margen incluye el error de tu medición y el del borde del auto. No toma en cuenta el movimiento de la cámara ni el video en
  cámara lenta.

**Privacidad (LGPD).** Las placas y los rostros pueden identificar a una persona y son datos personales. Apunta la cámara al
asfalto, guarda la hoja de cálculo, borra el video y evita publicar imágenes con placas legibles. Estas son precauciones generales.
Para orientación jurídica, consulta a un profesional.

---

## Instalación técnica

### Requisitos previos

- Python 3.10 o posterior. Probado en Linux con Python 3.12 el 16/12/2026.
- `numpy` y `opencv-python-headless`. **El programa funciona sin descargar ni usar modelos de IA.** El costo es cero.

```bash
git clone https://github.com/inematds/velocidade-na-rua.git
cd velocidade-na-rua
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
```

### Probar el programa (calle simulada con velocidades de referencia)

```bash
python -m velocidade.simular --saida exemplos
python -m velocidade.medir exemplos/simulacao.mp4 --calibracao exemplos/simulacao.calibracao.json --saida saida
cat exemplos/simulacao.gabarito.json      # as velocidades verdadeiras
```

### Medir las velocidades en tu video

```bash
python -m velocidade.calibrar rua.mp4 --saida calibrar.html   # abra no navegador, marque as linhas, baixe calibracao.json
python -m velocidade.medir rua.mp4 --calibracao calibracao.json --saida saida
```

El programa genera `saida/anotado.mp4`, `saida/velocidades.csv` y `saida/grafico.png`. Estos son los campos de `calibracao.json`.

| Campo | Qué es |
|---|---|
| `linha_a`, `linha_b` | dos puntos por línea, expresados como fracciones del fotograma (de 0 a 1) |
| `distancia_m` | distancia entre las líneas, medida en el suelo, en metros |
| `erro_distancia_m` | cuánto puede variar tu medición. Es obligatorio |
| `limite_kmh` | campo opcional que habilita los resultados `acima`, `dentro` e `incerto` |
| `contato` | borde del auto que se sigue. Admite `baixo` (por defecto), `cima`, `esquerda` o `direita` |
| `erro_pixel` | incertidumbre en la posición del borde del auto, en píxeles (2 por defecto) |
| `area_min`, `limiar`, `sombra` | ajustes del tamaño mínimo de la mancha, la sensibilidad y el filtrado de sombras |
| `origem_distancia` | texto libre que aparece en el informe |

Si la calle se ve de lado, usa líneas verticales y `"contato": "direita"` o `"esquerda"`.

### Cómo funciona por dentro

1. **Detectar.** Se corrigen las variaciones de la exposición automática de la cámara y luego se aplica la sustracción de fondo
   (OpenCV MOG2).
2. **Seguir.** Cada mancha se asocia con la trayectoria cuya posición predicha queda más cerca. Se sigue el borde junto al suelo.
3. **Cruzar.** Se ajusta una recta con hasta 6 fotogramas para obtener el instante del cruce con precisión de una fracción de
   fotograma, según el tiempo del video.
4. **Calcular.** `km/h = distancia ÷ tiempo × 3,6`. El margen se calcula para el peor caso al combinar el error de la distancia
   con el de la posición del borde del auto.
5. **Descartar.** En perspectiva, un auto que avanza a velocidad constante describe la curva `(a·t + b) ÷ (c·t + 1)`. Si la
   trayectoria se aparta de la curva, puede haber dos autos juntos, uno tapado o un frenado brusco. En ese caso se omite la velocidad.

### Qué se midió (16/12/2026)

`python -m velocidade.provar` genera al azar calles simuladas en 3D y compara las mediciones con la velocidad real. El resultado
está en [`exemplos/prova.json`](exemplos/prova.json).

| Medición | Resultado |
|---|---|
| Autos que pasaron en 6 calles | 58 |
| Autos medidos | 48 |
| Dentro del margen | 48 de 48 |
| Error promedio y error máximo | 0,25 y 0,64 km/h (margen promedio de 1,93) |
| Descartados / sin seguimiento | 3 / 7 |

Cambiar 30 m por 15 m en el mismo video cambia la velocidad de un auto de 83,5 a 41,8 km/h (`exemplos/simulacao.distancia-errada.json`).

La simulación tiene condiciones más controladas que una calle real, con una distancia exacta, una cámara fija y luz de día. En
tu calle, el error puede ser mayor.

**Video real.** En `car-detection.mp4`, de [intel-iot-devkit/sample-videos](https://github.com/intel-iot-devkit/sample-videos)
(Intel, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)), el programa siguió a los 4 autos y calculó velocidades entre
10 y 17 km/h. Son **estimaciones**. Como nadie midió la distancia en el lugar, supusimos una longitud de auto de 4,5 m ± 0,5 m.
Recortamos el fragmento de `guia/assets/demo-real.mp4` y le agregamos nuestras marcas.

```bash
curl -LO https://github.com/intel-iot-devkit/sample-videos/raw/master/car-detection.mp4
python -m velocidade.medir car-detection.mp4 --calibracao exemplos/real.calibracao.json --saida saida/real
```

### Contar vehículos (línea, sentido, tamaño, informe)

```bash
python -m velocidade.contar exemplos/simulacao.mp4 --calibracao exemplos/simulacao.calibracao.json --saida saida/contagem
# 10 passagens: ida 5, volta 5; pequeno 9, grande 0, sem medida 1
```

Usa la misma calibración y cuenta los vehículos que cruzan la `linha_contagem`. Si no se define, usa la línea intermedia entre
A y B. Para cada paso registra la hora, el sentido (`ida` = de A a B), el tamaño y los km/h si el vehículo también cruzó ambas
líneas. Los resultados se guardan en estos archivos y carpetas.

- `eventos.csv` contiene una fila por paso. `contagem.csv` contiene el total por intervalo (`intervalo_s`, 60 s por defecto), sentido y tamaño.
- `recortes/` guarda una foto de hasta 160 px de cada paso, con la placa difuminada. La foto se borra después de `recortes_dias`.
- `relatorio.html` muestra los totales, un gráfico a lo largo del tiempo y las fotos, con filtros por sentido y tamaño. Se abre sin internet.

El tamaño se calcula a partir de la longitud aparente del recuadro. Para convertirla a metros se usa el movimiento del propio
vehículo (metros por fotograma ÷ píxeles por fotograma). El recuadro incluye la altura que se ve desde arriba, por lo que la
medida supera la longitud real. En la calle simulada, un auto de 4,3 m da cerca de 8 m y un autobús de 11 m da cerca de 17 m.
El umbral por defecto es `porte_limite_m: 12`. Ajústalo según el informe de tu calle. Cuando el vehículo no cruza las dos líneas,
no se calculan los km/h y el tamaño queda como `sem medida`. Los campos nuevos de la calibración son opcionales e incluyen
`linha_contagem`, `porte_limite_m`, `intervalo_s`, `recortes_dias` e `inicio` (hora de inicio de la grabación, para la columna `hora`).

### Detector opcional (desactivado)

`velocidade/detector_yolo.py` acepta un archivo de pesos para detectar vehículos de noche, con lluvia o con tráfico intenso, o
para distinguir entre autos, motos, camiones y autobuses (`--yolo peso.pt`). El detector no se probó en este proyecto, no viene
instalado y el programa no descarga modelos. Revisa la licencia de `ultralytics` y la del archivo de pesos antes de usarlo.

### Pruebas

```bash
pip install pytest && python -m pytest -q      # 23 testes, cerca de 1 minuto
```

Las pruebas cubren la velocidad dentro del margen en ambos sentidos, una distancia incorrecta, una distancia estimada sin
medir, autos juntos, el instante de cruce en una fracción de fotograma, el tiempo del video, una calibración imposible, la línea
de comandos, el funcionamiento con el detector opcional desactivado y el conteo. Para el conteo se usa una calle simulada con 2
autos y 2 autobuses, uno de cada tipo en cada sentido. Se verifican el total, el sentido, el tamaño, el informe, el borrado de
los recortes y el difuminado de las placas.

## El proceso, de principio a fin

Quién se encarga de cada paso → 🧠 tú · ⚙️ script · 🤖 Claude Code/Codex.

1. 🧠 Graba la calle de día, con la cámara fija y sin cámara lenta.
2. 🧠 Desde la acera, mide con una cinta métrica la distancia entre dos puntos que se vean en el video.
3. ⚙️ Ejecuta `python -m velocidade.calibrar rua.mp4` y 🧠 marca las líneas e indica la distancia y su margen de error.
4. ⚙️ `python -m velocidade.medir rua.mp4 --calibracao calibracao.json --saida saida`
5. ⚙️ Para el conteo, ejecuta `python -m velocidade.contar rua.mp4 --calibracao calibracao.json --saida saida` y 🧠 abre `relatorio.html`.
6. 🧠 Mira `anotado.mp4` y verifica si los recuadros siguen a los autos. Compara el resultado con el de un auto que circule a una velocidad conocida.
7. 🧠 Interpreta los valores de la hoja de cálculo teniendo en cuenta el margen de error, guarda la hoja y borra el video.
8. 🤖 Si cambiaste el código, ejecuta `python -m pytest -q` y `python -m velocidade.provar`, y actualiza las cifras del README y de la guía.

## Licencia

El código se distribuye bajo la licencia [MIT](LICENSE). El video de Intel se distribuye bajo la licencia CC BY 4.0.