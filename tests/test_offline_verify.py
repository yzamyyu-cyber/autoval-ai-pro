"""Offline numerical-verification regression tests.

Import the offline `evidence/batch_verify.py` and assert that (a) all 7 snapshots are
complete and self-contained, and (b) all 91 independent numerical checks PASS — entirely
offline, no SEC_USER_AGENT and no network.
"""
import importlib.util
import os
import unittest

_BP = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                   "evidence", "batch_verify.py")


def _load_batch_verify():
    spec = importlib.util.spec_from_file_location("batch_verify", _BP)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


bv = _load_batch_verify()

_WACC_KEYS = ("risk_free_rate", "beta", "equity_risk_premium", "equity_value",
              "debt_value", "pre_tax_cost_of_debt", "marginal_tax_rate")


class OfflineVerifyTests(unittest.TestCase):
    def test_snapshots_complete_and_offline(self):
        self.assertEqual(len(bv.SNAPSHOTS), 7)
        for t, sp in bv.SNAPSHOTS.items():
            self.assertTrue(os.path.exists(sp), f"missing snapshot {sp}")
            snap = bv.load_snapshot(sp)
            self.assertTrue(snap.get("_meta", {}).get("offline"))
            self.assertIn("analysis", snap)
            self.assertIn("forecast", snap["analysis"])
            self.assertIn("inputs", snap["wacc"])
            for k in _WACC_KEYS:
                self.assertIn(k, snap["wacc"]["inputs"], f"{t} missing wacc input {k}")

    def test_all_91_checks_pass_offline(self):
        rows = [["ticker", "basis", "model", "scenario", "autoval_value",
                 "independent_value", "absolute_difference", "status", "reason"]]
        for t, sp in bv.SNAPSHOTS.items():
            snap = bv.load_snapshot(sp)
            bv.verify_ticker(snap, rows)
        statuses = [r[7] for r in rows[1:]]
        self.assertEqual(len(statuses), 91)
        non_pass = [s for s in statuses if s != "PASS"]
        self.assertEqual(non_pass, [], f"non-PASS checks: {non_pass}")

    def test_missing_ttm_is_six_unavailable_not_a_smaller_pass(self):
        snap = bv.load_snapshot(bv.SNAPSHOTS["MSFT"])
        del snap["analysis"]["ttm"]
        rows = [bv.HEADER[:]]
        bv.verify_ticker(snap, rows)
        self.assertEqual(len(rows) - 1, 13)
        self.assertEqual(sum(r[7] == "UNAVAILABLE" for r in rows[1:]), 6)

    def test_missing_scenario_and_nonfinite_values_are_unavailable(self):
        snap = bv.load_snapshot(bv.SNAPSHOTS["MSFT"])
        del snap["analysis"]["multistage"]["bull"]
        snap["analysis"]["scenarios"]["base"]["intrinsic_per_share_usd"] = float("nan")
        rows = [bv.HEADER[:]]
        bv.verify_ticker(snap, rows)
        self.assertEqual(len(rows) - 1, 13)
        self.assertEqual(sum(r[7] == "UNAVAILABLE" for r in rows[1:]), 2)

    def test_missing_file_still_emits_full_matrix(self):
        snapshots = dict(bv.SNAPSHOTS)
        del snapshots["MSFT"]
        rows = bv.run_checks(snapshots)
        self.assertTrue(bv.complete_matrix(rows))
        self.assertEqual(sum(r[7] == "UNAVAILABLE" for r in rows[1:]), 13)

    def test_duplicate_or_missing_comparison_keys_fail_coverage(self):
        rows = bv.run_checks()
        self.assertTrue(bv.complete_matrix(rows))
        self.assertFalse(bv.complete_matrix(rows[:-1]))
        self.assertFalse(bv.complete_matrix(rows[:-1] + [rows[1]]))


if __name__ == "__main__":
    unittest.main()
