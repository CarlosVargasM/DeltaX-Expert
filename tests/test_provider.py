import unittest
from expert.provider import OpenAIProvider
class ProviderTests(unittest.TestCase):
    def test_transport(self):
        def fake(url,key,payload):
            self.assertEqual(key,"test")
            self.assertFalse(payload["store"])
            self.assertEqual(payload["instructions"],"test")
            return {"status":"completed","output":[{"type":"message","content":[{"type":"output_text","text":"ok"}]}]}
        self.assertEqual(OpenAIProvider(key="test",transport=fake)("test",{"text":"hola"}),"ok")
    def test_incomplete(self):
        p=OpenAIProvider(key="test",transport=lambda *a:{"status":"incomplete"})
        with self.assertRaises(ValueError): p("test",{})
