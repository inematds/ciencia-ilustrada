"""Música feita em código + mistura final. Sem amostra de terceiros, sem API.
Adaptado (cópia independente) do mezcla.py do kit reel-ciencia-3d.

Uso:
  python3 ferramentas/mezcla.py --projeto exemplos/agua                 # voz + música 'tranquila'
  python3 ferramentas/mezcla.py --projeto exemplos/agua --musica nenhuma
  python3 ferramentas/mezcla.py --projeto exemplos/agua --pista minha.wav   # trilha própria (com licença)

Lê DIR/tempos-final.json (do montar.py: atraso e fim) e DIR/voz/<id>/voz.wav (se o vídeo tiver voz).
A música fica --abaixo dB sob a voz enquanto ela fala e sobe --respiro dB nas pausas.
Saída: DIR/audio/final.wav (estéreo, 48 kHz, exatamente 'fim' segundos, normalizada a --lufs com pico ≤ -1,5 dBTP).
"""
import argparse
import json
import pathlib
import subprocess
import sys

import numpy as np

SR = 48000


def ler(f):
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(f), "-f", "f64le", "-ac", "1", "-ar", str(SR), "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float64).copy()


def gravar(f, x, extra=()):
    x2 = np.repeat(x[:, None], 2, axis=1)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "f64le", "-ar", str(SR), "-ac", "2", "-i", "-", *extra, str(f)],
                   input=x2.astype(np.float64).tobytes(), check=True)


def t_(d): return np.arange(int(d * SR)) / SR
def nota(m): return 440.0 * 2 ** ((m - 69) / 12)


def passa_baixa(x, fc):
    from scipy.signal import lfilter
    a = np.exp(-2 * np.pi * fc / SR)
    return lfilter([1 - a], [1, -a], x)


def envelope(n, a=.01, r=.2):
    e = np.ones(n); na, nr = int(a * SR), int(r * SR)
    if na: e[:na] = np.linspace(0, 1, na)
    if nr: e[-nr:] *= np.linspace(1, 0, nr)
    return e


def serra(f, d, det=0.0): tt = t_(d); return 2 * ((tt * f * (1 + det)) % 1) - 1


def por(buf, x, t, g=1.0):
    i = int(t * SR)
    if i >= len(buf): return
    n = min(len(x), len(buf) - i)
    buf[i:i + n] += g * x[:n]


def pad(acorde, d, brilho=1100):
    x = sum(serra(nota(m), d, dd) for m in acorde for dd in (-.004, .004)) / (2 * len(acorde))
    return passa_baixa(x, brilho) * envelope(len(x), .35, .6)


def baixo(m, d):
    tt = t_(d); x = np.sin(2 * np.pi * nota(m) * tt) + .35 * np.sin(4 * np.pi * nota(m) * tt)
    return x * envelope(len(x), .005, .08) * np.exp(-tt * 3) * .7


def dedilhado(m, d=.7):
    tt = t_(d); f = nota(m)
    x = np.sin(2 * np.pi * f * tt) + .3 * np.sin(4 * np.pi * f * tt) + .12 * np.sin(6 * np.pi * f * tt)
    return x * np.exp(-tt * 6) * envelope(len(x), .003, .05) * .35


