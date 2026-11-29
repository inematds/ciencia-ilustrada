"""Biblioteca (componentes/ci.js) e checar-leitura.mjs, rodando no Node.

- câmera de escala: aceita só afastar; recusa aproximar (regra: uma imagem, um movimento, nunca volta)
- CI.quando: entende bloco, frase, frase.fim, frase@palavra e deslocamento
- checar-leitura: um rótulo de 0,5 s tem de sair RUIM (prova de que o verificador não aprova tudo)
- fontes: toda letra da tela existe na Fredoka/Sora
"""
import json
import pathlib
import shutil
import subprocess
import unittest

KIT = pathlib.Path(__file__).resolve().parents[1]
FIX = KIT / "tests" / "fixtures"

JS = r"""
const vm = require('vm'), fs = require('fs');
const chamadas = [];
const tl = { set: (...a) => chamadas.push(['set', ...a]), fromTo: (...a) => chamadas.push(['fromTo', ...a]), to: (...a) => chamadas.push(['to', ...a]) };
const ctx = { window: { TEMPOS: { blocos: { b1: [2, 5] }, frases: { f1: [2.2, 4.8] },
  palavras: [{ texto: 'água', frase: 'f1', inicio: 3.1, fim: 3.4 }], legenda: [], fim: 9 } },
  document: {}, gsap: { parseEase: () => (q => q) }, getComputedStyle: () => ({ getPropertyValue: () => '' }) };
vm.createContext(ctx);
vm.runInContext(fs.readFileSync(process.argv[process.argv.length - 1], 'utf8'), ctx);
const CI = ctx.window.CI, out = {};
out.quando = [CI.quando('b1'), CI.quando('f1.fim'), CI.quando('f1@agua+0.5'), CI.quando('b1-0.2'), CI.quando(7)];
try { CI.camera(tl, '#cam', [{ de: 0, ate: 1, escala: [800, 200], origem: [960, 540] }, { de: 1, ate: 2, escala: [200, 40], origem: [960, 540] }]); out.afastar = 'ok'; } catch (e) { out.afastar = e.message; }
try { CI.camera(tl, '#cam', [{ de: 0, ate: 1, escala: [1, 2], origem: [960, 540] }]); out.aproximar = 'ok'; } catch (e) { out.aproximar = 'recusou'; }
try { CI.camera(tl, '#cam', [{ de: 0, ate: 1, escala: [4, 1], origem: [0, 0] }, { de: 1, ate: 2, escala: [3, 2], origem: [0, 0] }]); out.volta = 'ok'; } catch (e) { out.volta = 'recusou'; }
try { CI.quando('nao-existe'); out.erro = 'ok'; } catch (e) { out.erro = 'recusou'; }
console.log(JSON.stringify(out));
"""


@unittest.skipUnless(shutil.which("node"), "precisa do Node.js")
class TestCI(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        r = subprocess.run(["node", "-e", JS, "--", str(KIT / "componentes" / "ci.js")], capture_output=True, text=True)
        assert r.returncode == 0, r.stderr
        cls.r = json.loads(r.stdout.strip().splitlines()[-1])

    def test_quando(self):
        self.assertEqual(self.r["quando"], [2, 4.8, 3.6, 1.8, 7])

    def test_camera_afasta(self):
        self.assertEqual(self.r["afastar"], "ok")

    def test_camera_recusa_aproximar(self):
        self.assertEqual(self.r["aproximar"], "recusou")

    def test_camera_recusa_voltar(self):
        self.assertEqual(self.r["volta"], "recusou")

    def test_tempo_inexistente(self):
        self.assertEqual(self.r["erro"], "recusou")


def tem_playwright():
    r = subprocess.run(["node", "-e", "const {execSync}=require('child_process');const g=execSync('npm root -g').toString().trim();"
                        "try{require('playwright')}catch{require(require('path').join(g,'playwright'))}"], capture_output=True)
    return r.returncode == 0


@unittest.skipUnless(shutil.which("node") and tem_playwright(), "precisa do Node.js e do Playwright (Chromium)")
class TestChecarLeitura(unittest.TestCase):
    def rodar(self, pasta):
        r = subprocess.run(["node", str(KIT / "ferramentas" / "checar-leitura.mjs"), "--project", str(pasta), "--step", "0.1"],
                           capture_output=True, text=True, timeout=300)
        return r.returncode, r.stdout + r.stderr

    def test_rotulo_curto_sai_ruim(self):
        cod, out = self.rodar(FIX / "leitura-curta")
        self.assertEqual(cod, 1, out)
        self.assertIn("RUIM", out)
        self.assertIn("pisca", out)

    def test_rotulo_longo_passa(self):
        cod, out = self.rodar(FIX / "leitura-ok")
        self.assertEqual(cod, 0, out)


class TestFontes(unittest.TestCase):
    def test_toda_letra_da_tela_existe_na_fonte(self):
        try:
            from fontTools.ttLib import TTFont
        except ImportError:
            self.skipTest("fontTools não instalado")
        import html
        import re
        cmap = TTFont(str(KIT / "componentes" / "fontes" / "fredoka-latin-700-normal.woff2")).getBestCmap()
        ex = KIT / "exemplos" / "agua"
        rot = json.loads((ex / "roteiro.json").read_text())
        textos = [f.get("tela", f["texto"]) for b in rot["blocos"] for f in b["frases"]]
        pagina = re.sub(r"<script.*?</script>|<style.*?</style>", "", (ex / "index.html").read_text(), flags=re.S)
        textos.append(html.unescape(re.sub(r"<[^>]+>", " ", pagina)))
        faltam = sorted({c for t in textos for c in t if not c.isspace() and ord(c) not in cmap})
        self.assertEqual(faltam, [], f"letras sem desenho na Fredoka: {faltam}")


if __name__ == "__main__":
    unittest.main()
