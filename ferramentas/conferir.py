"""Conferência automática do vídeo pronto (passo 5). Só depois dela o vídeo é "pronto".

Uso:
  python3 ferramentas/conferir.py --projeto exemplos/agua                       # confere final/video-final.mp4
  python3 ferramentas/conferir.py --video x.mp4 --duracao 58 --sem-projeto      # só o arquivo (testes)

Confere:
  duracao     duração do MP4 = 'fim' do tempos-final.json (± 0,1 s)
  resolucao   1920×1080 (ou --largura/--altura; 9:16 = 1080×1920)
  fps         30 quadros por segundo e nº de quadros = duração × 30 (± 2)
  audio       existe faixa de áudio e não é silêncio
  loudness    −14 LUFS ± 1,5 e pico real ≤ −1,0 dBTP (medido no arquivo entregue, depois da compressão)
  leitura     todo texto da tela fica o tempo de ser lido (ferramentas/checar-leitura.mjs) — 0 curtos
  area_segura legenda dentro da área de título (80% do quadro); rótulos, selo e fonte dentro da área de ação (90%)
  assets      todo arquivo que o index.html chama existe dentro da pasta do vídeo
Grava DIR/final/conferencia.json. Sai 0 = tudo passou · 1 = algo falhou (lista na tela).
"""
import argparse
import html.parser
import json
import pathlib
import re
import subprocess
import sys

AQUI = pathlib.Path(__file__).resolve().parent


def ffprobe(video):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                        "format=duration:stream=codec_type,width,height,r_frame_rate,avg_frame_rate,nb_frames",
                        "-of", "json", str(video)], capture_output=True, text=True)
    if r.returncode != 0:
        return None
    return json.loads(r.stdout)


def loudness(video):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(video), "-map", "0:a:0", "-af", "ebur128=peak=true",
                        "-f", "null", "-"], capture_output=True, text=True)
    txt = r.stderr
    i = re.findall(r"I:\s+(-?[\d.]+|-inf) LUFS", txt)
    tp = re.findall(r"Peak:\s+(-?[\d.]+|-inf) dBFS", txt)
    num = lambda s: float("-inf") if s == "-inf" else float(s)
    return (num(i[-1]) if i else None), (num(tp[-1]) if tp else None)


def fracao(s):
    a, b = (s.split("/") + ["1"])[:2]
    return float(a) / float(b) if float(b) else 0.0


class Refs(html.parser.HTMLParser):
    def __init__(self):
        super().__init__()
        self.refs, self.css = [], []
        self._style = False

    def handle_starttag(self, tag, at):
        a = dict(at)
        for k in ("src", "href"):
            if a.get(k):
                self.refs.append(a[k])
        self._style = tag == "style"

    def handle_endtag(self, tag):
        if tag == "style":
            self._style = False

    def handle_data(self, d):
        if self._style:
            self.css.append(d)


def assets(P):
    """Lista de arquivos locais que faltam (index.html + CSS ligado)."""
    idx = P / "index.html"
    if not idx.exists():
        return ["index.html"]
    r = Refs()
    r.feed(idx.read_text())
    faltam, vistos = [], set()

    def olhar(ref, base):
        if re.match(r"^(https?:|data:|#|mailto:)", ref) or not ref.strip():
            return
        alvo = (base / ref.split("?")[0].split("#")[0]).resolve()
        if alvo in vistos:
            return
        vistos.add(alvo)
        try:
            alvo.relative_to(P)
        except ValueError:
            faltam.append(f"{ref} (fora da pasta do vídeo: o render deixa de fora)")
            return
        if not alvo.exists():
            faltam.append(ref)
        elif alvo.suffix == ".css":
            for u in re.findall(r"url\(['\"]?([^'\")]+)['\"]?\)", alvo.read_text()):
                olhar(u, alvo.parent)

    for ref in r.refs:
        olhar(ref, P)
    for bloco in r.css:
        for u in re.findall(r"url\(['\"]?([^'\")]+)['\"]?\)", bloco):
            olhar(u, P)
    if re.search(r"https?://", " ".join(x for x in r.refs if x.endswith(".js"))):
        faltam.append("script carregado da internet (o render offline e o checar-leitura não o veem): copie para componentes/lib")
    return faltam


def area_segura(caixas, W, H):
    erros = []
    acao = (W * 0.05, H * 0.05, W * 0.95, H * 0.95)
    titulo = (W * 0.10, H * 0.10, W * 0.90, H * 0.90)
    for c in caixas:
        x0, y0, x1, y1 = titulo if c.get("legenda") else acao
        if c["x0"] < x0 - 1 or c["y0"] < y0 - 1 or c["x1"] > x1 + 1 or c["y1"] > y1 + 1:
            onde = "área de título (80%)" if c.get("legenda") else "área de ação (90%)"
            erros.append(f"«{c['texto'][:40]}» sai da {onde}: caixa {round(c['x0'])},{round(c['y0'])}–{round(c['x1'])},{round(c['y1'])}")
    return erros


