"""Relógio do vídeo: junta roteiro.json + tempos da voz (ou o tempo de leitura, sem voz) e grava js/tempos.js.

Uso:
  python3 ferramentas/montar.py --projeto exemplos/agua            # com voz (lê voz/<id>/tempos.json)
  python3 ferramentas/montar.py --projeto exemplos/agua --sem-voz  # só legenda: tempo de leitura de cada frase

Saídas:
  DIR/js/tempos.js         window.TEMPOS = {fim, atraso, blocos:{id:[ini,fim]}, frases:{...}, palavras:[...], legenda:[...]}
  DIR/tempos-final.json    o mesmo, para as ferramentas (mezcla, render, conferir, folha)
  DIR/index.html           a duração do root e da trilha <audio> (data-duration) passa a ser o 'fim' (se existir)

Legenda: até 7 palavras / 32 letras por vez, cortes equilibrados (pontuação, nunca depois de 'a', 'de', 'que'),
de preferência >= 1,1 s na tela, presa à palavra falada.
Números falados por extenso viram algarismos pelo campo "tela" de cada frase. "legenda": false numa frase = sem legenda
(use quando o texto já está na tela, como o título da capa).
"""
import argparse
import json
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from leitura import tempos_sem_voz  # noqa: E402

MAX_PAL, MAX_LETRAS, MIN_DUR = 7, 32, 1.1


FRACAS = {"a", "o", "as", "os", "e", "de", "do", "da", "dos", "das", "que", "no", "na", "nos", "nas", "um", "uma", "uns",
          "com", "em", "por", "para", "ao", "se", "seu", "sua", "the", "of", "and", "el", "la", "los", "las", "y", "en"}


