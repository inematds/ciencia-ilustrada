"""Confere o brief (passo 1) antes de escrever o roteiro.

Uso:  python3 ferramentas/validar_brief.py exemplos/agua/brief.yaml
Sai 0 se o brief está completo; 1 com a lista do que falta ou está errado.
"""
import pathlib
import re
import sys

import yaml

IDIOMAS = {"pt-BR", "en", "es"}
FORMATOS = {"16:9", "9:16", "ambos"}
AUDIOS = {"voz", "legenda"}
MUSICAS = {"tranquila", "nenhuma"}
CHAMADA = ["publico_ja_sabe", "dor_ou_desejo", "quem", "nucleo", "por_que_importa", "formato"]
PROIBIDO = [r"\bmorte\b", r"\bmortes\b"]
PEDIDO_PROIBIDO = [r"\bcomente\b", r"\bcomenta\b", r"link na bio", r"me pede o link", r"deixe (um|seu) coment"]


def validar(b):
    erros = []
    if not isinstance(b, dict):
        return ["o brief precisa ser um mapa YAML (chave: valor)"]
    for k in ["id", "pergunta", "idioma", "duracao_s", "formato", "audio", "chamada", "ancora", "cta"]:
        if k not in b or b[k] in (None, ""):
            erros.append(f"falta '{k}'")
    if b.get("id") and not re.fullmatch(r"[a-z0-9][a-z0-9-]*", str(b["id"])):
        erros.append("'id' só com letras minúsculas, números e hífen (vira nome de pasta)")
    if b.get("idioma") and b["idioma"] not in IDIOMAS:
        erros.append(f"'idioma' deve ser um de {sorted(IDIOMAS)}")
    d = b.get("duracao_s")
    if d is not None and (not isinstance(d, (int, float)) or not 20 <= d <= 180):
        erros.append("'duracao_s' entre 20 e 180 segundos")
    if b.get("formato") and str(b["formato"]) not in FORMATOS:
        erros.append(f"'formato' deve ser um de {sorted(FORMATOS)} (entre aspas no YAML)")
    if b.get("audio") and b["audio"] not in AUDIOS:
        erros.append(f"'audio' deve ser um de {sorted(AUDIOS)}")
    if b.get("audio") == "voz" and not b.get("voz"):
        erros.append("com audio: voz, diga qual 'voz' (nome do arquivo .wav da sua voz)")
    if b.get("musica") and b["musica"] not in MUSICAS:
        erros.append(f"'musica' deve ser um de {sorted(MUSICAS)}")
    ch = b.get("chamada")
    if ch is not None:
        if not isinstance(ch, dict):
            erros.append("'chamada' precisa ter os campos " + ", ".join(CHAMADA))
        else:
            for k in CHAMADA:
                if ch.get(k) in (None, ""):
                    erros.append(f"falta 'chamada.{k}'")
            if ch.get("dor_ou_desejo") not in (None, "dor", "desejo"):
                erros.append("'chamada.dor_ou_desejo' é 'dor' ou 'desejo'")
    cta = str(b.get("cta", ""))
    if cta and "inema.club" not in cta.lower():
        erros.append("o 'cta' termina em 'grátis no inema.club'")
    for rx in PEDIDO_PROIBIDO:
        if re.search(rx, cta, re.I):
            erros.append("o 'cta' não pede comentário, palavra nem link")
    tudo = yaml.safe_dump(b, allow_unicode=True)
    for rx in PROIBIDO:
        if re.search(rx, tudo, re.I):
            erros.append("palavra proibida no brief: 'morte'")
    return erros


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    b = yaml.safe_load(pathlib.Path(sys.argv[1]).read_text())
    erros = validar(b)
    for e in erros:
        print("✗ " + e)
    print("brief OK" if not erros else f"{len(erros)} problema(s) no brief")
    sys.exit(1 if erros else 0)


if __name__ == "__main__":
    main()
