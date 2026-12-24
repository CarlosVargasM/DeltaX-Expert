import tempfile
import unittest
from pathlib import Path
from expert.context import extract

class FormatTests(unittest.TestCase):
    def test_text_formats(self):
        with tempfile.TemporaryDirectory() as d:
            for ext in ("md","markdown","log","rst","yaml","yml","xml","txt"):
                with self.subTest(ext=ext):
                    p=Path(d)/("input."+ext)
                    p.write_text("Información",encoding="utf-8")
                    self.assertEqual(extract(p),"Información")
    def test_structured_formats(self):
        with tempfile.TemporaryDirectory() as d:
            for ext,content,expected in [
                ("json",'{"name":"DeltaX"}',"DeltaX"),
                ("tsv","a\tb\n","a | b"),
                ("html","<p>DeltaX</p><script>hidden()</script>","DeltaX"),
                ("htm","<style>hidden</style><p>DeltaX</p>","DeltaX")
            ]:
                with self.subTest(ext=ext):
                    p=Path(d)/("input."+ext)
                    p.write_text(content,encoding="utf-8")
                    result=extract(p)
                    self.assertIn(expected,result)
                    self.assertNotIn("hidden",result)
