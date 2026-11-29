"""Confere que todo número da tela tem fonte (passo 3) e que toda cena fora de escala tem o selo.

Uso:  python3 ferramentas/validar_afirmacoes.py exemplos/agua

Lê:
  afirmacoes-e-fontes.md  tabela | id | afirmação | na tela | tipo | fonte | conta |
  roteiro.json            campo 'tela' de cada frase (+ 'afirmacoes': ids)
  storyboard.md           coluna 'escala' de cada cena (esquemático / em escala)
  index.html              (se existir) todo texto visível e os selos de cada cena (id="cena-<cena>")
Falha quando:
  · um número aparece na tela (legenda ou página) e não está no campo 'na tela' de nenhuma afirmação;
  · uma frase com número não aponta para a afirmação que tem esse número;
  · afirmação FONTE/ESTIMATIVA sem URL; CÁLCULO sem a conta ou sem a URL dos números usados;
  · cena marcada 'esquemático' sem o selo "esquemático — fora de escala" (ou 'em escala' sem o selo "em escala").
Sai 0 = tudo certo · 1 = problemas (lista na tela).
"""
import html.parser
import json
import pathlib
import re
import sys

TIPOS = {"FONTE", "CÁLCULO", "CALCULO", "ESTIMATIVA"}
NUM = re.compile(r"\d+(?:[.,]\d+)*")


def ler_tabela(md):
    linhas = [l for l in md.splitlines() if l.strip().startswith("|")]
    if len(linhas) < 3:
        return None, ["afirmacoes-e-fontes.md sem tabela"]
    cab = [c.strip().lower() for c in linhas[0].strip().strip("|").split("|")]
    precisa = ["id", "afirmação", "na tela", "tipo", "fonte", "conta"]
    falta = [c for c in precisa if c not in cab]
    if falta:
        return None, [f"a tabela precisa das colunas {precisa} (faltam {falta})"]
    out = []
    for l in linhas[2:]:
        cel = [c.strip() for c in l.strip().strip("|").split("|")]
        if len(cel) < len(cab):
            continue
        out.append(dict(zip(cab, cel)))
    return out, []


def numeros(txt):
    return [m.group(0) for m in NUM.finditer(txt)]


def norm_num(n):
    return n.replace(".", "").replace(",", ".")


class Texto(html.parser.HTMLParser):
    """Junta o texto visível por cena e acha os selos."""
    VAZIOS = {"br", "img", "meta", "link", "input", "source", "hr", "path", "circle", "ellipse", "rect", "line", "polygon", "polyline", "use", "stop"}

    def __init__(self):
        super().__init__()
        self.pilha, self.textos, self.selos, self._pula = [], [], [], 0

    def handle_starttag(self, tag, at):
        a = dict(at)
        if tag in ("script", "style", "template"):
            self._pula += 1
        if tag in self.VAZIOS:
            return
        self.pilha.append((tag, a.get("id", ""), a.get("class", "") or ""))

    def handle_startendtag(self, tag, at):
        pass

    def handle_endtag(self, tag):
        if tag in ("script", "style", "template"):
            self._pula = max(0, self._pula - 1)
        if tag in self.VAZIOS:
            return
        for i in range(len(self.pilha) - 1, -1, -1):
            if self.pilha[i][0] == tag:
                del self.pilha[i:]
                break

    def handle_data(self, d):
        if self._pula or not d.strip():
            return
        cena = next((i[len("cena-"):] for _, i, _ in reversed(self.pilha) if i.startswith("cena-")), None)
        selo = any("selo" in c.split() for _, _, c in self.pilha)
        self.textos.append((cena, d.strip()))
        if selo:
            self.selos.append((cena, d.strip().lower()))


def escalas_storyboard(md):
    out = {}
    linhas = [l for l in md.splitlines() if l.strip().startswith("|")]
    if not linhas:
        return out
    cab = [c.strip().lower() for c in linhas[0].strip().strip("|").split("|")]
    if "escala" not in cab:
        return out
    ic = next((i for i, c in enumerate(cab) if c.startswith("cena")), 1)
    ie = cab.index("escala")
    for l in linhas[2:]:
        cel = [c.strip() for c in l.strip().strip("|").split("|")]
        if len(cel) <= max(ic, ie):
            continue
        m = re.search(r"`([^`]+)`", cel[ic])
        if m:
            out[m.group(1)] = cel[ie].lower()
    return out


def validar(pasta):
    P = pathlib.Path(pasta)
    erros = []
    arq = P / "afirmacoes-e-fontes.md"
    if not arq.exists():
        return ["falta afirmacoes-e-fontes.md"]
    tab, e = ler_tabela(arq.read_text())
    if e:
        return e
    ids = {}
    for r in tab:
        i = r["id"]
        if i in ids:
            erros.append(f"{i}: id repetido")
        ids[i] = r
        tipo = r["tipo"].upper()
        if tipo not in TIPOS:
            erros.append(f"{i}: tipo '{r['tipo']}' (use FONTE, CÁLCULO ou ESTIMATIVA)")
        if not re.search(r"https?://\S+", r["fonte"]):
            erros.append(f"{i}: sem URL da fonte")
        if tipo in ("CÁLCULO", "CALCULO") and r["conta"] in ("", "—", "-"):
            erros.append(f"{i}: CÁLCULO sem a conta escrita")
    valores = {norm_num(n) for r in tab for n in numeros(r["na tela"])}

    rot = json.loads((P / "roteiro.json").read_text()) if (P / "roteiro.json").exists() else {"blocos": []}
    for b in rot["blocos"]:
        for f in b["frases"]:
            tela = f.get("tela", f["texto"])
            ns = numeros(tela)
            if not ns:
                continue
            refs = f.get("afirmacoes", [])
            for i in refs:
                if i not in ids:
                    erros.append(f"frase {f['id']}: afirmação {i} não existe")
            for n in ns:
                dono = [i for i in refs if i in ids and norm_num(n) in {norm_num(x) for x in numeros(ids[i]["na tela"])}]
                if not dono:
                    erros.append(f"frase {f['id']}: o número {n} da tela não está em nenhuma afirmação citada pela frase ({refs or 'nenhuma'})")

    idx = P / "index.html"
    if idx.exists():
        t = Texto()
        t.feed(idx.read_text())
        for cena, txt in t.textos:
            for n in numeros(txt):
                if norm_num(n) not in valores:
                    erros.append(f"index.html{' (cena ' + cena + ')' if cena else ''}: número {n} na tela sem afirmação: «{txt[:60]}»")
        sb = P / "storyboard.md"
        if sb.exists():
            for cena, esc in escalas_storyboard(sb.read_text()).items():
                selos = [s for c, s in t.selos if c == cena]
                if "esquem" in esc and not any("fora de escala" in s for s in selos):
                    erros.append(f"cena {cena}: marcada esquemática no storyboard, mas sem o selo 'esquemático — fora de escala' em #cena-{cena}")
                if esc.startswith("em escala") and not any("em escala" in s for s in selos):
                    erros.append(f"cena {cena}: marcada 'em escala' no storyboard, mas sem o selo 'em escala' em #cena-{cena}")
    return erros


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    erros = validar(sys.argv[1])
    for e in erros:
        print("✗ " + e)
    print("afirmações OK: todo número da tela tem fonte" if not erros else f"{len(erros)} problema(s)")
    sys.exit(1 if erros else 0)


if __name__ == "__main__":
    main()
