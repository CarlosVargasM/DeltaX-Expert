import unittest
from expert.assistance_profiles import build_profile, PROFILES
class ProfileTests(unittest.TestCase):
    def test_profiles(self):
        for p in PROFILES:
            self.assertIn("No inventes",build_profile(p))
    def test_language(self):
        self.assertIn("inglés",build_profile("meeting","en"))
    def test_invalid(self):
        with self.assertRaises(ValueError): build_profile("unknown")

    def test_added_profiles(self):
        self.assertIn("estudiar",build_profile("exam"))
        self.assertIn("experiencia real",build_profile("interview"))
