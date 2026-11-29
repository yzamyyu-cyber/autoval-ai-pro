import unittest

from app import apply_basis


def _result():
    return {
        "analysis": {
            "financial_asof": "2026-06-30",  # latest completed FY (annual)
            "scenarios": {"bear": {}, "base": {}, "bull": {}},
            "forecast": {"base": {}},
            "multistage": {
                "base": {}, "bear": {}, "bull": {},
                "roic_sensitivity": [{"valid": True, "mature_incremental_roic": 0.12,
                                      "reinvestment_rate_terminal": 0.167,
                                      "intrinsic_per_share_usd": 100.0}],
                "assumptions": {"mature_incremental_roic": 0.12},
            },
            "ttm": {
                "asof": "2026-09-30",
                "bear": {}, "base": {}, "bull": {},
                "forecast": {"base": {}},
                "multistage": {
                    "base": {}, "bear": {}, "bull": {},
                    "roic_sensitivity": [{"valid": True, "mature_incremental_roic": 0.12,
                                          "reinvestment_rate_terminal": 0.167,
                                          "intrinsic_per_share_usd": 90.0}],
                    "assumptions": {"mature_incremental_roic": 0.12},
                },
            },
        },
    }


class BasisSwitchingTests(unittest.TestCase):
    def test_ttm_preserves_financial_asof(self):
        r = apply_basis(_result(), "ttm")
        # the latest completed FY must NOT be overwritten with the TTM period
        self.assertEqual(r["analysis"]["financial_asof"], "2026-06-30")
        self.assertEqual(r["valuation_basis"], "ttm")
        self.assertEqual(r["valuation_basis_asof"], "2026-09-30")

    def test_ttm_multistage_has_roic_sensitivity(self):
        r = apply_basis(_result(), "ttm")
        self.assertIn("roic_sensitivity", r["analysis"]["multistage"])
        self.assertTrue(r["analysis"]["multistage"]["roic_sensitivity"])

    def test_annual_returns_unchanged(self):
        res = _result()
        r = apply_basis(res, "annual")
        self.assertIs(r, res)  # annual basis returns the same object unchanged
        self.assertEqual(r["analysis"]["financial_asof"], "2026-06-30")

    def test_ttm_without_ttm_data_returns_unchanged(self):
        r = apply_basis({"analysis": {"financial_asof": "2025-12-31", "scenarios": {}}}, "ttm")
        self.assertEqual(r["analysis"]["financial_asof"], "2025-12-31")

    def test_ttm_swaps_sensitivity(self):
        res = _result()
        res["analysis"]["sensitivity"] = [{"wacc": 0.10, "terminal_growth": 0.02,
                                           "intrinsic_per_share_usd": 100.0}]
        res["analysis"]["ttm"]["sensitivity"] = [{"wacc": 0.10, "terminal_growth": 0.02,
                                                  "intrinsic_per_share_usd": 95.0}]
        r = apply_basis(res, "ttm")
        self.assertEqual(r["analysis"]["sensitivity"][0]["intrinsic_per_share_usd"], 95.0)
        # the annual (original) result is unchanged
        self.assertEqual(res["analysis"]["sensitivity"][0]["intrinsic_per_share_usd"], 100.0)

    def test_missing_ttm_sensitivity_never_uses_annual_grid(self):
        res = _result()
        res["analysis"]["sensitivity"] = [{"intrinsic_per_share_usd": 100.0}]
        self.assertEqual(apply_basis(res, "ttm")["analysis"]["sensitivity"], [])
        self.assertTrue(res["analysis"]["sensitivity"])


class SnapshotConsistencyTests(unittest.TestCase):
    """The sensitivity centre must match its own valid base-case DCF (annual and TTM)."""

    def _central_sensitivity(self, result):
        base = result["analysis"]["scenarios"]["base"]
        w = round(base["wacc"], 6)
        tg = base["terminal_growth"]
        for s in result["analysis"].get("sensitivity") or []:
            if abs(s["wacc"] - w) < 1e-9 and abs(s["terminal_growth"] - tg) < 1e-9:
                return s
        return None

    def test_annual_sensitivity_matches_base_dcf(self):
        import sys, os
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tests"))
        from provider_fixture import build_from_fixture
        result, _ = build_from_fixture("NVDA")
        s = self._central_sensitivity(result)
        base = result["analysis"]["scenarios"]["base"]
        self.assertIsNotNone(s)
        self.assertAlmostEqual(s["intrinsic_per_share_usd"],
                               base["intrinsic_per_share_usd"], places=2)

    def test_ttm_sensitivity_matches_ttm_base_dcf(self):
        import sys, os
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tests"))
        from provider_fixture import build_from_fixture
        result, _ = build_from_fixture("NVDA")
        ttm_result = apply_basis(result, "ttm")
        s = self._central_sensitivity(ttm_result)
        base = ttm_result["analysis"]["scenarios"]["base"]
        self.assertIsNotNone(s)
        self.assertAlmostEqual(s["intrinsic_per_share_usd"],
                               base["intrinsic_per_share_usd"], places=2)


if __name__ == "__main__":
    unittest.main()
