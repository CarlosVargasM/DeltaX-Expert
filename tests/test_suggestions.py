import unittest
from expert.suggestions import Suggestions, parse_suggestions

class SuggestionsTests(unittest.TestCase):
    def test_parse(self):
        t,c,q=parse_suggestions('prefix {"topic":" Café ","context":" A ","questions":[" Qué tal ","qué  tal",null,"", "B","C","D","E"]} suffix')
        self.assertEqual((t,c,q),("Café","A",["Qué tal","B","C","D","E"]))
    def test_no_truncation(self):
        topic="T"*61; context="C"*501; question="Q"*141
        self.assertEqual(parse_suggestions({"topic":topic,"context":context,"questions":[question]}),(topic,context,[question]))
    def test_stable_and_consumed(self):
        s=Suggestions()
        a=s.update({"questions":["A","B"]})
        b=s.update({"questions":["a","C"]})
        i=next(iter(a))
        self.assertEqual(b[i],"a")
        s.consume(i)
        self.assertNotIn("A",s.update({"questions":["A"]}).values())
    def test_invalid(self):
        with self.assertRaises(ValueError): parse_suggestions("{}")
    def test_refresh(self):
        s=Suggestions()
        self.assertEqual(list(s.refresh(lambda p,d: {"questions":["¿Cuánto?"]},[]).values()),["¿Cuánto?"])
