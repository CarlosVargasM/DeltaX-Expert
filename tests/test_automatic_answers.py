import unittest
from expert.session import ExpertSession
class AutomaticAnswerTests(unittest.TestCase):
    def test_private_and_no_duplicates(self):
        def provider(prompt,data):
            if "Evalúa" in prompt: return {"relevant":True,"supported":False,"sufficient":False,"reason":"Missing data"}
            if "turn_id" in prompt:
                return [{"turn_id":0,"question":"Total?","evidence":"Total?"}]
            return {"answer":"No hay datos suficientes","citations":[]}
        s=ExpertSession("budget",provider)
        s.append("Ana","Total?")
        result=s.automatic_answers()
        self.assertEqual(len(result),1)
        self.assertTrue(result[0]["private"])
        self.assertFalse(result[0]["assessment"]["ready"])
        self.assertEqual(s.automatic_answers(),[])
    def test_invalid_limit(self):
        s=ExpertSession("budget",lambda *a:None)
        with self.assertRaises(ValueError): s.automatic_answers(limit=0)
