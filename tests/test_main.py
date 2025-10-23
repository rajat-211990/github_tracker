# tests/test_main.py
import unittest
from src.main import analyze_user_activity

class TestGitHubActivity(unittest.TestCase):
    def test_torvalds(self):
        result = analyze_user_activity("torvalds")
        self.assertEqual(result["status"], 200)
        self.assertIn("summary", result)

    def test_antfu(self):
        result = analyze_user_activity("antfu")
        self.assertEqual(result["status"], 200)

    def test_jakewharton(self):
        result = analyze_user_activity("JakeWharton")
        self.assertEqual(result["status"], 200)

if __name__ == "__main__":
    unittest.main()
