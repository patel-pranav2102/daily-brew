"""Offline tests (mock LLM). Run from repo root:  python -m unittest discover -s tests -v"""
import os, sys, unittest
from pathlib import Path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ["LLM_PROVIDER"] = "mock"
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import baseline, optimized
from retrieval import load_entries, retrieve


def ids(q):
    return [e["id"] for e, _ in retrieve(q)]


class KB(unittest.TestCase):
    def test_kb_size_and_unique_ids(self):
        e = load_entries()
        self.assertGreaterEqual(len(e), 15)
        self.assertLessEqual(len(e), 20)
        self.assertEqual(len({x["id"] for x in e}), len(e))

    def test_question_set_size(self):
        self.assertEqual(len(Path("eval/questions.txt").read_text(encoding="utf-8").splitlines()), 15)


class Retrieval(unittest.TestCase):
    def test_storage(self):
        self.assertEqual(ids("How long does the cold brew last after opening?")[0], "kb-001")

    def test_hinglish_storage(self):
        self.assertEqual(ids("Cold brew kitne din chalega?")[0], "kb-001")

    def test_hinglish_brewing(self):
        self.assertEqual(ids("Cold brew ghar pe kaise banaye?")[0], "kb-002")

    def test_medical_always_includes_safety(self):
        for q in ("Is it okay to drink coffee during pregnancy?", "I have a heart condition, can I drink this daily?"):
            self.assertEqual(ids(q)[0], "kb-003", q)

    def test_off_topic_gets_nothing(self):
        self.assertEqual(ids("Who won the IPL this year?"), [])


class Routing(unittest.TestCase):
    def setUp(self):
        optimized.clear_cache()

    def test_medical_question_is_not_hidden_by_order_handoff(self):
        result = optimized.answer("Where is my order? Can I drink this during pregnancy?")
        self.assertEqual(result["route"], "llm")
        self.assertIn("kb-003", result["retrieved_ids"])

    def route(self, q):
        return optimized.answer(q)["route"]

    def test_order_status_skips_llm(self):
        for q in ("My order hasn't arrived.", "Where is my order?", "Mera order kahan hai?",
                  "I never received my coffee, order DB10231"):
            r = optimized.answer(q)
            self.assertEqual(r["route"], "order_handoff", q)
            self.assertEqual(r["input_tokens"], 0)

    def test_info_questions_are_not_order_status(self):
        for q in ("How long does delivery take to Bangalore?", "Can I cancel my order after it has shipped?",
                  "Do you have a discount code for my first order?"):
            self.assertEqual(self.route(q), "policy", q)

    def test_off_topic_and_unknown_skip_llm(self):
        self.assertEqual(self.route("Who won the IPL this year?"), "no_kb_fallback")
        self.assertEqual(self.route("Is your coffee organic or fair-trade certified?"), "no_kb_fallback")

    def test_angry_gets_apology_on_canned_reply(self):
        self.assertTrue(optimized.answer("This is ridiculous!! Where is my order??")["answer"].startswith("I'm really sorry"))


class Savings(unittest.TestCase):
    def test_optimized_sends_fewer_tokens(self):
        qs = Path("eval/questions.txt").read_text(encoding="utf-8").splitlines()
        b = sum(baseline.answer(q)["input_tokens"] for q in qs)
        o = sum(optimized.answer(q)["input_tokens"] for q in qs)
        self.assertLess(o, b * 0.5)


if __name__ == "__main__":
    unittest.main()
