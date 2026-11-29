"""Conferência do MP4: aceita o vídeo certo e recusa os errados (gerados na hora com ffmpeg, sem render)."""
import json
import pathlib
import shutil
import subprocess
import sys
import tempfile
import unittest

KIT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KIT / "ferramentas"))
import conferir  # noqa: E402


def ff(*args):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *args], check=True)


class TestConferirMP4(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d = pathlib.Path(tempfile.mkdtemp())
        d = cls.d
        ff("-f", "lavfi", "-i", "sine=f=330:d=3:r=48000", "-af", "volume=0.3", str(d / "tom.wav"))
        ff("-i", str(d / "tom.wav"), "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", str(d / "tom14.wav"))
        video = ["-f", "lavfi", "-i", "testsrc2=s=1920x1080:r=30:d=3"]
        enc = ["-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p"]
        ff(*video, "-i", str(d / "tom14.wav"), *enc, "-c:a", "aac", "-shortest", str(d / "bom.mp4"))
        ff(*video, *enc, "-an", str(d / "mudo.mp4"))
        ff("-f", "lavfi", "-i", "testsrc2=s=1920x1080:r=25:d=3", "-i", str(d / "tom14.wav"), *enc, "-c:a", "aac", "-shortest", str(d / "fps25.mp4"))
        ff("-f", "lavfi", "-i", "testsrc2=s=1280x720:r=30:d=3", "-i", str(d / "tom14.wav"), *enc, "-c:a", "aac", "-shortest", str(d / "720p.mp4"))
        ff(*video, "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", *enc, "-c:a", "aac", "-t", "3", str(d / "silencio.mp4"))
        ff(*video, "-i", str(d / "tom.wav"), "-af", "volume=6", *enc, "-c:a", "aac", "-shortest", str(d / "alto.mp4"))

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.d)

    def ok(self, nome, dur=3.0, **k):
        return conferir.conferir(self.d / nome, dur, **k)

    def test_bom_passa(self):
        r = self.ok("bom.mp4")
        self.assertTrue(all(v["ok"] for v in r.values()), r)

    def test_sem_audio(self):
        r = self.ok("mudo.mp4")
        self.assertFalse(r["audio"]["ok"])

    def test_fps_errado(self):
        self.assertFalse(self.ok("fps25.mp4")["fps"]["ok"])

    def test_resolucao_errada(self):
        self.assertFalse(self.ok("720p.mp4")["resolucao"]["ok"])

    def test_9_16_pede_outra_resolucao(self):
        self.assertFalse(self.ok("bom.mp4", largura=1080, altura=1920)["resolucao"]["ok"])

    def test_silencio(self):
        r = self.ok("silencio.mp4")
        self.assertFalse(r["audio"]["ok"])

    def test_alto_demais(self):
        self.assertFalse(self.ok("alto.mp4")["loudness"]["ok"])

    def test_duracao_errada(self):
        self.assertFalse(self.ok("bom.mp4", dur=10.0)["duracao"]["ok"])

    def test_arquivo_invalido(self):
        (self.d / "lixo.mp4").write_text("não é vídeo")
        r = self.ok("lixo.mp4")
        self.assertFalse(r["arquivo"]["ok"])


class TestProjeto(unittest.TestCase):
    def setUp(self):
        self.d = pathlib.Path(tempfile.mkdtemp())
        (self.d / "lib").mkdir()
        (self.d / "lib" / "a.js").write_text("//")
        (self.d / "estilo.css").write_text("@font-face { src: url('fontes/x.woff2'); }")

    def tearDown(self):
        shutil.rmtree(self.d)

    def test_asset_faltando(self):
        (self.d / "index.html").write_text('<script src="lib/a.js"></script><link rel="stylesheet" href="estilo.css"><audio src="audio/final.wav"></audio>')
        falt = conferir.assets(self.d)
        self.assertIn("audio/final.wav", falt)
        self.assertIn("fontes/x.woff2", falt)
        self.assertNotIn("lib/a.js", falt)

    def test_script_da_internet(self):
        (self.d / "index.html").write_text('<script src="https://cdn.exemplo.com/gsap.min.js"></script>')
        self.assertTrue(any("internet" in f for f in conferir.assets(self.d)))

    def test_arquivo_fora_da_pasta(self):
        (self.d / "index.html").write_text('<script src="../fora.js"></script>')
        self.assertTrue(any("fora da pasta" in f for f in conferir.assets(self.d)))

    def test_area_segura(self):
        dentro = {"texto": "legenda", "legenda": True, "x0": 400, "y0": 860, "x1": 1500, "y1": 960}
        fora = {"texto": "legenda baixa", "legenda": True, "x0": 400, "y0": 900, "x1": 1500, "y1": 1000}
        rotulo_borda = {"texto": "rótulo", "legenda": False, "x0": 1700, "y0": 100, "x1": 1900, "y1": 160}
        self.assertEqual(conferir.area_segura([dentro], 1920, 1080), [])
        self.assertEqual(len(conferir.area_segura([fora, rotulo_borda], 1920, 1080)), 2)


class TestExemplo(unittest.TestCase):
    def test_demo_agua_conferida(self):
        c = json.loads((KIT / "exemplos" / "agua" / "final" / "conferencia.json").read_text())
        self.assertTrue(c["pronto"])
        self.assertEqual(set(c["itens"]), {"duracao", "resolucao", "fps", "audio", "loudness", "assets", "leitura", "area_segura"})

    def test_demo_agua_assets(self):
        self.assertEqual(conferir.assets(KIT / "exemplos" / "agua"), [])


if __name__ == "__main__":
    unittest.main()
