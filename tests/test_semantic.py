import unittest
from expert.semantic import SemanticIndex, Embeddings
class SemanticTests(unittest.TestCase):
    def test_ranking(self):
        vectors={"revenue":[1,0],"sales":[.9,.1],"weather":[0,1]}
        idx=SemanticIndex(vectors.__getitem__)
        idx.add({"text":"weather","source_file":"a"})
        idx.add({"text":"sales","source_file":"b"})
        self.assertEqual(idx.search("revenue",1)[0]["source_file"],"b")
    def test_invalid_vector(self):
        idx=SemanticIndex(lambda t:[0,0])
        with self.assertRaises(ValueError): idx.add({"text":"x"})
    def test_transport(self):
        e=Embeddings("test",lambda u,k,p:{"data":[{"embedding":[1,2]}]})
        self.assertEqual(e("x"),[1,2])
