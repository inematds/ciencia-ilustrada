"""Tempo de leitura, relógio sem voz e cortes da legenda."""
import json
import pathlib
import re
import sys
import unittest

KIT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KIT / "ferramentas"))
from leitura import precisa, tempos_sem_voz  # noqa: E402
import montar  # noqa: E402

ROT = json.loads((KIT / "exemplos" / "agua" / "roteiro.json").read_text())


class TestPrecisa(unittest.TestCase):
    def test_minimo(self):
        self.assertEqual(precisa("rio"), 1.5)

    def test_por_palavras(self):
        # 10 palavras curtas: 1 + 10 × 0,3 = 4,0 s
        self.assertAlmostEqual(precisa("a b c d e f g h i j"), 4.0)

    def test_por_letras(self):
        # 1 palavra de 45 letras: 1 + 45/15 = 4,0 s
        self.assertAlmostEqual(precisa("x" * 45), 4.0)

    def test_vazio(self):
        self.assertEqual(precisa("   "), 0.0)

    def test_igual_ao_checar_leitura(self):
        # mesma regra do checar-leitura.mjs (que mediu 2,50 s para este rótulo no exemplo)
        self.assertAlmostEqual(precisa("96,5% de toda a água"), 2.5)


class TestSemVoz(unittest.TestCase):
    def test_cada_frase_dura_o_tempo_de_ler(self):
        tv = tempos_sem_voz(ROT)
        rot = {f["id"]: f for b in ROT["blocos"] for f in b["frases"]}
        for f in tv["frases"]:
            self.assertGreaterEqual(f["fim"] - f["inicio"] + 1e-6, precisa(rot[f["id"]]["tela"]))
        self.assertIsNone(tv["voz"])

    def test_montar_sem_voz(self):
        d = montar.montar(ROT, tempos_sem_voz(ROT), 0.6, 3.0)
        self.assertFalse(d["com_voz"])
        self.assertTrue(d["legenda"])
        self.assertGreater(d["fim"], 30)
        # legenda em ordem e sem sobrepor
        for a, b in zip(d["legenda"], d["legenda"][1:]):
            self.assertLessEqual(a["de"], b["de"])
            self.assertLessEqual(a["ate"], b["de"] + 1e-6)


class TestLegenda(unittest.TestCase):
    def pal(self, texto, dur=0.3):
        return [{"texto": w, "inicio": i * dur, "fim": (i + 1) * dur} for i, w in enumerate(texto.split())]

    def test_cabe_no_limite(self):
        for g in montar.agrupar(self.pal("Agora junte toda a água da Terra numa bola só: mar, gelo, rios, subsolo e o vapor do ar.")):
            self.assertLessEqual(len(" ".join(x["texto"] for x in g)), montar.MAX_LETRAS)

    def test_nao_termina_em_palavra_fraca(self):
        gs = montar.agrupar(self.pal("É dela que sai a água do seu copo e da sua casa inteira."))
        for g in gs[:-1]:
            self.assertNotIn(g[-1]["texto"].lower(), montar.FRACAS)

    def test_ponto_final_quebra(self):
        gs = montar.agrupar(self.pal("Comece pelo seu copo. Ele vem da torneira de casa."))
        self.assertTrue(any(g[-1]["texto"] == "copo." for g in gs))

    def test_frase_sem_legenda(self):
        tv = tempos_sem_voz(ROT)
        d = montar.montar(ROT, tv, 0.6, 3.0)
        self.assertFalse(any(g["frase"] == "abre" for g in d["legenda"]))

    def test_numero_por_extenso_vira_algarismo(self):
        d = json.loads((KIT / "exemplos" / "agua" / "tempos-final.json").read_text())
        txt = " ".join(g["texto"] for g in d["legenda"])
        self.assertIn("96,5%", txt)
        self.assertIn("1.385 km", txt)
        self.assertNotRegex(txt, re.compile("noventa"))


if __name__ == "__main__":
    unittest.main()
