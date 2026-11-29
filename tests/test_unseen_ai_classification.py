"""Tests of historical-evidence classification without calling any providers."""
import unittest
from evidence.unseen_ai_eval import classify, main

class UnseenAIClassificationTests(unittest.TestCase):
    def test_forecast_failure_is_not_end_to_end_abstention_success(self):
        self.assertEqual(classify({}, False, False, True), "debt_abstention_forecast_unresolved")

    def test_validated_is_not_recovery(self):
        p = {"deterministic_validation": {"status": "validated"}}
        self.assertEqual(classify(p, True, True, True), "validated_proposal_not_recovered")

    def test_timeout_is_unresolved(self):
        p = {"deterministic_validation": {"status": "unresolved", "error": "Read timed out"}}
        self.assertEqual(classify(p, False, True, False), "unresolved_timeout")

    def test_rejected_is_unresolved(self):
        p = {"deterministic_validation": {"status": "rejected"}}
        self.assertEqual(classify(p, True, True, False), "unresolved_rejected")

    def test_blocked_without_detected_issue_not_success(self):
        self.assertEqual(classify({}, True, False, False), "unresolved_no_detected_debt_issue")

    def test_paid_runner_requires_opt_in(self):
        self.assertEqual(main([]), 2)
