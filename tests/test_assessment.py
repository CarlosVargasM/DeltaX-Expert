import unittest
from expert.session import ExpertSession
class AssessmentTests(unittest.TestCase):
    def test_insufficient(self):
        s=ExpertSession("budget",lambda *a:{"relevant":True,"supported":False,"sufficient":False,"reason":"Missing data"})
        result=s.assess_answer("Total?",{"answer":"100"})
        self.assertFalse(result["ready"])
        self.assertIn("Missing data",result["warning"])
    def test_supported(self):
        s=ExpertSession("budget",lambda *a:{"relevant":True,"supported":True,"sufficient":True,"reason":"Supported"})
        result=s.assess_answer("Total?",{"answer":"100"})
        self.assertTrue(result["ready"])
        self.assertEqual(result["warning"],"")
    def test_invalid(self):
        s=ExpertSession("budget",lambda *a:{"relevant":"yes"})
        with self.assertRaises(ValueError): s.assess_answer("Total?",{})
