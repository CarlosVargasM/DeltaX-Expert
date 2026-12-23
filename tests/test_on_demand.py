import unittest
from expert.session import ExpertSession
class OnDemandTests(unittest.TestCase):
    def test_without_detected_question(self):
        s=ExpertSession("budget",lambda p,d: {"relevant":True,"supported":False,"sufficient":False,"reason":"Missing data"} if "Evalúa" in p else {"answer":"No hay datos","citations":[]})
        result=s.answer_on_demand("  Total?  ")
        self.assertEqual(result["question"],"Total?")
        self.assertTrue(result["private"])
        self.assertFalse(result["assessment"]["ready"])
        self.assertEqual(result["draft"]["answer"],"No hay datos")
    def test_empty(self):
        s=ExpertSession("budget",lambda *a:None)
        with self.assertRaises(ValueError): s.answer_on_demand(" ")
