"""Validador de afirmações: número na tela sem fonte = falha; cena esquemática sem selo = falha."""
import json
import pathlib
import shutil
import sys
import tempfile
import unittest

KIT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KIT / "ferramentas"))
from validar_afirmacoes import validar  # noqa: E402

AFIRMACOES = """# afirmações
| id | afirmação | na tela | tipo | fonte | conta |
|---|---|---|---|---|---|
| A1 | Os oceanos guardam 96,5% da água | 96,5% | FONTE | https://exemplo.gov/agua | — |
| A2 | Esfera de 273 km | 273 km | CÁLCULO | https://exemplo.gov/tabela | (6V/π)^(1/3) |
"""
STORY = """| # | cena (id) | fala | escala |
|---|---|---|---|
| 0 | `mar` | x | esquemático |
| 1 | `bola` | x | em escala |
"""
HTML = """<html><body><div id="root">
<div id="cena-mar"><div class="selo">esquemático — fora de escala</div><div class="rotulo">96,5% no mar</div></div>
<div id="cena-bola"><div class="selo">em escala</div><div class="rotulo">esfera de 273 km</div></div>
<script>const x = 12345;</script></div></body></html>"""


def roteiro(tela="Os oceanos têm 96,5% da água.", refs=("A1",)):
    return {"id": "t", "blocos": [{"id": "b", "frases": [{"id": "f1", "texto": "fala", "tela": tela, "afirmacoes": list(refs)}]}]}


class TestAfirmacoes(unittest.TestCase):
    def setUp(self):
        self.d = pathlib.Path(tempfile.mkdtemp())
        (self.d / "afirmacoes-e-fontes.md").write_text(AFIRMACOES)
        (self.d / "storyboard.md").write_text(STORY)
        (self.d / "index.html").write_text(HTML)
        (self.d / "roteiro.json").write_text(json.dumps(roteiro()))

    def tearDown(self):
        shutil.rmtree(self.d)

    def test_tudo_certo(self):
        self.assertEqual(validar(self.d), [])

    def test_numero_na_legenda_sem_fonte(self):
        (self.d / "roteiro.json").write_text(json.dumps(roteiro("A Terra tem 71% de água.")))
        erros = validar(self.d)
        self.assertTrue(any("71" in e for e in erros), erros)

    def test_frase_nao_cita_a_afirmacao(self):
        (self.d / "roteiro.json").write_text(json.dumps(roteiro(refs=())))
        self.assertTrue(validar(self.d))

    def test_afirmacao_inexistente(self):
        (self.d / "roteiro.json").write_text(json.dumps(roteiro(refs=("A9",))))
        self.assertTrue(any("A9" in e for e in validar(self.d)))

    def test_numero_na_pagina_sem_fonte(self):
        (self.d / "index.html").write_text(HTML.replace("esfera de 273 km", "esfera de 400 km"))
        erros = validar(self.d)
        self.assertTrue(any("400" in e for e in erros), erros)

    def test_numero_dentro_de_script_nao_conta(self):
        self.assertFalse(any("12345" in e for e in validar(self.d)))

    def test_fonte_sem_url(self):
        (self.d / "afirmacoes-e-fontes.md").write_text(AFIRMACOES.replace("https://exemplo.gov/agua", "livro da escola"))
        self.assertTrue(any("A1" in e and "URL" in e for e in validar(self.d)))

    def test_calculo_sem_conta(self):
        (self.d / "afirmacoes-e-fontes.md").write_text(AFIRMACOES.replace("(6V/π)^(1/3)", "—"))
        self.assertTrue(any("A2" in e and "conta" in e for e in validar(self.d)))

    def test_tipo_invalido(self):
        (self.d / "afirmacoes-e-fontes.md").write_text(AFIRMACOES.replace("| FONTE |", "| ACHO |"))
        self.assertTrue(any("tipo" in e for e in validar(self.d)))

    def test_cena_esquematica_sem_selo(self):
        (self.d / "index.html").write_text(HTML.replace('<div class="selo">esquemático — fora de escala</div>', ""))
        self.assertTrue(any("mar" in e and "selo" in e for e in validar(self.d)))

    def test_cena_em_escala_sem_selo(self):
        (self.d / "index.html").write_text(HTML.replace('<div class="selo">em escala</div>', ""))
        self.assertTrue(any("bola" in e for e in validar(self.d)))

    def test_exemplo_agua_passa(self):
        self.assertEqual(validar(KIT / "exemplos" / "agua"), [])


if __name__ == "__main__":
    unittest.main()
