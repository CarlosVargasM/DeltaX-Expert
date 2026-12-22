import unittest
from tempfile import TemporaryDirectory
from pathlib import Path
from expert.context import MeetingProfile
from expert.results import Table,compare,calculate,indicator,chart,export
class Core(unittest.TestCase):
    def test_calculations(self):
        self.assertEqual(calculate(4,"+",2),6)
        self.assertEqual(compare(["A"],[1],[3]).rows[0][-1],2)
        self.assertEqual(indicator(5,10)["ratio"],0.5)
        self.assertIsNone(indicator(5,0)["ratio"])
    def test_documents(self):
        with TemporaryDirectory() as tmp:
            p=Path(tmp); profile=MeetingProfile("Test")
            for ext in ("docx","xlsx","pptx","pdf"):
                f=p/("test."+ext)
                export(Table(["Concepto","Valor"],[["Prueba",42]]),f)
                self.assertIn("Prueba",profile.load(f))
            for ext in ("txt","csv"):
                f=p/("test."+ext); f.write_text("Prueba,42",encoding="utf-8")
                self.assertIn("Prueba",profile.load(f))
            chart(["A"],[42],p/"chart.png")
            self.assertGreater((p/"chart.png").stat().st_size,0)
if __name__=="__main__": unittest.main()
