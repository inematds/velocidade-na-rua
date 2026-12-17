# PLAYBOOK: Velocidade na Rua, from an empty folder to a proven speed meter

Guide (what it is and who it’s for): https://inematds.github.io/velocidade-na-rua/guia/en/ · Finished project: https://github.com/inematds/velocidade-na-rua

## 1. What you’ll build

A program that reads video from a stationary camera and reports each car’s speed with a margin of error, plus a simulated street to
verify the measurements.

```text
video ──> what moved (background subtraction) ──> each car’s track ──> crossed A? crossed B? (fraction of a frame)
calibration (lines + meters + error) ───────────────────────────────┐
                                      video timestamp ────────────> km/h ± margin ──> video · CSV · chart
                                      irregular track ──> discarded
                                      crossed the counting line ──> event (time, direction, size, blurred photo) ──> report
simulated street with known speeds ──> same measurement ──> compare with ground truth
```

## 2. Before you start

- Python 3.10 or later, `numpy`, and `opencv-python-headless`. Tested on Linux with Python 3.12 on December 16, 2026.
- Cost is zero. Measurement runs offline and requires no AI model.

## 3. The final directory tree

```text
velocidade-na-rua/
├── velocidade/
│   ├── medir.py          # detect, track, find crossings, calculate, annotate; command line
│   ├── contar.py         # counting line, direction, size, events, crops, relatorio.html
│   ├── calibrar.py       # page for marking lines with the mouse
│   ├── simular.py        # 3D street with ground truth
│   ├── provar.py         # generates random streets and compares with ground truth
│   └── detector_yolo.py  # optional detector, disabled
├── tests/test_medir.py   # 23 tests
├── exemplos/             # calibrations, ground truth, and validation results
└── requirements.txt
```

## 4. Steps

🧠 You · ⚙️ Script · 🤖 Claude Code/Codex

### Step 1: Set up the folder (⚙️)

```bash
mkdir -p ~/projetos/velocidade-na-rua && cd ~/projetos/velocidade-na-rua
mkdir -p velocidade tests exemplos && touch velocidade/__init__.py conftest.py
printf 'numpy>=1.26\nopencv-python-headless>=4.8\n' > requirements.txt
python3 -m venv .venv && . .venv/bin/activate && pip install -r requirements.txt pytest
```

Check that `python -c "import cv2, numpy; print('ok')"` returns `ok`.

### Step 2: Build the simulated street first (🤖)

Start with the validation setup. Known speeds give you a baseline for checking the meter’s accuracy.

```text
Create velocidade/simular.py. Draw a 3D street viewed from a camera with a specified height, tilt, and perspective using only OpenCV and numpy. Represent cars as boxes whose color, lane, direction, and speed in km/h I can set. Save the video and the correct calibration (two lines on the street projected into the image with coordinates expressed as fractions of the frame, plus the distance between the lines in meters). Save the ground truth in a separate file. The meter must never read the ground truth.
```

Completed file [`velocidade/simular.py`](velocidade/simular.py).  
Check that `python -m velocidade.simular --saida exemplos` returns `simulação em exemplos/`.

### Step 3: Build the speed meter (🤖)

```text
Create velocidade/medir.py for a stationary camera using OpenCV without an AI model. Detect moving objects with background subtraction (MOG2), ignoring shadows. Track each blob by matching it to the nearest predicted position, using the lowest pixel on its bottom edge as the point of contact with the ground. Fit a straight line to the track over a few frames to estimate when it crosses each line to a fraction of a frame. Use the video timestamps because phones record at variable frame intervals. km/h = meters / seconds * 3.6. Require the distance measurement error in the calibration and return the lowest and highest possible speeds. Report "acima" only when the entire range exceeds the limit. If the track does not fit the curve (a·t+b)/(c·t+1), discard it and add it to the discard count. Output an annotated video, a CSV, and a chart.
```

