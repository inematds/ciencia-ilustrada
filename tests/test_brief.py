"""Validação do brief (passo 1)."""
import copy
import pathlib
import sys
import unittest

import yaml

KIT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KIT / "ferramentas"))
from validar_brief import validar  # noqa: E402

EXEMPLO = yaml.safe_load((KIT / "exemplos" / "agua" / "brief.yaml").read_text())


class TestBrief(unittest.TestCase):
    def mudar(self, **k):
        b = copy.deepcopy(EXEMPLO)
        for chave, valor in k.items():
            if valor is None:
                b.pop(chave, None)
            else:
                b[chave] = valor
        return validar(b)

    def test_exemplo_passa(self):
        self.assertEqual(validar(EXEMPLO), [])

    def test_falta_pergunta(self):
        self.assertTrue(any("pergunta" in e for e in self.mudar(pergunta=None)))

    def test_formato_invalido(self):
        self.assertTrue(any("formato" in e for e in self.mudar(formato="4:3")))

    def test_9_16_e_ambos_valem(self):
        self.assertEqual(self.mudar(formato="9:16"), [])
        self.assertEqual(self.mudar(formato="ambos"), [])

    def test_so_legenda_nao_pede_voz(self):
        self.assertEqual(self.mudar(audio="legenda", voz=None), [])

    def test_voz_sem_nome(self):
        self.assertTrue(any("voz" in e for e in self.mudar(audio="voz", voz=None)))

    def test_duracao_fora(self):
        self.assertTrue(any("duracao" in e for e in self.mudar(duracao_s=600)))
        self.assertTrue(any("duracao" in e for e in self.mudar(duracao_s="um minuto")))

    def test_chamada_incompleta(self):
        b = copy.deepcopy(EXEMPLO)
        del b["chamada"]["nucleo"]
        self.assertTrue(any("chamada.nucleo" in e for e in validar(b)))

    def test_cta_sem_inema(self):
        self.assertTrue(any("cta" in e for e in self.mudar(cta="assine o canal")))

    def test_cta_pedindo_comentario(self):
        self.assertTrue(any("comentário" in e for e in self.mudar(cta="comente AGUA e grátis no inema.club")))

    def test_palavra_proibida(self):
        self.assertTrue(any("morte" in e for e in self.mudar(publico="quem pensa na morte das estrelas")))

    def test_brief_vazio(self):
        self.assertTrue(validar(None))


if __name__ == "__main__":
    unittest.main()
