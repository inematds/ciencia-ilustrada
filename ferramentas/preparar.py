"""Deixa um vídeo pronto para o HyperFrames: copia a biblioteca de componentes para dentro da pasta do vídeo.

Uso:  python3 ferramentas/preparar.py --projeto exemplos/agua

Por que copiar: o HyperFrames deixa de fora, no render, scripts que estão FORA da pasta do projeto.
Cada vídeo fica completo na própria pasta (componentes/ com tokens.css, base.css, ci.js, lib/gsap e fontes/).
Também cria hyperframes.json e package.json se faltarem.
"""
import argparse
import json
import pathlib
import shutil

AQUI = pathlib.Path(__file__).resolve().parent
KIT = AQUI.parent


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--projeto", required=True)
    a = ap.parse_args()
    P = pathlib.Path(a.projeto).resolve()
    shutil.copytree(KIT / "componentes", P / "componentes", dirs_exist_ok=True)
    hf = P / "hyperframes.json"
    if not hf.exists():
        hf.write_text(json.dumps({"$schema": "https://hyperframes.heygen.com/schema/hyperframes.json",
                                  "paths": {"blocks": "compositions", "components": "compositions/components", "assets": "assets"},
                                  "media": {"autoProxy": True}, "authoringSkill": "hyperframes"}, indent=2) + "\n")
    pk = P / "package.json"
    if not pk.exists():
        pk.write_text(json.dumps({"name": P.name, "private": True, "type": "module"}, indent=2) + "\n")
    print(f"{P.name}: componentes copiados para {P / 'componentes'}")


if __name__ == "__main__":
    main()
