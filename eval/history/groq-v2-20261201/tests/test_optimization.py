"""Unseen paraphrases, mixed intents and cache invariants, independent of the 15-question score."""
import unittest
from unittest.mock import patch
import optimized
import llm


class PolicyRouting(unittest.TestCase):
    def setUp(self):
        optimized.clear_cache()

    def test_shipping_policy_keeps_dispatch_and_transit(self):
        with patch.object(optimized, "call_llm") as call:
            result = optimized.answer("What is the shipping timeline to Chennai?")
            self.assertEqual(result["route"], "policy")
            self.assertIn("1–2 business days", result["answer"])
            self.assertIn("3–7 business days", result["answer"])
            self.assertNotIn("I can check", result["answer"])
            call.assert_not_called()

    def test_cancellation_and_offer_terms_are_complete(self):
        for q, pieces in (("Is cancellation possible after dispatch?", ("order number", "cannot be cancelled")),
                          ("Any promo for a new customer?", ("WELCOME10", "499", "cannot be combined"))):
            result = optimized.answer(q)
            self.assertEqual(result["route"], "policy")
            for piece in pieces:
                self.assertIn(piece, result["answer"])

    def test_damaged_bottle_does_not_guarantee_refund(self):
        result = optimized.answer("A bottle was broken on arrival. How do I request my money back?")
        self.assertEqual(result["route"], "policy")
        for piece in ("sorry", "48 hours", "Approved refunds", "order number", "support"):
            self.assertIn(piece, result["answer"])
        self.assertNotIn("we'll approve", result["answer"])

    def test_health_policy_without_medical_recommendations(self):
        with patch.object(optimized, "call_llm") as call:
            result = optimized.answer("I take medication; is coffee suitable for me?")
            self.assertEqual(result["route"], "policy")
            self.assertIn("food, not medicine", result["answer"])
            self.assertIn("doctor", result["answer"])
            self.assertIn("kb-003", result["retrieved_ids"])
            call.assert_not_called()

    def test_ambiguous_and_mixed_questions_reach_model(self):
        for q in ("What is shipping cost?", "Can I cancel and get a refund?",
                  "Where is my order? Is coffee safe during pregnancy?",
                  "Do you offer student discounts?", "How long is delivery and how much caffeine is in a bottle?"):
            with patch.object(optimized, "call_llm", return_value=("model response", 50, 10)) as call:
                result = optimized.answer(q)
                self.assertEqual(result["route"], "llm", q)
                call.assert_called_once()


class AnswerCache(unittest.TestCase):
    def setUp(self):
        optimized.clear_cache()

    def test_repeat_uses_zero_tokens_without_changing_question(self):
        with patch.object(optimized, "call_llm", return_value=("answer", 70, 12)) as call:
            first = optimized.answer("How should I grind beans for espresso?")
            repeat = optimized.answer("How should I grind beans for espresso?")
            self.assertEqual(first["route"], "llm")
            self.assertEqual(repeat["route"], "cache")
            self.assertEqual((repeat["input_tokens"], repeat["output_tokens"]), (0, 0))
            self.assertEqual(repeat["answer"], first["answer"])
            self.assertFalse(repeat["llm_called"])
            call.assert_called_once()

    def test_expiry_model_and_context_invalidate_cache(self):
        q = "Which grind should I use for espresso?"
        with patch.object(optimized, "call_llm", return_value=("answer", 70, 12)) as call:
            optimized.answer(q)
            with patch.object(llm, "MODEL", "different-model"):
                self.assertEqual(optimized.answer(q)["route"], "llm")
            with patch.object(optimized, "CACHE_TTL_S", 0):
                self.assertEqual(optimized.answer(q)["route"], "llm")
            with patch.object(optimized, "SYSTEM_PROMPT", "Updated KB: {kb}"):
                self.assertEqual(optimized.answer(q)["route"], "llm")
            self.assertEqual(call.call_count, 4)

    def test_lru_bound_and_failed_calls_not_cached(self):
        with patch.object(optimized, "CACHE_LIMIT", 1), patch.object(optimized, "call_llm", return_value=("answer", 20, 5)) as call:
            optimized.answer("How should I grind beans for espresso?")
            optimized.answer("Which grind works for a French press?")
            optimized.answer("How should I grind beans for espresso?")
            self.assertEqual(call.call_count, 3)
        optimized.clear_cache()
        with patch.object(optimized, "call_llm", side_effect=RuntimeError("API error")) as call:
            for _ in range(2):
                with self.assertRaises(RuntimeError):
                    optimized.answer("How should I grind beans for espresso?")
            self.assertEqual(call.call_count, 2)
