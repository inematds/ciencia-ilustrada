"""Tempo mínimo de leitura de um texto na tela (a mesma regra do checar-leitura.mjs).

precisa(texto) = máx(MIN, PAD + palavras × POR_PALAVRA, PAD + letras ÷ CPS)
Padrão INEMA: POR_PALAVRA 0,3 s · PAD 1,0 s · MIN 1,5 s · CPS 15 letras/s.

Também monta o relógio de um vídeo SEM voz (só legenda): cada frase fica na tela o tempo de ser lida.
Uso:  python3 ferramentas/leitura.py "Os oceanos guardam cerca de 96,5% de toda a água."
"""
import re
import sys

POR_PALAVRA, PAD, MIN, CPS = 0.3, 1.0, 1.5, 15.0


def palavras(texto):
    return [w for w in texto.split() if re.search(r"\w", w)]


def precisa(texto, por_palavra=POR_PALAVRA, pad=PAD, minimo=MIN, cps=CPS):
    pal = len(palavras(texto))
    letras = len([c for c in texto if not c.isspace()])
    if pal == 0:
        return 0.0
    return round(max(minimo, pad + pal * por_palavra, pad + letras / cps), 3)


def tempos_sem_voz(rot, atraso=None):
    """roteiro.json → o mesmo formato do tempos.json da voz, com as durações vindas do tempo de leitura."""
    pausa = rot.get("pausa", 0.25)
    intervalo = rot.get("intervalo_blocos", 0.55)
    t = 0.0
    blocos, frases, pals = [], [], []
    for i, b in enumerate(rot["blocos"]):
        if i:
            t += intervalo
        b0 = t
        for j, f in enumerate(b["frases"]):
            if j:
                t += pausa
            tela = f.get("tela", f["texto"])
            d = precisa(tela)
            ws = tela.split()
            pesos = [max(2, len(re.sub(r"\W", "", w)) + 1) for w in ws]
            tot, x = sum(pesos), t
            for w, p in zip(ws, pesos):
                dd = d * 0.8 * p / tot  # as palavras "acontecem" nos primeiros 80%; o resto é tempo de leitura
                pals.append({"texto": w, "inicio": round(x, 3), "fim": round(x + dd, 3), "frase": f["id"]})
                x += dd
            frases.append({"id": f["id"], "bloco": b["id"], "texto": tela, "inicio": round(t, 3), "fim": round(t + d, 3)})
            t += d
        blocos.append({"id": b["id"], "inicio": round(b0, 3), "fim": round(t, 3)})
    return {"id": rot["id"], "duracao": round(t, 3), "voz": None, "blocos": blocos, "frases": frases, "palavras": pals}


if __name__ == "__main__":
    for txt in sys.argv[1:]:
        print(f"{precisa(txt):5.2f} s  {txt}")
