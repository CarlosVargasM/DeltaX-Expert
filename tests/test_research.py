import unittest
from datetime import date
from tempfile import TemporaryDirectory
from pathlib import Path
from expert.research import *
class Research(unittest.TestCase):
    def test_index(self):
        a=Source("CAF","https://caf.com/a","finanzas climáticas","2025-01-01")
        b=Source("Otro","https://example.org/b","finanzas climáticas")
        idx=Index();idx.add(a);idx.add(b)
        self.assertEqual(len(idx.search("climáticas")),2)
        self.assertEqual(prioritize([b,a],["caf.com"])[0],a)
        self.assertTrue(stale(a,today=date(2026,12,22)))
        self.assertIsNone(stale(b))
        self.assertEqual(crosscheck("finanzas",[a,b])["distinct_hosts"],2)
        self.assertIn(a.url,referenced_answer([a]))
        self.assertEqual(contrast([a],[b],"finanzas")["context"],[a])
    def test_permission(self):
        with TemporaryDirectory() as tmp:
            p=Path(tmp)/"a.txt";p.write_text("test")
            q=Path(tmp)/"b.txt"
            with self.assertRaises(PermissionError):share_local(p,q)
            self.assertFalse(q.exists())
            share_local(p,q,True)
            self.assertEqual(q.read_text(),"test")