def agrupar(palavras):
    """palavras = [{texto, inicio, fim}] de UMA frase → grupos [[palavra, ...]].
    Divide a frase no menor número de pedaços que cabem em MAX_LETRAS, escolhendo os cortes que deixam os pedaços
    parecidos, preferem a pontuação, não terminam em palavra fraca ("a", "de", "que"…) e ficam >= MIN_DUR na tela."""
    from itertools import combinations
    n = len(palavras)
    if n == 0:
        return []
    txt = lambda g: " ".join(x["texto"] for x in g)
    total = len(txt(palavras))
    k0 = max(1, -(-total // MAX_LETRAS))
    melhor = None
    for k in range(k0, min(n, k0 + 2) + 1):
        for cortes in combinations(range(1, n), k - 1):
            lim = (0,) + cortes + (n,)
            gs = [palavras[lim[i]:lim[i + 1]] for i in range(k)]
            if any(len(g) > MAX_PAL for g in gs):
                continue
            media = total / k
            custo = sum((len(txt(g)) - media) ** 2 for g in gs) / 10 + 60 * (k - k0)
            for g in gs[:-1]:
                fim = g[-1]["texto"].lower().strip(",.:;?!")
                if fim in FRACAS:
                    custo += 400
                if g[-1]["texto"][-1] in ",:;":
                    custo -= 120
            for g in gs:  # ponto final no meio do pedaço: a frase seguinte começa no meio da legenda
                if any(x["texto"][-1] in ".?!" for x in g[:-1]):
                    custo += 500
            for g in gs:
                if len(txt(g)) > MAX_LETRAS:
                    custo += 1000
                if g[-1]["fim"] - g[0]["inicio"] < MIN_DUR:
                    custo += 150
            if melhor is None or custo < melhor[0]:
                melhor = (custo, gs)
    return melhor[1] if melhor else [palavras]


def palavras_da_tela(frase_rot, frase_t, ouvidas):
    """Palavras da TELA com os tempos das palavras FALADAS. Se a contagem muda (número por extenso), reparte por tamanho."""
    vistas = frase_rot.get("tela", frase_rot["texto"]).split()
    if len(vistas) == len(ouvidas):
        return [{"texto": v, "inicio": o["inicio"], "fim": o["fim"]} for v, o in zip(vistas, ouvidas)]
    a, b = frase_t["inicio"], frase_t["fim"]
    pesos = [max(2, len(re.sub(r"\W", "", v)) + 1) for v in vistas]
    tot, t, out = sum(pesos), a, []
    for v, w in zip(vistas, pesos):
        d = (b - a) * w / tot
        out.append({"texto": v, "inicio": t, "fim": t + d})
        t += d
    return out


def montar(rot, tv, atraso, cauda):
    sh = lambda x: round(x + atraso, 3)
    frases_rot = {f["id"]: f for b in rot["blocos"] for f in b["frases"]}
    legenda = []
    lista = tv["frases"]
    for i, ft in enumerate(lista):
        fr = frases_rot[ft["id"]]
        if fr.get("legenda") is False:  # a frase já está escrita na tela (ex.: o título da capa): sem legenda repetida
            continue
        ouvidas = [p for p in tv["palavras"] if p["frase"] == ft["id"]]
        pal = palavras_da_tela(fr, ft, ouvidas)
        prox = lista[i + 1]["inicio"] if i + 1 < len(lista) else ft["fim"] + 0.6
        grupos = agrupar(pal)
        for j, g in enumerate(grupos):
            de = g[0]["inicio"] - 0.06
            ate = grupos[j + 1][0]["inicio"] - 0.06 if j + 1 < len(grupos) else min(g[-1]["fim"] + 0.2, prox - 0.08)
            legenda.append({"de": sh(max(0.0, de)), "ate": sh(ate), "texto": " ".join(x["texto"] for x in g),
                            "frase": ft["id"], "destaques": fr.get("destaques", [])})
    fim = round(atraso + tv["duracao"] + cauda, 2)
    return {
        "id": rot["id"], "atraso": atraso, "cauda": cauda, "fim": fim, "com_voz": tv.get("voz") is not None,
        "blocos": {b["id"]: [sh(b["inicio"]), sh(b["fim"])] for b in tv["blocos"]},
        "frases": {f["id"]: [sh(f["inicio"]), sh(f["fim"])] for f in tv["frases"]},
        "palavras": [{"texto": p["texto"], "frase": p["frase"], "inicio": sh(p["inicio"]), "fim": sh(p["fim"])} for p in tv["palavras"]],
        "legenda": legenda,
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--projeto", required=True)
    ap.add_argument("--sem-voz", action="store_true", help="vídeo só com legenda: o relógio vem do tempo de leitura")
    a = ap.parse_args()
    P = pathlib.Path(a.projeto).resolve()
    rot = json.loads((P / "roteiro.json").read_text())
    if a.sem_voz:
        tv = tempos_sem_voz(rot)
    else:
        arq = P / "voz" / rot["id"] / "tempos.json"
        if not arq.exists():
            sys.exit(f"Falta {arq}. Rode ferramentas/voz.py antes, ou use --sem-voz.")
        tv = json.loads(arq.read_text())
    d = montar(rot, tv, rot.get("atraso", 0.6), rot.get("cauda", 3.0))
    (P / "js").mkdir(exist_ok=True)
    (P / "js" / "tempos.js").write_text("window.TEMPOS = " + json.dumps(d, ensure_ascii=False) + ";\n")
    (P / "tempos-final.json").write_text(json.dumps(d, ensure_ascii=False, indent=1))
    idx = P / "index.html"
    if idx.exists():
        h = idx.read_text()
        h2 = re.sub(r'(data-composition-id="main"[^>]*?data-duration=")([^"]*)(")', rf"\g<1>{d['fim']}\g<3>", h, count=1)
        # a trilha (<audio>) dura o vídeo inteiro
        h2 = re.sub(r'(<audio\b[^>]*?data-duration=")([^"]*)(")', rf"\g<1>{d['fim']}\g<3>", h2)
        if h2 != h:
            idx.write_text(h2)
    print(f"{rot['id']}: fim {d['fim']} s · {len(d['frases'])} frases · {len(d['legenda'])} grupos de legenda → js/tempos.js")


if __name__ == "__main__":
    main()
