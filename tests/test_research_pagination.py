import unittest
from unittest.mock import patch
from expert import research

class PaginationTests(unittest.TestCase):
    def test_all_pages(self):
        for fn, key in [(research.drive, "files"), (research.gmail, "messages")]:
            with self.subTest(key=key), patch.object(research, "request", side_effect=[
                {key: [{"id": str(i)} for i in range(100)], "nextPageToken": "next"},
                {key: [{"id": "100"}]}
            ]) as request:
                result = fn("test", "query")
                self.assertEqual(len(result[key]), 101)
                self.assertNotIn("nextPageToken", result)
                self.assertIn("pageToken=next", request.call_args.args[0])
    def test_repeated_token(self):
        with patch.object(research, "request", return_value={"files": [], "nextPageToken": "same"}):
            with self.assertRaises(RuntimeError):
                research.drive("test")
