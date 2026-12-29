"""Pruebas con red bloqueada y respuestas simuladas. No necesitan credenciales."""
import io
import tempfile
import unittest
from contextlib import redirect_stdout, redirect_stderr
from pathlib import Path
from unittest.mock import patch

import piloto as p


class Pruebas(unittest.TestCase):
    def setUp(self):
        bloqueo = patch.object(p.http.client, "HTTPSConnection", side_effect=AssertionError("Red bloqueada"))
        self.red = bloqueo.start()
        self.addCleanup(bloqueo.stop)
        self.guion = p.cargar(p.GUION)
        self.voces = p.cargar("voces.json")
        self.config = p.cargar("config.json")

    def plan(self):
        return p.preparar(self.guion, self.voces, self.config)

    def test_sin_red(self):
        with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            p.main([])
            p.main(["--entrada", "9"])
            for args in [["--generar"], ["--autorizar-creditos"], ["--generar", "--autorizar-creditos"],
                         ["--entrada", "10"], ["--generar", "--entrada", "1"]]:
                with self.assertRaises(SystemExit):
                    p.main(args)
        self.red.assert_not_called()

    def test_ajustes(self):
        plan = self.plan()
        self.assertEqual(len(plan), 9)
        for t in plan:
            body = t["body"]
            self.assertEqual(body["model_id"], "eleven_v4")
            self.assertNotIn("language_code", body)
            if t["numero"] < 9:
                self.assertIn("/text-to-speech/" + self.voces["narrador"]["voice_id"], t["ruta"])
                self.assertEqual(body["voice_settings"], {"stability": 0.5, "similarity_boost": 0.75})
            else:
                self.assertIn("/text-to-dialogue?", t["ruta"])
                self.assertEqual(body["settings"], {"stability": 0.5, "similarity": 0.75})
                self.assertEqual([x["voice_id"] for x in body["inputs"]],
                                 [self.voces[k]["voice_id"] for k in ["narrador","ichtaca"]]*4
                                 + [self.voces["narrador"]["voice_id"]])
                self.assertIn("¿Lo dice por vosotros?", body["inputs"][6]["text"])
                self.assertTrue(body["inputs"][7]["text"].startswith("Confío en vosotros"))

    def test_texto_incompleto(self):
        self.guion["items"][8]["segments"][3]["text"] = "Prueba"
        with self.assertRaises(ValueError):
            self.plan()

    def test_falta_voz(self):
        del self.voces["ichtaca"]
        with self.assertRaisesRegex(ValueError, "ichtaca"):
            self.plan()

    def test_no_repetir(self):
        with tempfile.TemporaryDirectory() as carpeta, redirect_stdout(io.StringIO()):
            destino = Path(carpeta)
            plan = self.plan()
            with patch.object(p, "solicitar", return_value=b"ID3"+bytes(2048)) as simulado:
                p.generar(plan, destino, "simulada")
                p.generar(plan, destino, "simulada")
                self.assertEqual(simulado.call_count, 9)
                self.assertEqual(len(list(destino.rglob("*.mp3"))), 9)

    def test_respuesta_incierta(self):
        with tempfile.TemporaryDirectory() as carpeta, redirect_stdout(io.StringIO()):
            destino = Path(carpeta)
            with patch.object(p, "solicitar", side_effect=TimeoutError) as simulado:
                with self.assertRaises(TimeoutError):
                    p.generar(self.plan(), destino, "simulada")
                p.generar(self.plan()[:1], destino, "simulada")
                self.assertEqual(simulado.call_count, 1)
                self.assertFalse(list(destino.rglob("*.mp3")))


if __name__ == "__main__":
    unittest.main()

