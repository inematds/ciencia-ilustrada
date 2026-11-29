"""Folha de contato do vídeo PRONTO: um quadro do meio de cada cena (bloco do roteiro), tirado do MP4 de verdade.

Uso:  python3 ferramentas/folha.py --projeto exemplos/agua [--video final/video-final.mp4] [--celular]
Saída: DIR/final/folha-final.jpg (grade 4 colunas, 480 px por quadro, com o nome da cena e o segundo).
--celular: grava também DIR/final/folha-celular.jpg, cada quadro com 400 px de largura (teste de leitura no celular).
"""
import argparse
import json
import pathlib
import subprocess
import tempfile


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--projeto", required=True)
    ap.add_argument("--video")
    ap.add_argument("--celular", action="store_true")
    a = ap.parse_args()
    P = pathlib.Path(a.projeto).resolve()
    video = pathlib.Path(a.video) if a.video else P / "final" / "video-final.mp4"
    tf = json.loads((P / "tempos-final.json").read_text())
    momentos = [(k, round((v[0] + v[1]) / 2, 2)) for k, v in tf["blocos"].items()]
    momentos[0] = (momentos[0][0], 1.0)  # a capa: logo depois do quadro 0
    with tempfile.TemporaryDirectory() as tmp:
        quadros = []
        for i, (nome, t) in enumerate(momentos):
            q = pathlib.Path(tmp) / f"q{i:02d}.png"
            rotulo = f"{i} · {nome} · {t:.1f} s".replace(":", r"\:")
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", str(video), "-frames:v", "1", "-vf",
                            f"scale=480:-1,pad=480:300:0:30:#1F2B36,drawtext=text='{rotulo}':x=10:y=7:fontsize=18:fontcolor=white",
                            str(q)], check=True)
            quadros.append(q)
        cols = 4
        while len(quadros) % cols:
            vazio = pathlib.Path(tmp) / f"v{len(quadros)}.png"
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "color=c=#1F2B36:s=480x300", "-frames:v", "1", str(vazio)], check=True)
            quadros.append(vazio)
        linhas = len(quadros) // cols
        (P / "final").mkdir(exist_ok=True)
        entradas = sum((["-i", str(q)] for q in quadros), [])
        filtro = "".join(f"[{i}]" for i in range(len(quadros))) + f"xstack=inputs={len(quadros)}:layout=" + "|".join(
            f"{(i % cols) * 480}_{(i // cols) * 300}" for i in range(len(quadros)))
        subprocess.run(["ffmpeg", "-v", "error", "-y", *entradas, "-filter_complex", filtro, "-q:v", "3", str(P / "final" / "folha-final.jpg")], check=True)
        print(f"folha: {P / 'final' / 'folha-final.jpg'} ({len(momentos)} cenas, {linhas} linhas)")
        if a.celular:
            cel = []
            for i, (nome, t) in enumerate(momentos):
                q = pathlib.Path(tmp) / f"c{i:02d}.png"
                subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", str(video), "-frames:v", "1", "-vf", "scale=400:-1", str(q)], check=True)
                cel.append(q)
            entradas = sum((["-i", str(q)] for q in cel), [])
            subprocess.run(["ffmpeg", "-v", "error", "-y", *entradas, "-filter_complex",
                            "".join(f"[{i}]" for i in range(len(cel))) + f"vstack=inputs={len(cel)}", str(P / "final" / "folha-celular.jpg")], check=True)
            print(f"celular: {P / 'final' / 'folha-celular.jpg'}")


if __name__ == "__main__":
    main()
