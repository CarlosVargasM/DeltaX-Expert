import unittest
from expert.meeting import MeetingContext
from expert.session import ExpertSession

class ContextLimits(unittest.TestCase):
    def test_long_context(self):
        m=MeetingContext("test")
        content="a"*25001
        m.append("Ana",content)
        def provider(prompt,data):
            self.assertEqual(data["turns"][0]["text"],content)
            return "summary"
        self.assertEqual(m.analyze(provider),"summary")
    def test_all_questions(self):
        def provider(prompt,data):
            if "Evalúa" in prompt:
                return dict(relevant=True,supported=True,sufficient=True,reason="")
            if "turn_id" in prompt:
                return [dict(turn_id=i,question=f"Q{i}?",evidence=f"Q{i}?") for i in range(6)]
            return dict(answer="answer",citations=[])
        s=ExpertSession("test",provider)
        for i in range(6): s.append("Ana",f"Q{i}?")
        self.assertEqual(len(s.automatic_answers()),6)
        self.assertEqual(s.automatic_answers(),[])
