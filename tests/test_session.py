import unittest
from expert.session import ExpertSession
class SessionTests(unittest.TestCase):
    def test_answer(self):
        s=ExpertSession("budget",lambda p,d: {"answer":"100","citations":[1]})
        s.append("Ana","Budget?")
        chunks=[dict(source_type="file",source_file="budget.csv",chunk_index=0,text="100")]
        self.assertEqual(s.answer("Budget?",chunks)["answer"],"100")
    def test_invalid_reference(self):
        s=ExpertSession("budget",lambda p,d: {"answer":"100","citations":[2]})
        with self.assertRaises(ValueError): s.answer("Budget?")
