"""Detector opcional. NÃO vem instalado, não é baixado e não entra nos testes.

Para usar: instale `ultralytics` por sua conta, baixe um peso de detecção e passe `--yolo caminho/do/peso.pt`.
Confira a licença do pacote e do peso antes de usar em produto.
"""

CLASSES = {2, 3, 5, 7}  # COCO: carro, moto, ônibus, caminhão


class DetectorYolo:
    def __init__(self, pesos, confianca=0.35):
        from pathlib import Path
        if not Path(pesos).is_file():
            raise FileNotFoundError(f"peso não encontrado: {pesos} (este projeto não baixa modelo sozinho)")
        try:
            from ultralytics import YOLO
        except ImportError as e:
            raise ImportError("o detector opcional precisa do pacote ultralytics, que não vem com o projeto") from e
        self.modelo, self.confianca = YOLO(str(pesos)), confianca

    def __call__(self, quadro):
        r = self.modelo.predict(quadro, conf=self.confianca, verbose=False)[0]
        return [(int(x1), int(y1), int(x2 - x1), int(y2 - y1))
                for (x1, y1, x2, y2), c in zip(r.boxes.xyxy.tolist(), r.boxes.cls.tolist()) if int(c) in CLASSES]
