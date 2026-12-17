# PLAYBOOK: Velocidade na Rua, de la carpeta vacía al medidor validado

Guía (qué es y para quién): https://inematds.github.io/velocidade-na-rua/guia/es/ · Proyecto listo: https://github.com/inematds/velocidade-na-rua

## 1. Qué vas a construir

Un programa que lee un video grabado con una cámara fija y calcula la velocidad de cada auto con su margen de error, y una calle simulada para comprobar la precisión del medidor.

```text
video ──> qué se movió (fondo) ──> trayectoria de cada auto ──> ¿cruzó A? ¿cruzó B? (fracción de fotograma)
calibración (líneas + metros + error) ───────────────────────────────┐
                                      tiempo en el reloj del video ──> km/h ± margen ──> video · CSV · gráfica
                                      trayectoria anómala ──> descartada
                                      cruzó la línea de conteo ──> evento (hora, sentido, tamaño, foto difuminada) ──> informe
calle simulada con velocidad conocida ──> misma medición ──> comparación con los valores de referencia
```

## 2. Antes de empezar

- Python 3.10 o posterior, `numpy` y `opencv-python-headless`. Probado en Linux con Python 3.12 el 16/12/2026.
- Costo: cero. Sin modelos de IA ni conexión a internet durante la medición.

## 3. El árbol final

```text
velocidade-na-rua/
├── velocidade/
│   ├── medir.py          # detectar, seguir, calcular cruces, calcular velocidades y anotar desde la línea de comandos
│   ├── contar.py         # línea de conteo, sentido, tamaño, eventos, recortes, relatorio.html
│   ├── calibrar.py       # página para marcar las líneas con el mouse
│   ├── simular.py        # calle en 3D con valores de referencia
│   ├── provar.py         # genera calles al azar y compara con los valores de referencia
│   └── detector_yolo.py  # detector opcional, desactivado
├── tests/test_medir.py   # 23 pruebas
├── exemplos/             # calibraciones, valores de referencia y resultado de la validación
└── requirements.txt
```

## 4. Pasos

Quién se encarga: 🧠 tú · ⚙️ script · 🤖 Claude Code/Codex.

### Paso 1: preparar la carpeta (⚙️)

```bash
mkdir -p ~/projetos/velocidade-na-rua && cd ~/projetos/velocidade-na-rua
mkdir -p velocidade tests exemplos && touch velocidade/__init__.py conftest.py
printf 'numpy>=1.26\nopencv-python-headless>=4.8\n' > requirements.txt
python3 -m venv .venv && . .venv/bin/activate && pip install -r requirements.txt pytest
```

Verificación: `python -c "import cv2, numpy; print('ok')"` → `ok`.

### Paso 2: simular la calle antes de construir el medidor (🤖)

Empieza por la prueba. Para comprobar la precisión del medidor, necesitas conocer de antemano la velocidad de cada auto.

```text
Crea velocidade/simular.py: una calle en 3D vista desde una cámara con altura, inclinación y perspectiva, dibujada solo con OpenCV y numpy. Representa los autos como cajas cuyo color, carril, sentido y velocidad en km/h pueda definir. Guarda el video, la calibración correcta (dos líneas sobre la calle, proyectadas en la imagen con coordenadas expresadas como fracciones del fotograma, y la distancia en metros) y, en otro archivo, los valores de referencia. El medidor nunca lee los valores de referencia.
```

Archivo listo: [`velocidade/simular.py`](velocidade/simular.py).
Verificación: `python -m velocidade.simular --saida exemplos` → `simulação em exemplos/`.

### Paso 3: el medidor (🤖)

```text
Crea velocidade/medir.py para una cámara fija, con OpenCV y sin modelos de IA. Detecta los vehículos por sustracción de fondo (MOG2), ignorando las sombras. Sigue cada región detectada asociándola con la predicción más cercana y usa el último píxel del borde inferior como punto de contacto con el suelo. Calcula el instante en que la trayectoria cruza cada línea con precisión de una fracción de fotograma, ajustando una recta a lo largo de varios fotogramas. Usa el reloj del video, porque los celulares graban con intervalos variables. km/h = metros / segundos * 3,6. Exige que la calibración incluya el error de la distancia y devuelve el menor y el mayor valor posibles. Devuelve "acima" solo cuando todo el intervalo esté por encima del límite. Si la trayectoria no se ajusta a la curva (a·t+b)/(c·t+1), descártala y suma uno al total de descartes. Genera un video con anotaciones, un CSV y una gráfica.
```

Archivo listo: [`velocidade/medir.py`](velocidade/medir.py). El fragmento que clasifica la medición:

