# Velocidade na Rua

[![Velocidade na Rua: measure how fast cars travel on your street using a video](guia/assets/banner-en.jpg)](https://inematds.github.io/velocidade-na-rua/guia/en/)

**🇧🇷 [Português](README.md) · 🇺🇸 [English](README.en.md) · 🇪🇸 [Español](README.es.md)**

## What it is

Velocidade na Rua is a free program that measures how fast each car was traveling in a video recorded with a stationary camera. It’s for people who live on a street where drivers speed and want a number they can share. Keep your phone still while filming and use a tape measure to find the distance between two points on the ground. The program times each car between those points and gives you an annotated video, a spreadsheet, and a chart, with a margin of error for every measured speed. It also counts vehicles crossing a line by direction and size (small or large), saves a small photo of each crossing with the license plate blurred, and creates a report that opens in your browser. It has no official speed enforcement certification and cannot be used to issue tickets.

## 📖 User guide

Full guide in plain language **https://inematds.github.io/velocidade-na-rua/guia/en/**

Build it from scratch with [PLAYBOOK.en.md](PLAYBOOK.en.md).

## Get started without coding

Open Claude Code or Codex in a folder of your choice and paste the following.

```text
Read the repository at https://github.com/inematds/velocidade-na-rua (start with the README). Explain in plain language what it measures, how it does it, and what it cannot guarantee. Wait for me to say yes before installing anything. Once I say yes, download the project into a folder of my choice, install its dependencies, run the tests, generate the simulated street, and show me the video with the measured speeds alongside the actual speeds. Then help me with my own video, one step at a time. Check that the camera is stationary, tell me which two points on the ground to mark, ask me what distance I measured with a tape measure and how far off that measurement could be, and only then measure the speeds. If I haven’t measured the distance, don’t guess. Tell me that the result is only an estimate. Finally, explain which cars were over the limit, which were within it, and which were uncertain, and tell me what I can and cannot conclude from the results.
```

## What it can't do

- **It has no official speed enforcement certification and cannot be used to issue tickets or serve as official evidence.** Use the results to request an official speed measurement.
- **The program deliberately avoids reading license plates or identifying people.** Each crossing produces a small photo with the bottom section, where the plate appears, blurred. The photo stays on your computer and is automatically deleted after `recortes_dias` (7 by default).
- **It groups vehicles by apparent length into small and large.** Distinguishing cars, motorcycles, trucks, and buses requires the optional YOLO detector, which comes uninstalled and has yet to be approved for this project.
- **An incorrect distance goes undetected.** Entering half the distance gives half the speed without a warning.
- Some vehicles go unmeasured. Nighttime, rain, cars that blend into the asphalt, stopped traffic, and vehicles hidden from view can interfere.
- The margin accounts for errors in your distance measurement and in locating the car’s edge. Camera movement and slow-motion footage fall outside that margin.

**Privacy (LGPD).** License plates and faces can identify people and are personal data. Aim the camera at the road, keep the spreadsheet, delete the video, and avoid publishing images with readable plates. These are general privacy precautions. Consult a qualified professional for legal advice.

---

## Technical installation

### Prerequisites

- Python 3.10 or later. Tested on Linux with Python 3.12 on 16/12/2026.
- `numpy` and `opencv-python-headless`. **The program runs without downloading or using any AI models.** Cost is zero.

```bash
git clone https://github.com/inematds/velocidade-na-rua.git
cd velocidade-na-rua
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
```

### See it in action on a simulated street with known speeds

```bash
python -m velocidade.simular --saida exemplos
python -m velocidade.medir exemplos/simulacao.mp4 --calibracao exemplos/simulacao.calibracao.json --saida saida
cat exemplos/simulacao.gabarito.json      # as velocidades verdadeiras
```

### Measure speeds in your own video

```bash
python -m velocidade.calibrar rua.mp4 --saida calibrar.html   # abra no navegador, marque as linhas, baixe calibracao.json
python -m velocidade.medir rua.mp4 --calibracao calibracao.json --saida saida
```

The program produces `saida/anotado.mp4`, `saida/velocidades.csv`, and `saida/grafico.png`. The fields in `calibracao.json` are listed below.

| Field | Meaning |
|---|---|
| `linha_a`, `linha_b` | two points per line, with coordinates expressed as fractions of the frame (0 to 1) |
| `distancia_m` | distance between the lines in meters, measured on the ground |
| `erro_distancia_m` | how far off your distance measurement could be (required) |
| `limite_kmh` | optional speed limit that enables the `acima`, `dentro`, and `incerto` results |
| `contato` | car edge to track, either `baixo` (bottom, default), `cima` (top), `esquerda` (left), or `direita` (right) |
| `erro_pixel` | uncertainty in the location of the car’s edge, in pixels (default 2) |
| `area_min`, `limiar`, `sombra` | fine-tuning settings for minimum blob size, sensitivity, and shadow filtering |
| `origem_distancia` | free text that appears in the report |

For a side view of the street, use vertical lines and set `"contato": "direita"` or `"esquerda"`.

### How it works

1. **Detect** vehicles with background subtraction (OpenCV MOG2) after correcting for the camera’s automatic exposure.
2. **Track** each blob by matching it to the nearest predicted track. The point being tracked lies on the edge closest to the ground.
3. **Find crossings** by fitting a straight line over up to 6 frames. This gives the crossing time to a fraction of a frame on the video’s clock.
4. **Calculate** speed with `km/h = distance ÷ time × 3.6`. The margin uses the worst case given the errors in distance and in the location of the car’s edge.
5. **Discard** tracks that deviate from the curve `(a·t + b) ÷ (c·t + 1)`, which describes a car moving steadily in perspective. A deviation indicates two cars traveling together, a car hidden from view, or hard braking. The program skips the speed measurement for that track.

### Measurement results (16/12/2026)

`python -m velocidade.provar` generates random 3D street simulations and compares the measurements with the actual speeds. The results are in
[`exemplos/prova.json`](exemplos/prova.json).

| Measure | Result |
|---|---|
| Cars that passed through, across 6 streets | 58 |
| Cars measured | 48 |
| Within the margin of error | 48 out of 48 |
| Mean and maximum error | 0.25 and 0.64 km/h (average margin of 1.93) |
| Discarded / untracked | 3 / 7 |

Changing 30 m to 15 m in the same video changes one car’s measured speed from 83.5 to 41.8 km/h (`exemplos/simulacao.distancia-errada.json`).

The simulation uses an exact distance, a stationary camera, and clear daylight. The error on your street may be larger.

**Real video.** The program tracked all 4 cars in `car-detection.mp4`, from [intel-iot-devkit/sample-videos](https://github.com/intel-iot-devkit/sample-videos)
(Intel, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)), at speeds between 10 and 17 km/h. These are **estimates** based on an assumed car length (4.5 m ± 0.5 m), since the distance was never measured on site. We trimmed the clip in
`guia/assets/demo-real.mp4` and added our annotations.

```bash
curl -LO https://github.com/intel-iot-devkit/sample-videos/raw/master/car-detection.mp4
python -m velocidade.medir car-detection.mp4 --calibracao exemplos/real.calibracao.json --saida saida/real
```

### Count vehicles by line, direction, and size, and generate a report

```bash
python -m velocidade.contar exemplos/simulacao.mp4 --calibracao exemplos/simulacao.calibracao.json --saida saida/contagem
# 10 passagens: ida 5, volta 5; pequeno 9, grande 0, sem medida 1
```

The program uses the same calibration and counts vehicles that cross `linha_contagem`, which defaults to the line midway between A and B. It records the time, direction (`ida` means A to B), and size for each crossing. It also records the speed in km/h if the vehicle crossed both lines. It produces the following files and folders.

- `eventos.csv` has one row per crossing. `contagem.csv` has totals by interval (`intervalo_s`, 60 s by default), direction, and size.
- `recortes/` contains a photo of up to 160 px for each crossing, with the license plate blurred. Each photo is deleted after `recortes_dias`.
- `relatorio.html` shows totals, a chart over time, and the photos, with filters for direction and size. It opens without an internet connection.

The size estimate uses the apparent length of the bounding box. The program converts pixels to meters using the vehicle’s own motion (meters per frame ÷ pixels per frame). The box includes the vehicle’s height as seen from above, so the estimate exceeds its actual length. On the simulated street, a 4.3 m car measures about 8 m and an 11 m bus measures about 17 m. The default cutoff is `porte_limite_m: 12`. Use the report from your street to adjust it. When a vehicle crosses only one line, there is no speed measurement and the size is recorded as `sem medida`. The new calibration fields are all optional and include `linha_contagem`, `porte_limite_m`, `intervalo_s`, `recortes_dias`, and `inicio` (recording start time, used for the time column).

### Optional detector (disabled)

`velocidade/detector_yolo.py` accepts detection weights for rain, nighttime, or heavy traffic, or to distinguish cars, motorcycles, trucks, and buses (`--yolo peso.pt`). The detector is untested in this project and comes uninstalled. The project requires you to supply the model. Check the licenses for `ultralytics` and the weights before use.

### Tests

```bash
pip install pytest && python -m pytest -q      # 23 testes, cerca de 1 minuto
```

The tests cover speeds within the margin of error in both directions, incorrect and guessed distances, cars traveling close together, subframe crossing times, the video clock, invalid calibration, the command line, and operation with the optional detector disabled. The counting tests use a simulated street with 2 cars and 2 buses, one of each in each direction. They check totals, direction, size, the report, photo deletion, and license plate blurring.

## The process from start to finish

🧠 You · ⚙️ Script · 🤖 Claude Code/Codex.

1. 🧠 Record the street in daylight with a stationary camera and slow motion turned off.
2. 🧠 From the sidewalk, use a tape measure to measure the distance between two points visible in the video.
3. ⚙️ Run `python -m velocidade.calibrar rua.mp4`, then 🧠 mark the lines and enter the distance and how far off your measurement could be.
4. ⚙️ Run `python -m velocidade.medir rua.mp4 --calibracao calibracao.json --saida saida`.
5. ⚙️ To count vehicles, run `python -m velocidade.contar rua.mp4 --calibracao calibracao.json --saida saida`, then 🧠 open `relatorio.html`.
6. 🧠 Watch `anotado.mp4`. Do the boxes follow the cars? Compare the result against a car traveling at a known speed.
7. 🧠 Read the spreadsheet with the margin of error in mind, keep it, and delete the video.
8. 🤖 If the code changes, run `python -m pytest -q` and `python -m velocidade.provar`, then update the numbers in the README and the guide.

## License

The code is licensed under [MIT](LICENSE). The Intel video is licensed under CC BY 4.0.