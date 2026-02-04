import sys
import os
import unittest
from unittest.mock import MagicMock, patch
import json

# Add parent dir to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from google_antigravity import Client

class TestAntigravityClient(unittest.TestCase):
    def setUp(self):
        # Create a dummy credentials file
        self.creds_file = "dummy_creds.json"
        with open(self.creds_file, "w") as f:
            json.dump({
                "tokens": {"access_token": "fake_token", "refresh_token": "fake_refresh"},
                "project_id": "test-project"
            }, f)

    def tearDown(self):
        if os.path.exists(self.creds_file):
            os.remove(self.creds_file)

    @patch('requests.Session.post')
    def test_generate_content(self, mock_post):
        # Mock the response stream
        mock_response = MagicMock()
        mock_response.status_code = 200
        
        # Simulate Gemini-style streaming response chunks
        chunk1 = json.dumps({"candidates": [{"content": {"parts": [{"text": "Hello"}]}}]})
        chunk2 = json.dumps({"candidates": [{"content": {"parts": [{"text": " world"}]}}]})
        
        # iter_lines needs bytes
        mock_response.iter_lines.return_value = [
            f"data: {chunk1}".encode('utf-8'),
            f"data: {chunk2}".encode('utf-8')
        ]
        
        mock_post.return_value = mock_response

        # Initialize client with dummy creds
        client = Client(credentials_file=self.creds_file)
        
        # Run generation
        chunks = list(client.generate_content("Hi"))
        
        # Verify
        self.assertEqual("".join(chunks), "Hello world")
        print("\n✅ Mock Test Passed: Client successfully processed stream chunks.")

if __name__ == '__main__':
    unittest.main()
