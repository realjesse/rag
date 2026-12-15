import json
import os
import unittest
from unittest.mock import patch

import httpx

from backend.generation import GenerationError, generate_answer


class GenerationTests(unittest.TestCase):
    @patch.dict(
        os.environ,
        {"LLAMA_CPP_BASE_URL": "http://localhost:9000/v1/", "LLAMA_CPP_MODEL": "local"},
        clear=True,
    )
    @patch("backend.generation.llama_cpp.httpx.post")
    def test_local_chat(self, post):
        post.return_value.json.return_value = {
            "choices": [{"message": {"content": " Paris [1] "}}]
        }
        answer = generate_answer("Capital?", [{"text": "Paris", "metadata": {}}])
        self.assertEqual(answer, "Paris [1]")
        self.assertEqual(
            post.call_args.args[0], "http://localhost:9000/v1/chat/completions"
        )
        payload = post.call_args.kwargs["json"]
        self.assertEqual(payload["model"], "local")
        self.assertEqual(
            json.loads(payload["messages"][1]["content"]),
            {"question": "Capital?", "passages": [{"number": 1, "text": "Paris"}]},
        )

    @patch("backend.generation.llama_cpp.httpx.post")
    def test_server_errors(self, post):
        post.return_value.json.return_value = {"choices": []}
        with self.assertRaises(GenerationError):
            generate_answer("Capital?", [])
        post.side_effect = httpx.ConnectError("offline")
        with self.assertRaises(GenerationError):
            generate_answer("Capital?", [])
