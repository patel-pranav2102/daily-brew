"""Regression tests for configuration, measured usage and honest evaluation."""
import contextlib
import io
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import evaluate
import llm
import pricing

class Configuration(unittest.TestCase):
    def test_rate_limit_retry_honors_wait_and_identifies_client(self):
        import urllib.error
        error = urllib.error.HTTPError("https://example.test", 429, "limited",
                                      {"retry-after": "7"}, io.BytesIO(b'{"error":"rate limit"}'))
        response = unittest.mock.MagicMock()
        response.__enter__.return_value.read.return_value = b'{"ok":true}'
        with patch.object(llm.urllib.request, "urlopen", side_effect=[error, response]) as network:
            with patch.object(llm.time, "sleep") as sleep:
                self.assertEqual(llm._post("https://example.test", {}, {}), {"ok": True})
                sleep.assert_called_once_with(7.0)
                self.assertEqual(network.call_args.args[0].get_header("User-agent"), "BrewBuddy/1.0")

    def test_groq_endpoint_settings_and_reported_usage(self):
        response = {"choices": [{"message": {"content": "Answer"}}],
                    "usage": {"prompt_tokens": 123, "completion_tokens": 27}}
        with patch.object(llm, "PROVIDER", "groq"), patch.dict(os.environ, {"GROQ_API_KEY": "test-only"}):
            with patch.object(llm, "_post", return_value=response) as network:
                self.assertEqual(llm.call_llm("system", "question", model="openai/gpt-oss-20b"), ("Answer", 123, 27))
                url, headers, body = network.call_args.args
                self.assertEqual(url, "https://api.groq.com/openai/v1/chat/completions")
                self.assertEqual(headers["Authorization"], "Bearer test-only")
                self.assertEqual(body["max_completion_tokens"], 1024)
                self.assertEqual(body["reasoning_effort"], "low")
                self.assertFalse(body["include_reasoning"])
                self.assertNotIn("max_tokens", body)
                self.assertEqual(body["messages"][0]["content"], "system")

    def test_gemini_usage_and_header_authentication(self):
        response = {"candidates": [{"content": {"parts": [
            {"text": "internal", "thought": True}, {"text": "Answer"}]}}],
            "usageMetadata": {"promptTokenCount": 123, "candidatesTokenCount": 17, "thoughtsTokenCount": 5}}
        with patch.object(llm, "PROVIDER", "gemini"), patch.dict(os.environ, {"GEMINI_API_KEY": "test-only"}):
            with patch.object(llm, "_post", return_value=response) as network:
                self.assertEqual(llm.call_llm("s", "q", model="gemini-2.5-flash-lite"), ("Answer", 123, 22))
                url, headers, body = network.call_args.args
                self.assertNotIn("test-only", url)
                self.assertEqual(headers["x-goog-api-key"], "test-only")
                self.assertEqual(body["generationConfig"]["maxOutputTokens"], 400)

    def test_gemini_blocked_response_is_clear_error(self):
        with patch.object(llm, "PROVIDER", "gemini"), patch.dict(os.environ, {"GEMINI_API_KEY": "test-only"}):
            with patch.object(llm, "_post", return_value={"promptFeedback": {"blockReason": "SAFETY"}}):
                with self.assertRaisesRegex(RuntimeError, "no answer candidate"):
                    llm.call_llm("s", "q", model="gemini-2.5-flash-lite")

    def test_env_comments_quotes_bom_and_existing_environment(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / ".env"
            path.write_text('LLM_PROVIDER=openai # comment\nTOKEN="abc#def"\nEMPTY=\n', encoding="utf-8-sig")
            with patch.dict(os.environ, {}, clear=True):
                llm._load_dotenv(path)
                self.assertEqual(os.environ["LLM_PROVIDER"], "openai")
                self.assertEqual(os.environ["TOKEN"], "abc#def")
                self.assertEqual(os.environ["EMPTY"], "")
                os.environ["LLM_PROVIDER"] = "mock"
                llm._load_dotenv(path)
                self.assertEqual(os.environ["LLM_PROVIDER"], "mock")

    def test_openai_usage_is_provider_reported(self):
        response = {"choices": [{"message": {"content": "Answer"}}],
                    "usage": {"prompt_tokens": 123, "completion_tokens": 17}}
        with patch.object(llm, "PROVIDER", "openai"), patch.dict(os.environ, {"OPENAI_API_KEY": "test-only"}):
            with patch.object(llm, "_post", return_value=response):
                self.assertEqual(llm.call_llm("system", "question", model="test-model"), ("Answer", 123, 17))

    def test_missing_key_fails_before_network(self):
        with patch.dict(os.environ, {}, clear=True), patch.object(llm, "PROVIDER", "openai"):
            with patch.object(llm, "_post") as network:
                with self.assertRaisesRegex(ValueError, "OPENAI_API_KEY"):
                    llm.call_llm("s", "q", model="test-model")
                network.assert_not_called()

    def test_price_validation(self):
        for value in ("nan", "-1", "infinity", ""):
            with patch.dict(os.environ, {"PRICE_IN_USD_PER_M": value, "PRICE_OUT_USD_PER_M": "1"}):
                with self.assertRaises(ValueError):
                    pricing.get_prices()

class Evaluation(unittest.TestCase):
    def test_interrupted_run_resumes_without_repeating_completed_answers(self):
        cwd = Path.cwd()
        qs = [f"question {i}" for i in range(15)]
        def answer(q):
            return {"question": q, "answer": "fixture", "input_tokens": 10,
                    "output_tokens": 5, "latency_s": 0.1, "route": "llm", "retrieved_ids": []}
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "eval").mkdir()
            try:
                with patch.object(evaluate, "ROOT", root), patch.object(evaluate, "load_inputs", return_value=(qs, dict(enumerate(["expected"] * 15, 1)))), patch.object(evaluate, "inputs_hash", return_value="fixture"):
                    with patch.object(llm, "PROVIDER", "groq"), patch.object(evaluate, "get_prices", return_value=(0.17, 0.36)), patch.object(evaluate, "usd_inr", return_value=88), patch.dict(os.environ, {"PRICE_SOURCE": "fixture", "PRICE_CHECKED_ON": "2026-12-01"}):
                        with patch.object(evaluate.baseline, "answer", side_effect=answer) as base, patch.object(evaluate.optimized, "answer", side_effect=RuntimeError("interrupted")), patch("sys.argv", ["evaluate.py"]):
                            with self.assertRaisesRegex(RuntimeError, "interrupted"):
                                evaluate.main()
                            self.assertEqual(base.call_count, 1)
                        checkpoint = evaluate.read_json(root / "results_checkpoint.json")
                        self.assertEqual(len(checkpoint["results"]["baseline"]), 1)
                        with patch.object(evaluate.baseline, "answer", side_effect=answer) as base, patch.object(evaluate.optimized, "answer", side_effect=answer) as opt, patch("sys.argv", ["evaluate.py", "--resume"]):
                            evaluate.main()
                            self.assertEqual(base.call_count, 14)
                            self.assertEqual(opt.call_count, 15)
                        self.assertFalse((root / "results_checkpoint.json").exists())
                        self.assertTrue(evaluate.read_json(root / "results_metadata.json")["resumed"])
            finally:
                os.chdir(cwd)

    def test_cost_averages_include_zero_call_routes(self):
        rows = [{"input_tokens": 1000, "output_tokens": 100, "latency_s": 2},
                {"input_tokens": 0, "output_tokens": 0, "latency_s": 0, "llm_called": False}]
        s = evaluate.summarize(rows, [True, None], (0.15, 0.6), 88)
        self.assertAlmostEqual(s["cost"], 9.24)
        self.assertEqual((s["calls"], s["good"], s["pending"]), (1, 1, 1))

    def test_grades_reject_wrong_run_length_and_numeric_booleans(self):
        cases = [
            {"run_id": "old", "baseline": [True], "optimized": [False]},
            {"run_id": "new", "baseline": [], "optimized": [False]},
            {"run_id": "new", "baseline": [1], "optimized": [False]},
        ]
        for grades in cases:
            with self.assertRaises(ValueError):
                evaluate.validate_grades(grades, 1, "new")

    def test_results_reject_wrong_question_or_invalid_usage(self):
        good = {"question": "q", "answer": "a", "input_tokens": 1, "output_tokens": 2, "latency_s": 0.1}
        evaluate.validate_results([good], ["q"])
        for change in ({"question": "other"}, {"answer": ""}, {"input_tokens": -1}, {"output_tokens": 1.5}, {"latency_s": float("nan")}):
            with self.assertRaises(ValueError):
                evaluate.validate_results([{**good, **change}], ["q"])

    def test_missing_reuse_results_never_call_provider(self):
        cwd = Path.cwd()
        with tempfile.TemporaryDirectory() as directory:
            try:
                with patch.object(evaluate, "ROOT", Path(directory)), patch.object(evaluate, "load_inputs", return_value=(["q"], {1: "expected"})):
                    with patch("sys.argv", ["evaluate.py", "--reuse"]), patch.object(llm, "_post") as network:
                        with self.assertRaises(FileNotFoundError):
                            evaluate.main()
                        network.assert_not_called()
            finally:
                os.chdir(cwd)

    def test_mock_cannot_publish_readme(self):
        with patch("sys.argv", ["evaluate.py", "--mock", "--write-readme"]):
            with self.assertRaisesRegex(ValueError, "Publish only"):
                evaluate.main()

    def test_saved_run_grading_and_readme_publication(self):
        # Synthetic adapter responses exercise publishing; never submission evidence.
        cwd = Path.cwd()
        qs = [f"question {i}" for i in range(15)]
        def answer(q):
            return {"question": q, "answer": "fixture", "input_tokens": 100,
                    "output_tokens": 10, "latency_s": 0.1,
                    "route": "llm", "retrieved_ids": ["kb-001"]}
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "eval").mkdir()
            (root / "README.md").write_text("Before\n<!-- RESULTS:START -->\npending\n<!-- RESULTS:END -->\nAfter", encoding="utf-8")
            try:
                with patch.object(evaluate, "ROOT", root), patch.object(evaluate, "load_inputs", return_value=(qs, dict(enumerate(["expected"] * 15, 1)))), patch.object(evaluate, "inputs_hash", return_value="fixture"):
                    with patch.object(llm, "PROVIDER", "openai"), patch.object(evaluate, "get_prices", return_value=(0.15, 0.60)), patch.object(evaluate, "usd_inr", return_value=88), patch.dict(os.environ, {"PRICE_SOURCE": "fixture", "PRICE_CHECKED_ON": "2026-12-01"}):
                        with patch.object(evaluate.baseline, "answer", side_effect=answer), patch.object(evaluate.optimized, "answer", side_effect=answer), patch("sys.argv", ["evaluate.py"]):
                            evaluate.main()
                    grades = evaluate.read_json(root / "eval/grades.json")
                    grades.update(baseline=[True] * 15, optimized=[True] * 15)
                    evaluate.write_json(root / "eval/grades.json", grades)
                    with patch("sys.argv", ["evaluate.py", "--reuse", "--write-readme"]), patch.object(llm, "_post") as network:
                        evaluate.main()
                        network.assert_not_called()
                    text = (root / "README.md").read_text(encoding="utf-8")
                    self.assertIn("15/15", text)
                    self.assertIn("1.8480", text)
                    self.assertTrue(text.startswith("Before"))
                    self.assertTrue(text.endswith("After"))
                    changed = evaluate.read_json(root / "results_baseline.json")
                    changed[0]["answer"] = "modified"
                    evaluate.write_json(root / "results_baseline.json", changed)
                    with patch("sys.argv", ["evaluate.py", "--reuse"]):
                        with self.assertRaisesRegex(ValueError, "changed since recording"):
                            evaluate.main()
            finally:
                os.chdir(cwd)

if __name__ == "__main__":
    unittest.main()