def conferir(video, duracao, largura=1920, altura=1080, fps=30, projeto=None, leitura_json=None):
    res = {}

    def item(nome, ok, detalhe):
        res[nome] = {"ok": bool(ok), "detalhe": detalhe}

    info = ffprobe(video)
    if not info:
        item("arquivo", False, f"não é um vídeo legível: {video}")
        return res
    vs = [s for s in info.get("streams", []) if s.get("codec_type") == "video"]
    au = [s for s in info.get("streams", []) if s.get("codec_type") == "audio"]
    dur = float(info.get("format", {}).get("duration", 0))
    item("duracao", abs(dur - duracao) <= 0.1, f"{dur:.3f} s (esperado {duracao:.3f} s ± 0,1)")
    if vs:
        v = vs[0]
        item("resolucao", (v.get("width"), v.get("height")) == (largura, altura), f"{v.get('width')}×{v.get('height')} (esperado {largura}×{altura})")
        f = fracao(v.get("avg_frame_rate") or v.get("r_frame_rate", "0/1"))
        n = int(v.get("nb_frames") or 0)
        item("fps", abs(f - fps) < 0.01 and abs(n - round(dur * fps)) <= 2, f"{f:.3f} fps, {n} quadros (esperado {fps} fps, {round(dur * fps)} quadros)")
    else:
        item("resolucao", False, "sem faixa de vídeo")
        item("fps", False, "sem faixa de vídeo")
    if au:
        lufs, tp = loudness(video)
        item("audio", lufs is not None and lufs > -40, f"faixa de áudio presente; {lufs} LUFS")
        item("loudness", lufs is not None and -15.5 <= lufs <= -12.5 and tp is not None and tp <= -1.0,
             f"{lufs} LUFS (alvo −14 ± 1,5), pico real {tp} dBTP (≤ −1,0)")
    else:
        item("audio", False, "sem faixa de áudio")
        item("loudness", False, "sem faixa de áudio")
    if projeto:
        P = pathlib.Path(projeto).resolve()
        falt = assets(P)
        item("assets", not falt, "todos os arquivos existem" if not falt else "faltam: " + "; ".join(falt))
        lj = pathlib.Path(leitura_json) if leitura_json else P / ".hyperframes" / "leitura.json"
        if not leitura_json:
            lj.parent.mkdir(exist_ok=True)
            r = subprocess.run(["node", str(AQUI / "checar-leitura.mjs"), "--project", str(P), "--step", "0.1", "--json", str(lj)],
                               capture_output=True, text=True)
            if r.returncode == 2 or not lj.exists():
                item("leitura", False, "NÃO VERIFICADO: " + (r.stderr or r.stdout)[-300:])
                return res
        d = json.loads(lj.read_text())
        ruins = [t for t in d["textos"] if not t["ok"]]
        item("leitura", not ruins, f"{len(d['textos'])} textos, {len(ruins)} curtos" + (": " + "; ".join(f"«{t['texto'][:30]}» {t.get('ficou')}/{t.get('precisa')} s" for t in ruins) if ruins else ""))
        er = area_segura(d.get("caixas", []), d.get("largura", largura), d.get("altura", altura))
        nleg = sum(1 for c in d.get("caixas", []) if c.get("legenda"))
        item("area_segura", not er and nleg > 0, f"{len(d.get('caixas', []))} caixas de texto ({nleg} de legenda) conferidas" + ("; " + "; ".join(er) if er else "") + ("" if nleg else "; nenhuma legenda encontrada"))
    return res


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--projeto")
    ap.add_argument("--video")
    ap.add_argument("--duracao", type=float)
    ap.add_argument("--largura", type=int, default=1920)
    ap.add_argument("--altura", type=int, default=1080)
    ap.add_argument("--leitura", help="relatório JSON do checar-leitura já pronto (senão roda agora)")
    ap.add_argument("--sem-projeto", action="store_true", help="confere só o arquivo de vídeo")
    ap.add_argument("--saida", help="onde gravar o JSON (padrão: DIR/final/conferencia.json)")
    a = ap.parse_args()
    P = pathlib.Path(a.projeto).resolve() if a.projeto else None
    video = pathlib.Path(a.video) if a.video else (P / "final" / "video-final.mp4")
    dur = a.duracao if a.duracao is not None else json.loads((P / "tempos-final.json").read_text())["fim"]
    res = conferir(video, dur, a.largura, a.altura, projeto=None if a.sem_projeto else P, leitura_json=a.leitura)
    ok = all(v["ok"] for v in res.values())
    for k, v in res.items():
        print(f"{'OK  ' if v['ok'] else 'FALHA'} {k:12s} {v['detalhe']}")
    print("PRONTO: passou em toda a conferência" if ok else "NÃO está pronto")
    saida = pathlib.Path(a.saida) if a.saida else (P / "final" / "conferencia.json" if P else None)
    if saida:
        saida.parent.mkdir(parents=True, exist_ok=True)
        saida.write_text(json.dumps({"video": str(video.name), "pronto": ok, "itens": res}, ensure_ascii=False, indent=1))
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
