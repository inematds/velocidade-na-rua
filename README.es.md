# Velocidade na Rua

[![Velocidade na Rua: mide la velocidad de los carros de tu calle con un video](guia/assets/banner-es.jpg)](https://inematds.github.io/velocidade-na-rua/guia/es/)

**🇧🇷 [Português](README.md) · 🇺🇸 [English](README.en.md) · 🇪🇸 [Español](README.es.md)**

## Qué es

Velocidade na Rua es un programa gratuito que muestra a cuántos km/h pasó cada carro en un video grabado con una cámara fija. Sirve para quienes viven en una calle donde los carros pasan rápido y quieren tener una cifra para mostrar. Grabas con el celular fijo y mides con una cinta métrica la distancia entre dos puntos del suelo. El programa calcula cuánto tarda cada carro en pasar de un punto al otro y genera un video con marcaciones, una hoja de cálculo y un gráfico, siempre con el margen de error. También cuenta los vehículos que cruzan una línea por sentido (ida y vuelta) y por tamaño (pequeño y grande), guarda una foto pequeña de cada paso con la placa difuminada y genera un informe que se abre en el navegador. No es un radar oficial y no sirve para poner multas.

## 📖 Guía de uso

Guía completa, sin detalles técnicos: **https://inematds.github.io/velocidade-na-rua/guia/es/**

Construir desde cero: [PLAYBOOK.es.md](PLAYBOOK.es.md)

Videos: [Mide la velocidad en tu calle](https://www.youtube.com/watch?v=1otUoY3iDqI) · [¿84 o 42 km/h?](https://www.youtube.com/watch?v=7yzHXX-5awU)

## Para empezar sin programar

Abre Claude Code o Codex en una carpeta tuya y pega lo siguiente:

```text
Lee el repositorio https://github.com/inematds/velocidade-na-rua (empieza por el README). Explícame en palabras sencillas qué mide, cómo lo mide y qué no garantiza. No instales nada hasta que te diga que sí. Cuando te dé el visto bueno, descarga el proyecto en una carpeta mía, instala lo que necesita, ejecuta las pruebas, genera la calle simulada y muéstrame el video con las velocidades medidas junto a las velocidades reales. Si quiero, cuenta también cuántos vehículos pasan en cada sentido y de qué tamaño son, y abre el informe. Después ayúdame con mi video, un paso a la vez: verifica que la cámara esté fija, dime qué dos puntos del suelo marcar, pregúntame qué distancia medí con la cinta métrica y cuánto puede variar esa medición, y solo entonces mide la velocidad. Si no medí la distancia, no inventes un valor: avísame que el resultado es solo una estimación. Al final, explícame qué carros quedaron por encima del límite, cuáles quedaron dentro y en cuáles el resultado es incierto, y qué puedo afirmar y qué no con esos resultados.
```

## Qué no hace

- **No es un radar homologado y no sirve para poner multas** ni como prueba oficial. Usa la cifra para solicitar una medición oficial.
- **No lee placas ni identifica a nadie**, por diseño. La foto de cada paso es pequeña, lleva difuminada la parte inferior (donde está la placa), se guarda solo en tu computadora y se borra automáticamente después de `recortes_dias` (7 días de manera predeterminada).
- **No distingue entre carros, motos, camiones y autobuses.** Solo clasifica los vehículos como pequeños o grandes según su longitud aparente. Distinguirlos por tipo requiere el detector opcional YOLO, que no viene instalado y no fue aprobado en este proyecto.
- **No detecta si la distancia es incorrecta.** Si ingresas la mitad de la distancia, obtendrás la mitad de la velocidad sin ningún aviso.
- No mide todos los vehículos. La noche, la lluvia, los carros del color del asfalto, el tráfico detenido y los carros ocultos dificultan la medición.
- El margen incluye el error al medir la distancia y al ubicar el borde del carro. Quedan fuera los errores provocados por el movimiento de la cámara o por el video en cámara lenta.

**Privacidad (LGPD).** Las placas y los rostros pueden identificar a una persona y son datos personales. Apunta la cámara al asfalto, guarda la hoja de cálculo, borra el video y evita publicar imágenes con placas legibles. Estas son precauciones generales y no constituyen asesoría legal.

## Cuánto cuesta

La guía y el kit son gratis, y medir los carros no tiene cobro por uso. Necesitas tener celular, soporte firme, cinta métrica y computadora. Solo pagas la suscripción de Claude Code o de Codex si quieres la ayuda de la IA; consulta el precio en el sitio oficial.

- **🧠 IA:** Explica el proyecto, lo instala con tu autorización y te ayuda a medir y a leer el resultado. Esto consume el límite de tu plan. Es opcional.
- **⚙️ Programa, sin IA:** Abre la página para que marques las líneas, mide la velocidad, cuenta los vehículos y arma video, hoja de cálculo, gráfico e informe. Funciona en tu computadora, sin gastar IA.

## Qué incluye el kit

Este kit te ayuda a estimar la velocidad de los carros de tu calle, con el margen de error, a partir de un video de cámara fija y de una medida tomada en el suelo. Para eso, recibes lo siguiente:

**Qué hace el programa**

- **[Página para marcar las líneas](velocidade/calibrar.py)**: abre un cuadro de tu video para que hagas clic en las dos líneas e indiques la distancia y el error de la medida.
- **[Medidor de velocidad](velocidade/medir.py)**: calcula los km/h de los carros que logra seguir entre las líneas y genera un video anotado, una hoja de cálculo y una gráfica, con el margen.
- **[Contador de vehículos](velocidade/contar.py)**: cuenta los vehículos que cruzan una línea, por sentido y tamaño, y arma un informe con fotos pequeñas, difuminadas en la parte de abajo.
- **[Calle simulada](velocidade/simular.py)**: crea un video de una calle dibujada, con diez carros de velocidad conocida, para que pruebes el medidor antes de grabar.
- **[Prueba de precisión](velocidade/provar.py)**: genera calles simuladas al azar, mide los carros y compara cada resultado con la velocidad real.

**Qué viene incluido**

- **[Paso a paso para construirlo](PLAYBOOK.es.md)**: enseña a armar el programa desde cero, con prompts (pedidos listos para tu IA) y verificaciones a lo largo de las etapas.
- **[Ejemplos de calibración](exemplos)**: muestra fichas listas con líneas y distancia: la calle simulada, un video real estimado y una distancia equivocada a propósito.
- **[Resultado de la prueba](exemplos/prova.json)**: trae las cifras ya medidas en seis calles simuladas: 48 de 58 carros medidos, todos dentro del margen de error.
- **[Pruebas automáticas](tests/test_medir.py)**: verifican si el cálculo, el margen, el conteo y el difuminado de las fotos siguen correctos después de un cambio en el programa.
- **[Conexión para detector de IA](velocidade/detector_yolo.py)**: permite conectar al medidor un detector de vehículos por IA, instalado por ti; es opcional y no se probó aquí.

---

## Instalación técnica

### Requisitos previos

- Python 3.10 o posterior. Probado en Linux con Python 3.12 el 16/12/2026.
- `numpy` y `opencv-python-headless`. **No se descarga ni se usa ningún modelo de IA.** Costo cero.

```bash
git clone https://github.com/inematds/velocidade-na-rua.git
cd velocidade-na-rua
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
```

### Verlo en acción (calle simulada con velocidades de referencia)

```bash
python -m velocidade.simular --saida exemplos
python -m velocidade.medir exemplos/simulacao.mp4 --calibracao exemplos/simulacao.calibracao.json --saida saida
cat exemplos/simulacao.gabarito.json      # as velocidades verdadeiras
```

### Medir con tu video

```bash
python -m velocidade.calibrar rua.mp4 --saida calibrar.html   # abra no navegador, marque as linhas, baixe calibracao.json
python -m velocidade.medir rua.mp4 --calibracao calibracao.json --saida saida
```

Se generan `saida/anotado.mp4`, `saida/velocidades.csv` y `saida/grafico.png`. El archivo `calibracao.json` contiene los siguientes campos.

| Campo | Qué significa |
|---|---|
| `linha_a`, `linha_b` | dos puntos por línea, expresados como fracciones del fotograma (de 0 a 1) |
| `distancia_m` | distancia en metros entre las líneas, medida en el suelo |
| `erro_distancia_m` | cuánto puede variar tu medición (obligatorio) |
| `limite_kmh` | valor opcional que habilita los resultados `acima`, `dentro` e `incerto` |
| `contato` | borde del carro que se sigue, ya sea `baixo` (predeterminado), `cima`, `esquerda` o `direita` |
| `erro_pixel` | incertidumbre de la posición del borde del carro, en píxeles (2 de manera predeterminada) |
| `area_min`, `limiar`, `sombra` | ajustes finos del área mínima de detección, la sensibilidad y el filtrado de sombras |
| `origem_distancia` | texto libre que aparece en el informe |

Si la calle se ve de lado, usa líneas verticales y `"contato": "direita"` o `"esquerda"`.

### Cómo funciona por dentro

1. **Detectar.** Se corrige primero el efecto de la exposición automática de la cámara y luego se aplica la sustracción de fondo (OpenCV MOG2).
2. **Seguir.** Cada región detectada se asocia con la trayectoria cuya posición prevista está más cerca. Se sigue el punto del borde más próximo al suelo.
3. **Cruzar.** Se ajusta una recta a partir de hasta 6 fotogramas para calcular el instante del cruce con precisión de una fracción de fotograma, según el reloj del video.
4. **Calcular.** `km/h = distancia ÷ tiempo × 3,6`. El margen refleja el peor caso al considerar el error de la distancia y el del borde del carro.
5. **Descartar.** En perspectiva, un carro que avanza a velocidad constante describe la curva `(a·t + b) ÷ (c·t + 1)`. Una trayectoria que se aparta de la curva puede corresponder a dos carros juntos, uno oculto o un frenado fuerte. En ese caso, se descarta la medición.

### Qué se midió (16/12/2026)

`python -m velocidade.provar` genera calles simuladas en 3D al azar y compara las mediciones con la velocidad real. El resultado está en
[`exemplos/prova.json`](exemplos/prova.json):

| Medida | Resultado |
|---|---|
| Carros que pasaron en 6 calles | 58 |
| Medidos | 48 |
| Dentro del margen | 48 de 48 |
| Error promedio y error máximo | 0,25 y 0,64 km/h (margen promedio de 1,93) |
| Descartados / sin seguimiento | 3 / 7 |

Cambiar 30 m por 15 m en el mismo video hace que la velocidad de un carro pase de 83,5 a 41,8 km/h (`exemplos/simulacao.distancia-errada.json`).

La simulación tiene condiciones más favorables que una calle real, con una distancia exacta, una cámara fija y luz de día. En tu calle el error puede ser mayor.

**Video real.** En `car-detection.mp4`, de [intel-iot-devkit/sample-videos](https://github.com/intel-iot-devkit/sample-videos)
(Intel, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)), se siguió a los 4 carros y se obtuvieron velocidades de entre 10 y 17 km/h. Es una **estimación** porque nadie midió la distancia en el lugar y supusimos una longitud de carro de 4,5 m ± 0,5 m. Recortamos el fragmento de `guia/assets/demo-real.mp4` y le agregamos nuestras marcaciones.

```bash
curl -LO https://github.com/intel-iot-devkit/sample-videos/raw/master/car-detection.mp4
python -m velocidade.medir car-detection.mp4 --calibracao exemplos/real.calibracao.json --saida saida/real
```

### Contar vehículos (línea, sentido, tamaño e informe)

```bash
python -m velocidade.contar exemplos/simulacao.mp4 --calibracao exemplos/simulacao.calibracao.json --saida saida/contagem
# 10 passagens: ida 5, volta 5; pequeno 9, grande 0, sem medida 1
```

La demostración con autobuses (la imagen de la guía) usa una calle simulada con 9 vehículos, 2 de ellos autobuses de 11 m, y un intervalo de 5 s. Se contaron 8 vehículos, se detectó correctamente el sentido de todos y los 2 autobuses quedaron marcados como `grande`. Se perdió el seguimiento del carro de 84 km/h.

El programa usa la misma calibración y cuenta los vehículos que cruzan la `linha_contagem`. Si ese campo no está definido, usa la línea intermedia entre A y B. Registra la hora, el sentido (`ida` corresponde al trayecto de A a B) y el tamaño de cada vehículo. También registra los km/h si el vehículo cruzó las dos líneas. Genera los siguientes archivos y carpetas.

- `eventos.csv` contiene una fila por cada paso. `contagem.csv` contiene el total por intervalo (`intervalo_s`, 60 s de manera predeterminada), sentido y tamaño.
- `recortes/` guarda una foto de hasta 160 px de cada paso con la placa difuminada y la borra después de `recortes_dias`.
- `relatorio.html` muestra los totales, un gráfico a lo largo del tiempo y las fotos, con filtros por sentido y tamaño. Se abre sin conexión a internet.

El tamaño se calcula a partir de la longitud aparente del recuadro, que se convierte a metros usando el propio movimiento del vehículo (metros por fotograma ÷ píxeles por fotograma). El recuadro también abarca la altura visible desde arriba, así que la medición supera la longitud real. En la calle simulada, un carro de 4,3 m da cerca de 8 m y un autobús de 11 m da cerca de 17 m. El umbral predeterminado es `porte_limite_m: 12`. Ajústalo según el informe de tu calle. Si el vehículo no cruza las dos líneas, se queda sin velocidad calculada y el tamaño figura como `sem medida`. Los nuevos campos de calibración son opcionales.
`linha_contagem`, `porte_limite_m`, `intervalo_s`, `recortes_dias` e `inicio` (hora de inicio de la grabación, para la columna de hora).

### Detector opcional (desactivado)

`velocidade/detector_yolo.py` acepta un archivo de pesos de detección para usar con lluvia, de noche, en tráfico denso o para distinguir entre carros, motos, camiones y autobuses (`--yolo peso.pt`). El detector no se probó aquí, no viene instalado y el proyecto no descarga ningún modelo. Revisa las licencias de `ultralytics` y de los pesos antes de usarlo.

### Pruebas

```bash
pip install pytest && python -m pytest -q      # 23 testes, cerca de 1 minuto
```

Las pruebas cubren la velocidad dentro del margen en ambos sentidos, la distancia incorrecta, la distancia estimada sin medir, los carros juntos, el cruce en una fracción de fotograma, el reloj del video, la calibración imposible, la línea de comandos y el funcionamiento con el detector opcional desactivado. La prueba de conteo usa una calle simulada con 2 carros y 2 autobuses, uno de cada tipo en cada sentido, y verifica el total, el sentido, el tamaño, el informe, el borrado del recorte y el difuminado de la placa.

## El proceso, de principio a fin

🧠 Lo haces tú · ⚙️ Lo hace el script · 🤖 Lo hace Claude Code o Codex.

1. 🧠 Graba la calle de día, con la cámara fija y sin usar cámara lenta.
2. 🧠 Mide con una cinta métrica, por la acera, la distancia entre dos puntos que aparecen en el video.
3. ⚙️ `python -m velocidade.calibrar rua.mp4` y 🧠 marca las líneas e indica la distancia y su margen de error.
4. ⚙️ `python -m velocidade.medir rua.mp4 --calibracao calibracao.json --saida saida`
5. ⚙️ Para contar vehículos, ejecuta `python -m velocidade.contar rua.mp4 --calibracao calibracao.json --saida saida` y 🧠 abre `relatorio.html`.
6. 🧠 Mira `anotado.mp4`. ¿Los recuadros siguen a los carros? Compara con un carro cuya velocidad conozcas.
7. 🧠 Lee la hoja de cálculo teniendo en cuenta el margen de error, guárdala y borra el video.
8. 🤖 Si cambió el código, ejecuta `python -m pytest -q` y `python -m velocidade.provar`, y actualiza las cifras del README y de la guía.

## Licencia

Código bajo la licencia [MIT](LICENSE). El video de Intel está bajo la licencia CC BY 4.0.