"""Recorte em código (sem modelo de segmentação): acha a esfera pintada sobre fundo preto e devolve PNG quadrado com alfa.

Uso: python3 recorte.py entrada.png saida.png [--ref outra.png]
- Acha o disco pelo limiar de brilho + projeções de linha/coluna (ignora estrelas soltas).
- Alfa = disco com borda suave + halo de atmosfera (brilho do próprio pixel) até 1,12 r.
- --ref: usa centro e raio medidos em outra imagem (para a Terra seca ficar no mesmo lugar da Terra).
Imprime JSON com centro, raio e tamanho do recorte.
"""
import json
import sys

import numpy as np
from PIL import Image


def medir(arr):
    lum = arr[..., :3].max(axis=2).astype(np.float32)
    m = lum > 22
    rows = m.sum(axis=1)
    cols = m.sum(axis=0)
    ry = np.where(rows > rows.max() * 0.04)[0]
    cx_ = np.where(cols > cols.max() * 0.04)[0]
    y0, y1, x0, x1 = ry.min(), ry.max(), cx_.min(), cx_.max()
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    r = ((x1 - x0) + (y1 - y0)) / 4
    return float(cx), float(cy), float(r)


def main():
    a = sys.argv[1:]
    ent, sai = a[0], a[1]
    img = Image.open(ent).convert("RGB")
    arr = np.asarray(img)
    if "--ref" in a:
        ref = Image.open(a[a.index("--ref") + 1]).convert("RGB").resize(img.size)
        cx, cy, r = medir(np.asarray(ref))
    else:
        cx, cy, r = medir(arr)
    h, w = arr.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w]
    d = np.hypot(xx - cx, yy - cy)
    feather = max(2.0, r * 0.006)
    core = np.clip((r - d) / feather + 0.5, 0, 1)
    lum = arr.max(axis=2).astype(np.float32) / 255.0
    halo = np.clip(lum * 1.6, 0, 1) * np.clip((r * 1.12 - d) / (r * 0.12), 0, 1) * (d >= r)
    alpha = np.maximum(core, halo)
    rgba = np.dstack([arr, (alpha * 255).astype(np.uint8)])
    half = int(round(r * 1.12))
    box = (int(cx - half), int(cy - half), int(cx + half), int(cy + half))
    out = Image.fromarray(rgba, "RGBA").crop(box)
    out.save(sai, optimize=True)
    print(json.dumps({"entrada": ent, "cx": cx, "cy": cy, "r": r, "lado": out.size[0],
                      "raio_no_recorte": r, "fracao_raio": r / out.size[0]}))


if __name__ == "__main__":
    main()
