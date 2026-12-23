import unittest
from expert.session import ExpertSession
class AssessmentTests(unittest.TestCase):
    def test_insufficient(self):
        s=ExpertSession("budget",lambda *a:{"relevant":True,"supported":False,"sufficient":False,"reason":"Missing data"})
        self.assertFalse(s.assess_answer("Total?",{"answer":"100"})["ready"])
    def test_supported(self):
        s=ExpertSession("budget",lambda *a:{"relevant":True,"supported":True,"sufficient":True,"reason":"Supported"})
        self.assertTrue(s.assess_answer("Total?",{"answer":"100"})["ready"])
    def test_invalid(self):
        s=ExpertSession("budget",lambda *a:{"relevant":"yes"})
        with self.assertRaises(ValueError): s.assess_answer("Total?",{})