```python
def situacao(r, limite):
    if limite is None:
        return "medido"
    if r["kmh_min"] > limite:
        return "acima"
    return "dentro" if r["kmh_max"] <= limite else "incerto"
```

Verificación: `python -m velocidade.medir exemplos/simulacao.mp4 --calibracao exemplos/simulacao.calibracao.json --saida saida`
→ `10 seguidos, 9 medidos`. Compara con `exemplos/simulacao.gabarito.json`.

### Paso 4: marcar las líneas con el mouse (🤖)

```text
Crea velocidade/calibrar.py: extrae un fotograma del video y genera una sola página HTML que funcione sin internet. En ella puedo hacer clic en los extremos de las líneas A y B, ingresar la distancia, el error de mi medición y el límite, y descargar calibracao.json. Permite la descarga solo cuando se hayan ingresado la distancia y el error.
```

Archivo listo: [`velocidade/calibrar.py`](velocidade/calibrar.py).
Verificación: `python -m velocidade.calibrar exemplos/simulacao.mp4 --segundo 5` → `abra calibrar.html no navegador…`.

### Paso 5: pruebas y validación (🤖 y ⚙️)

```text
Crea tests/test_medir.py. Incluye estos casos: tres autos simulados quedan dentro del margen; usar la mitad de la distancia da la mitad de la velocidad y el resultado queda fuera del margen; un auto que alcanza a otro no puede producir una medición fuera del margen; se rechaza una calibración sin erro_distancia_m. Crea velocidade/provar.py: genera varias calles al azar con una semilla fija, mide y registra cuántos autos quedaron dentro del margen, el error promedio y el error máximo.
```

Verificación: `python -m pytest -q` → `18 passed`. `python -m velocidade.provar` → `"medidos"` igual a `"dentro_da_margem"`.

### Paso 5b: contar y registrar (🤖)

Instrucción para Claude Code o Codex:

```text
Crea velocidade/contar.py y usa medir() con un callback por fotograma. Cuando una trayectoria cruce la línea de conteo (o la línea
intermedia entre A y B), registra el fotograma, el sentido (ida = de A a B, según el lado de la línea A en que la trayectoria empezó
y terminó), la altura de la caja y un recorte de hasta 160 px con la mitad inferior difuminada. Al final, combina estos datos con las
velocidades medidas: longitud aparente = altura de la caja × (m por fotograma ÷ px por fotograma); si supera porte_limite_m,
clasifica el vehículo como "grande". Guarda eventos.csv, contagem.csv con el conteo por intervalo y un relatorio.html que funcione
sin internet y permita filtrar por sentido y tamaño. Borra los recortes con más de recortes_dias días de antigüedad. Haz la prueba
en una calle simulada con 2 autos y 2 autobuses, uno de cada tipo en cada sentido.
```

Al preparar la prueba, ten en cuenta que un vehículo del color del asfalto se confunde con el fondo y que dos vehículos que pasan juntos se detectan como una sola mancha. Usa colores claros y deja tiempo entre la entrada de un vehículo y la del siguiente.

### Paso 6: tu calle (🧠)

Graba con la cámara fija, mide la distancia con una cinta métrica a lo largo de la acera, calibra el medidor y mide las velocidades. Pídele a alguien que pase a una velocidad constante y permitida, con el GPS encendido, y compara las mediciones antes de confiar en los demás resultados.

## 5. Programación

El programa se ejecuta cuando lo llamas. Para comparar horarios, graba un video por horario y usa una carpeta de salida para cada uno.

## 6. Si algo falla

| Síntoma | Causa | Qué hacer |
|---|---|---|
| Velocidades absurdas para todos los autos | distancia incorrecta o grabación en cámara lenta | vuelve a medir y graba a velocidad normal |
| No se mide ningún auto | las líneas quedan fuera de la trayectoria de los autos o la cámara se mueve | repite la calibración y fija la cámara sobre un soporte |
| La caja es mucho más grande que el auto | la cámara ajusta el brillo automáticamente o la detección incluyó la sombra | aumenta `limiar` (120 en el video real del proyecto) y reduce `sombra` a 0,3 |
| Se descartan muchas trayectorias | tráfico denso y autos que se tapan entre sí | graba desde un punto más alto |

Los errores que surgieron durante el desarrollo están en [`FALHAS.md`](FALHAS.md).

## 7. Próximos pasos

Distinguir entre autos, motos, camiones y autobuses (solo con el detector YOLO, tras obtener la aprobación y verificar la licencia), medir en una calle vista de lado (`contato`), usar otro detector (`--yolo`, previa verificación de la licencia) o medir bicicletas con un valor menor de `area_min`.