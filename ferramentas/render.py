"""Render em trechos curtos (memória limitada), junta a imagem e põe o som final uma vez só.

Uso:
  python3 ferramentas/render.py --projeto exemplos/agua --amostra 24 34          # amostra animada (passo 4)
  python3 ferramentas/render.py --projeto exemplos/agua                          # vídeo completo (passo 5)

Completo:
  1. renderiza trechos de --trecho segundos (padrão 12) com `npx hyperframes render --start --end`,
     cada um dentro de `systemd-run --user --scope -p MemoryMax=12G` e `timeout` (se existirem);
  2. junta só a IMAGEM dos trechos (sem o som de cada trecho: emendar AAC estala nas juntas);
  3. põe audio/final.wav inteiro uma vez e comprime para caber em --max-mb (padrão 20 MB), subindo o CRF se precisar.
Saída: DIR/final/video-final.mp4 (amostra: DIR/amostra.mp4). Trechos em DIR/.render/ (pode apagar).
Variáveis: CI_MEMORIA (12G) · CI_TIMEOUT (900 s por trecho) · CI_FILA (comando de fila, ex.: "fila-vaga render ciencia-ilustrada --").
"""
import argparse
import json
import os
import pathlib
import shlex
import shutil
import subprocess
import sys


def envolver(cmd):
    pre = []
    if os.environ.get("CI_FILA"):
        pre += shlex.split(os.environ["CI_FILA"])
    if shutil.which("systemd-run") and not os.environ.get("CI_SEM_SYSTEMD"):
        pre += ["systemd-run", "--user", "--scope", "-q", "-p", f"MemoryMax={os.environ.get('CI_MEMORIA', '12G')}"]
    if shutil.which("timeout"):
        pre += ["timeout", os.environ.get("CI_TIMEOUT", "900")]
    return pre + cmd


def hf_render(P, a, b, saida, qualidade="looks"):
    cmd = envolver(["npx", "--yes", "hyperframes", "render", "--start", f"{a:.3f}", "--end", f"{b:.3f}",
                    "--quality", qualidade, "--quiet", "-o", str(saida)])
    print("  ·", f"{a:6.2f}–{b:6.2f} s →", saida.name, flush=True)
    r = subprocess.run(cmd, cwd=P)
    if r.returncode != 0 or not saida.exists():
        sys.exit(f"Falhou o trecho {a}–{b} s (código {r.returncode}).")


def probe(f):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration:stream=codec_type,nb_frames",
                        "-of", "json", str(f)], capture_output=True, text=True, check=True)
    return json.loads(r.stdout)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--projeto", required=True)
    ap.add_argument("--amostra", nargs=2, type=float, metavar=("INICIO", "FIM"))
    ap.add_argument("--trecho", type=float, default=12.0)
    ap.add_argument("--max-mb", type=float, default=20.0)
    ap.add_argument("--crf", type=int, default=22)
    a = ap.parse_args()
    P = pathlib.Path(a.projeto).resolve()
    fim = json.loads((P / "tempos-final.json").read_text())["fim"]
    if a.amostra:
        ini, f = a.amostra
        hf_render(P, ini, min(f, fim), P / "amostra.mp4")
        print(f"amostra: {P / 'amostra.mp4'}")
        return
    tmp = P / ".render"
    tmp.mkdir(exist_ok=True)
    partes, t, i = [], 0.0, 0
    while t < fim - 1e-6:
        b = min(fim, round(t + a.trecho, 3))
        out = tmp / f"trecho-{i:02d}.mp4"
        hf_render(P, t, b, out)
        partes.append(out)
        t, i = b, i + 1
    lista = tmp / "lista.txt"
    lista.write_text("".join(f"file '{p.name}'\n" for p in partes))
    so_imagem = tmp / "so-imagem.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lista), "-an", "-c:v", "copy",
                    str(so_imagem)], check=True)
    (P / "final").mkdir(exist_ok=True)
    final = P / "final" / "video-final.mp4"
    crf = a.crf
    while True:
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(so_imagem), "-i", str(P / "audio" / "final.wav"),
                        "-map", "0:v:0", "-map", "1:a:0", "-c:v", "libx264", "-preset", "slow", "-crf", str(crf),
                        "-pix_fmt", "yuv420p", "-r", "30", "-c:a", "aac", "-b:a", "160k", "-ar", "48000",
                        "-t", f"{fim:.3f}", "-movflags", "+faststart", str(final)], check=True)
        mb = final.stat().st_size / 1e6
        print(f"  CRF {crf}: {mb:.1f} MB")
        if mb <= a.max_mb or crf >= 34:
            break
        crf += 2
    print(f"vídeo final: {final} ({mb:.1f} MB, CRF {crf})")


if __name__ == "__main__":
    main()