Completed file [`velocidade/medir.py`](velocidade/medir.py). The function below assigns the status.

```python
def situacao(r, limite):
    if limite is None:
        return "medido"
    if r["kmh_min"] > limite:
        return "acima"
    return "dentro" if r["kmh_max"] <= limite else "incerto"
```

Check that `python -m velocidade.medir exemplos/simulacao.mp4 --calibracao exemplos/simulacao.calibracao.json --saida saida`
returns `10 seguidos, 9 medidos`. Compare with `exemplos/simulacao.gabarito.json`.

### Step 4: Mark the lines with the mouse (🤖)

```text
Create velocidade/calibrar.py. Extract one frame from the video and generate a standalone HTML page that works offline. Let me click the endpoints of lines A and B, enter the distance, my measurement error, and the speed limit, and download calibracao.json. Disable the download until both the distance and its measurement error are entered.
```

Completed file [`velocidade/calibrar.py`](velocidade/calibrar.py).  
Check that `python -m velocidade.calibrar exemplos/simulacao.mp4 --segundo 5` returns `abra calibrar.html no navegador…`.

### Step 5: Test and verify (🤖 and ⚙️)

```text
Create tests/test_medir.py. Verify that three simulated cars are measured within the margin, that halving the distance halves the measured speed and puts it outside the margin, that one car catching up to another cannot produce a reading outside the margin, and that calibration without erro_distancia_m is rejected. Create velocidade/provar.py. Generate several random streets with a fixed seed, measure the speeds, and record how many cars were within the margin, the mean error, and the largest error.
```

Check that `python -m pytest -q` returns `18 passed` and that `python -m velocidade.provar` reports equal values for `"medidos"` and `"dentro_da_margem"`.

### Step 5b: Count and record (🤖)

Prompt for Claude Code or Codex:

```text
Create velocidade/contar.py using medir() with a per-frame callback. When a track crosses the counting line (or the line halfway
between A and B), record the frame number, the direction (ida = from A to B, based on which side of line A the track started
and ended on), the bounding box height, and a crop of up to 160 px with its lower half blurred. At the end, match the events
to the measured speeds. Apparent length = bounding box height × (m per frame ÷ px per frame). Classify vehicles above
porte_limite_m as "grande". Write eventos.csv, contagem.csv with counts per interval, and an offline relatorio.html with
filters for direction and size. Delete crops older than recortes_dias days. Test on a simulated street with 2 cars and 2 buses,
one of each in both directions.
```

When setting up the test, a vehicle the color of the asphalt blends into the background, and two vehicles passing together can
merge into a single blob. Use light colors and stagger the vehicles’ entry times.

### Step 6: Measure on your street (🧠)

Record with the camera stationary, use a tape measure along the sidewalk to measure the distance, calibrate, and run the meter.
Ask someone to drive past at a steady, legal speed with GPS on, then compare the readings before relying on the other measurements.

## 5. Scheduling

The program runs on demand. To compare times of day, record a video for each time slot and use a separate output folder for each one.

## 6. Troubleshooting

| Symptom | Cause | What to do |
|---|---|---|
| Implausible speeds for every car | Incorrect distance or slow-motion recording | Measure the distance again and record at normal speed |
| No cars measured | The lines miss the cars’ path, or the camera moves | Recalibrate and stabilize the camera |
| Bounding box much larger than the car | The camera adjusts brightness automatically, or the detector picks up shadows | Raise `limiar` (120 in the project’s real-world video) and lower `sombra` to 0.3 |
| Many discarded tracks | Heavy traffic or vehicles blocking one another from view | Record from a higher vantage point |

The issues encountered during development are documented in [`FALHAS.md`](FALHAS.md).

## 7. Next steps

Distinguish cars, motorcycles, trucks, and buses (using the YOLO detector once it’s approved and its license has been checked), handle a side view of the street (`contato`), try another detector (`--yolo`, after checking its license), or measure bicycles with a lower `area_min`.