def musica(estilo, dur):
    """'tranquila': 84 BPM, Dó maior, pad + baixo + dedilhado (tipo marimba). 'nenhuma': silêncio."""
    buf = np.zeros(int(dur * SR))
    if estilo == "nenhuma": return buf
    batida, prog = 60 / 84, [[60, 64, 67], [57, 60, 64], [53, 57, 60], [55, 59, 62]]
    for i in range(int(dur / batida) + 1):
        t, ac = i * batida, prog[(i // 4) % 4]
        if i % 4 == 0:
            por(buf, pad([m - 12 for m in ac], 4 * batida + .8), t, .26)
            por(buf, baixo(ac[0] - 24, batida * 1.5), t, .18)
        for k in (0, .5):
            por(buf, dedilhado(ac[(i * 2 + int(k * 2)) % 3] + 12), t + k * batida, .11)
    return buf


def atividade(voz, ataque=.04, solta=.45, limiar_db=-38):
    passo = int(.01 * SR); n = len(voz) // passo
    if n == 0: return np.zeros(len(voz))
    rms = np.sqrt(np.mean(voz[:n * passo].reshape(n, passo) ** 2, axis=1) + 1e-12)
    ref = np.percentile(rms[rms > 1e-6], 95) if np.any(rms > 1e-6) else 1.0
    ativo = (20 * np.log10(rms / ref) > limiar_db).astype(float)
    sobe, desce = 1 - np.exp(-.01 / ataque), 1 - np.exp(-.01 / solta)
    e, acc = np.empty(n), 0.0
    for i, x in enumerate(ativo):
        acc += (x - acc) * (sobe if x > acc else desce); e[i] = acc
    return np.interp(np.arange(len(voz)) / passo, np.arange(n), e)


def rms_db(x, m=None):
    x = x[m] if m is not None else x
    return 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-12)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--projeto", required=True)
    ap.add_argument("--musica", default="tranquila", choices=["tranquila", "nenhuma"])
    ap.add_argument("--pista", help="trilha própria (com licença) no lugar da música em código")
    ap.add_argument("--abaixo", type=float, default=22, help="dB da música abaixo da voz enquanto ela fala")
    ap.add_argument("--respiro", type=float, default=8, help="dB que a música sobe nas pausas da voz")
    ap.add_argument("--lufs", type=float, default=-14)
    a = ap.parse_args()
    P = pathlib.Path(a.projeto).resolve()
    tf = json.loads((P / "tempos-final.json").read_text())
    fim, atraso = tf["fim"], tf["atraso"]
    n = int(round(fim * SR))
    voz = np.zeros(n)
    arq_voz = P / "voz" / tf["id"] / "voz.wav"
    if tf.get("com_voz"):
        if not arq_voz.exists(): sys.exit(f"Falta {arq_voz}")
        raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(arq_voz), "-af",
                              "highpass=f=80,acompressor=threshold=-24dB:ratio=3:attack=5:release=120:makeup=2",
                              "-f", "f64le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True, check=True).stdout
        v = np.frombuffer(raw, dtype=np.float64)
        i0 = int(atraso * SR); voz[i0:i0 + len(v)] = v[:max(0, n - i0)]
    mus = ler(a.pista)[:n] if a.pista else musica(a.musica, fim)
    mus = np.pad(mus, (0, max(0, n - len(mus))))[:n]
    if tf.get("com_voz") and np.any(voz):
        e = atividade(voz); fala = e > .5
        mus = mus * 10 ** ((rms_db(voz, fala) - (a.abaixo - a.respiro) - rms_db(mus)) / 20) * 10 ** (-a.respiro * e / 20)
        print(f"{tf['id']}: música {rms_db(voz, fala) - rms_db(mus, fala):.1f} dB abaixo da voz enquanto ela fala")
    else:
        mus = mus / (np.max(np.abs(mus)) + 1e-9) * .5
    ent, sai = int(.4 * SR), int(1.5 * SR)
    mus[:ent] *= np.linspace(0, 1, ent); mus[-sai:] *= np.linspace(1, 0, sai)
    mix = voz + mus
    out = P / "audio"; out.mkdir(exist_ok=True)
    cru = out / "mistura-crua.wav"
    gravar(cru, mix)
    norm = out / "mistura-norm.wav"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(cru), "-af", f"loudnorm=I={a.lufs}:TP=-1.5:LRA=11",
                    "-ar", str(SR), str(norm)], check=True)
    # em dois passos: loudnorm + apad no mesmo filtro perde ~0,1 s no fim
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(norm), "-af", f"apad=whole_dur={fim},atrim=0:{fim}",
                    "-ar", str(SR), str(out / "final.wav")], check=True)
    cru.unlink(); norm.unlink()
    print(f"{tf['id']}: {fim:.2f} s → {out / 'final.wav'}")


if __name__ == "__main__":
    main()
