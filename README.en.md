# Velocidade na Rua

[![Velocidade na Rua: measure how fast cars travel on your street using video](guia/assets/banner-en.jpg)](https://inematds.github.io/velocidade-na-rua/guia/en/)

**🇧🇷 [Português](README.md) · 🇺🇸 [English](README.en.md) · 🇪🇸 [Español](README.es.md)**

## What it is

Velocidade na Rua is a free program that shows how fast each car was traveling, in km/h, in a video recorded with a stationary camera. It’s for people who live on a street where cars speed and want a number they can show. Record with your phone held still and use a tape measure to find the distance between two points on the ground. The program times each car between those points and produces an annotated video, a spreadsheet, and a chart, with a margin of error for each measurement. It also counts vehicles crossing a line by direction and size, saves a small snapshot of each crossing with the license plate blurred, and generates a report that opens in your browser. It isn’t an official speed radar and can’t be used to issue fines.

## 📖 User guide

Complete guide in plain language: **https://inematds.github.io/velocidade-na-rua/guia/en/**

Build it from scratch: [PLAYBOOK.en.md](PLAYBOOK.en.md)

Videos: [Measure speeds on your street](https://www.youtube.com/watch?v=1otUoY3iDqI) · [84 or 42 km/h?](https://www.youtube.com/watch?v=7yzHXX-5awU)

## Get started without coding

Open Claude Code or Codex in one of your folders and paste:

```text
Read the repository at https://github.com/inematds/velocidade-na-rua (start with the README). Explain in plain language what it measures, how it does it, and what it can’t guarantee. Don’t install anything until I say yes. Once I say yes, download the project into one of my folders, install its requirements, run the tests, generate the simulated street, and show me the video with the measured speeds alongside the true speeds. If I ask, also count how many vehicles pass in each direction and what size they are, and open the report. Then help me with my own video, one step at a time. Check that the camera is stationary, tell me which two points on the ground to mark, ask me for the distance I measured with a tape measure and how far off that measurement might be, and only then measure the speeds. If I haven’t measured the distance, don’t guess. Tell me that the result is only an estimate. At the end, explain which cars were above the limit, which were within it, and which were uncertain, and what I can and can’t conclude from that.
```

## What it doesn’t do

- **It isn’t a certified speed radar and can’t be used to issue fines** or as official evidence. Use the number to request an official measurement.
- **It deliberately avoids reading license plates or identifying people.** The small snapshot of each crossing has its lower portion, where the plate appears, blurred. It stays on your computer and is automatically deleted after `recortes_dias` days (7 by default).
- **It doesn’t distinguish cars, motorcycles, trucks, or buses.** It only sorts vehicles into small and large based on apparent length. Classifying vehicles by type requires the optional YOLO detector, which isn’t installed or approved for this project.
- **It can’t detect an incorrect distance.** Entering half the distance gives half the speed without any warning.
- It misses some vehicles. Darkness, rain, cars that blend into the road, stopped traffic, and vehicles hidden from view can interfere.
- The margin covers error in your distance measurement and uncertainty in the position of the car’s edge. It doesn’t account for camera movement or slow-motion footage.

**Privacy (LGPD).** License plates and faces can identify people and are personal data. Aim the camera at the road, keep the spreadsheet, delete the video, and avoid publishing images with readable plates. This is a general precaution and does not constitute legal advice.

## How much it costs

The guide and the kit are free, and there is no per-use charge for measuring cars. You need a phone, a stable mount, a tape measure, and a computer. You only pay for a Claude Code or Codex subscription if you want the AI's help; check the price on the official website.

- **🧠 AI:** Explains the project, installs it with your approval, and helps you measure and read the results. This uses up your plan's limit. It's optional.
- **⚙️ Software, no AI:** Opens the page where you mark the lines, measures the speed, counts the vehicles, and puts together the video, spreadsheet, chart, and report. It runs on your computer and uses no AI.

## What’s in the kit

This kit helps you estimate the speed of the cars on your street, with the margin of error, from a video shot with a still camera and a measurement taken on the ground. Here’s what you get:

**What the program does**

- **[Page for marking the lines](velocidade/calibrar.py)**: opens a frame from your video so you can click the two lines and enter the distance and the measurement error.
- **[Speed meter](velocidade/medir.py)**: calculates the km/h of the cars it can track between the lines and produces an annotated video, a spreadsheet, and a chart, with the margin of error.
- **[Vehicle counter](velocidade/contar.py)**: counts the vehicles that cross a line, by direction and size, and builds a report with small photos, blurred at the bottom.
- **[Simulated street](velocidade/simular.py)**: creates a video of a drawn street, with ten cars of known speed, so you can test the speed meter before filming.
- **[Accuracy test](velocidade/provar.py)**: generates random simulated streets, measures the cars, and compares each result with the actual speed.

**What comes with it**

- **[Step-by-step build guide](PLAYBOOK.en.md)**: teaches you to build the program from scratch, with prompts (ready-made requests for your AI) and checks along the way.
- **[Calibration examples](exemplos)**: shows ready-made files with lines and distance: the simulated street, a real video with an estimated distance, and a distance that is wrong on purpose.
- **[Test results](exemplos/prova.json)**: provides the numbers already measured on six simulated streets: 48 of 58 cars measured, all within the margin of error.
- **[Automated tests](tests/test_medir.py)**: check that the calculation, the margin of error, the count, and the photo blurring are still correct after a change to the program.
- **[Slot for an AI detector](velocidade/detector_yolo.py)**: lets you connect an AI vehicle detector, installed by you, to the speed meter; it is optional and was not tested here.

---

## Technical installation

### Prerequisites

- Python 3.10 or newer. Tested on Linux with Python 3.12 on 16/12/2026.
- `numpy` and `opencv-python-headless`. **No AI models are downloaded or used.** Cost: zero.

```bash
git clone https://github.com/inematds/velocidade-na-rua.git
cd velocidade-na-rua
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
```

### See it in action (simulated street with known speeds)

```bash
python -m velocidade.simular --saida exemplos
python -m velocidade.medir exemplos/simulacao.mp4 --calibracao exemplos/simulacao.calibracao.json --saida saida
cat exemplos/simulacao.gabarito.json      # as velocidades verdadeiras
```

### Measure speeds in your video

```bash
python -m velocidade.calibrar rua.mp4 --saida calibrar.html   # abra no navegador, marque as linhas, baixe calibracao.json
python -m velocidade.medir rua.mp4 --calibracao calibracao.json --saida saida
```

The command produces `saida/anotado.mp4`, `saida/velocidades.csv`, and `saida/grafico.png`. Fields in `calibracao.json`:

| Field | Meaning |
|---|---|
| `linha_a`, `linha_b` | two points each, with coordinates expressed as fractions of the frame (0 to 1) |
| `distancia_m` | distance between the lines in meters, measured on the ground |
| `erro_distancia_m` | how far off your measurement could be; required |
| `limite_kmh` | optional; enables the `acima`, `dentro`, and `incerto` results |
| `contato` | car edge to track: `baixo` (bottom, default), `cima` (top), `esquerda` (left), or `direita` (right) |
| `erro_pixel` | uncertainty in the position of the car’s edge, in pixels (default 2) |
| `area_min`, `limiar`, `sombra` | fine-tuning controls for minimum blob size, sensitivity, and shadow filtering |
| `origem_distancia` | free text displayed in the report |

For a side view of the street, use vertical lines and `"contato": "direita"` or `"esquerda"`.

### How it works internally

1. **Detect:** apply background subtraction (OpenCV MOG2) after compensating for the camera’s automatic exposure changes.
2. **Track:** match each blob to the nearest predicted track and follow the edge closest to the ground.
3. **Find crossings:** fit a straight line to up to 6 frames to calculate the crossing time to a fraction of a frame using the video’s timestamps.
4. **Calculate:** `km/h = distance ÷ time × 3.6`. The margin reflects the worst case given the uncertainty in distance and in the car’s edge position.
5. **Discard:** in perspective, a car moving steadily follows the curve `(a·t + b) ÷ (c·t + 1)`. If the track deviates from the curve, two cars may be close together, one may be hidden from view, or a car may be braking sharply. The program skips the speed reading.

### What was measured (16/12/2026)

`python -m velocidade.provar` randomly generates simulated streets in 3D and compares measured speeds with true speeds. The results are in [`exemplos/prova.json`](exemplos/prova.json):

| Measure | Result |
|---|---|
| Cars that passed, across 6 streets | 58 |
| Measured | 48 |
| Within the margin | 48 out of 48 |
| Mean error and largest error | 0.25 and 0.64 km/h (mean margin of 1.93) |
| Discarded / missed by tracking | 3 / 7 |

Changing 30 m to 15 m in the same video changes one car’s measured speed from 83.5 to 41.8 km/h (`exemplos/simulacao.distancia-errada.json`).

The simulation uses ideal conditions: exact distances, a stationary camera, and clear daylight. The error may be larger on your street.

**Real video.** In `car-detection.mp4` from [intel-iot-devkit/sample-videos](https://github.com/intel-iot-devkit/sample-videos)
(Intel, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)), the program tracked all 4 cars at speeds between 10 and 17 km/h. These are **estimates**. The distance wasn’t measured on location, so we assumed a car length of 4.5 m ± 0.5 m. We trimmed the clip in `guia/assets/demo-real.mp4` and added our annotations.

```bash
curl -LO https://github.com/intel-iot-devkit/sample-videos/raw/master/car-detection.mp4
python -m velocidade.medir car-detection.mp4 --calibracao exemplos/real.calibracao.json --saida saida/real
```

### Count vehicles (line, direction, size, and report)

```bash
python -m velocidade.contar exemplos/simulacao.mp4 --calibracao exemplos/simulacao.calibracao.json --saida saida/contagem
# 10 passagens: ida 5, volta 5; pequeno 9, grande 0, sem medida 1
```

Bus demo (shown in the guide): a simulated street with 9 vehicles, including 2 buses that are 11 m long, at 5 s intervals. The program counted 8 vehicles, got the direction right for each, and marked both buses as `grande`. It lost track of the car traveling at 84 km/h.

The program uses the same calibration and counts vehicles crossing `linha_contagem`. If that field is omitted, it uses the line halfway between A and B. For each crossing, it records the time, direction (`ida` means from A to B), size, and speed in km/h when the vehicle also crossed both lines. It generates:

- `eventos.csv`, with one row per crossing, and `contagem.csv`, with totals by interval (`intervalo_s`, 60 s by default), direction, and size.
- `recortes/`, with a snapshot of up to 160 px for each crossing. Plates are blurred and snapshots are deleted after `recortes_dias` days.
- `relatorio.html`, with totals, a chart over time, and snapshots, with filters for direction and size. It opens offline.

The program estimates size from the apparent length of the bounding box, converting it to meters using the vehicle’s own motion (meters per frame ÷ pixels per frame). The box includes the vehicle’s height as seen from above, so the estimate exceeds its true length. On the simulated street, a 4.3 m car measures about 8 m, and an 11 m bus measures about 17 m. The default cutoff is `porte_limite_m: 12`. Use the report for your street to adjust it. If the vehicle doesn’t cross both lines, the program has no speed reading and leaves the size as `sem medida`. The new calibration fields are all optional: `linha_contagem`, `porte_limite_m`, `intervalo_s`, `recortes_dias`, and `inicio` (the recording start time, used for the time column).

### Optional detector (disabled)

`velocidade/detector_yolo.py` accepts detector weights for use in rain, at night, in heavy traffic, or to distinguish cars, motorcycles, trucks, and buses (`--yolo peso.pt`). It hasn’t been tested here and isn’t installed by default. The project doesn’t download any models. Check the licenses for `ultralytics` and the weights before use.

### Tests

```bash
pip install pytest && python -m pytest -q      # 23 testes, cerca de 1 minuto
```

The tests cover speeds within the margin in both directions, incorrect distances, guessed distances, cars close together, crossings at fractions of a frame, video timestamps, invalid calibration, the command line, operation with the optional detector disabled, and vehicle counting. The counting test uses a simulated street with 2 cars and 2 buses, one of each in each direction, and checks the total, direction, size, report, snapshot deletion, and plate blurring.

## The process from start to finish

Who does each step: 🧠 you · ⚙️ script · 🤖 Claude Code/Codex.

1. 🧠 Record the street in daylight with the camera stationary and slow motion off.
2. 🧠 From the sidewalk, use a tape measure to find the distance between two points visible in the video.
3. ⚙️ Run `python -m velocidade.calibrar rua.mp4`, then 🧠 mark the lines and enter the distance and how far off it could be.
4. ⚙️ `python -m velocidade.medir rua.mp4 --calibracao calibracao.json --saida saida`
5. ⚙️ For vehicle counts, run `python -m velocidade.contar rua.mp4 --calibracao calibracao.json --saida saida`, then 🧠 open `relatorio.html`.
6. 🧠 Watch `anotado.mp4` and check whether the boxes follow the cars. Compare the reading for a car traveling at a known speed.
7. 🧠 Read the spreadsheet with the margin of error in mind, save it, and delete the video.
8. 🤖 If the code changes, run `python -m pytest -q` and `python -m velocidade.provar`, then update the numbers in the README and the guide.

## License

The code is licensed under [MIT](LICENSE). The Intel video is licensed under CC BY 4.0.