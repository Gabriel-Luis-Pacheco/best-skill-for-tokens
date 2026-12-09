import json
import tempfile
import unittest
from pathlib import Path

from scripts.cost_report import UsageError, build_report, load_jsonl, load_rates, normalize_record


class CostReportTests(unittest.TestCase):
    def test_cached_input_is_subset_and_costed_separately(self):
        record = normalize_record({
            "task_id": "t1", "provider": "p", "model": "m",
            "input_tokens": 1000, "cached_input_tokens": 700,
            "output_tokens": 200, "reasoning_tokens": 50, "success": True
        }, 1)
        rates = {
            "p/m": {
                "input_per_1m_usd": 1,
                "cached_input_per_1m_usd": 0.1,
                "output_per_1m_usd": 2
            }
        }
        report = build_report([record], rates)
        expected = (300 * 1 + 700 * 0.1 + 200 * 2) / 1_000_000
        self.assertAlmostEqual(float(report["known_cost_usd"]), expected, places=6)
        self.assertEqual(report["tokens"]["reasoning_tokens"], 50)

    def test_reasoning_is_not_added_to_output(self):
        base = normalize_record({
            "task_id": "t1", "provider": "p", "model": "m",
            "input_tokens": 0, "output_tokens": 100,
            "reasoning_tokens": 80, "success": True
        }, 1)
        rates = {"p/m": {
            "input_per_1m_usd": 0, "cached_input_per_1m_usd": 0,
            "output_per_1m_usd": 1
        }}
        report = build_report([base], rates)
        self.assertEqual(report["known_cost_usd"], "0.000100")
        
    def test_cached_input_cannot_exceed_total_input(self):
        with self.assertRaises(UsageError):
            normalize_record({
                "task_id": "t1", "provider": "p", "model": "m",
                "input_tokens": 10, "cached_input_tokens": 11
            }, 3)

    def test_cost_per_success_includes_failed_attempts_for_successful_task(self):
        records = [
            normalize_record({
                "task_id": "t1", "provider": "p", "model": "m",
                "input_tokens": 100, "success": False
            }, 1),
            normalize_record({
                "task_id": "t1", "provider": "p", "model": "m",
                "input_tokens": 100, "success": True
            }, 2)
        ]
        rates = {"p/m": {
            "input_per_1m_usd": 1, "cached_input_per_1m_usd": 0,
            "output_per_1m_usd": 0
        }}
        report = build_report(records, rates)
        self.assertEqual(report["successful_tasks"], 1)
        self.assertEqual(report["records"], 2)
        self.assertEqual(report["cost_per_successful_task_usd"], "0.000200")

    def test_missing_rate_is_reported_as_unpriced(self):
        record = normalize_record({
            "task_id": "t1", "provider": "p", "model": "unknown",
            "input_tokens": 10, "success": True
        }, 1)
        report = build_report([record], {})
        self.assertEqual(report["unpriced_calls"], 1)
        self.assertFalse(report["model_token_pricing_complete"])

    def test_known_external_cost_is_counted_even_without_model_rate(self):
        record = normalize_record({
            "task_id": "t1", "provider": "p", "model": "unknown",
            "input_tokens": 10, "success": True, "tool_cost_usd": 0.25
        }, 1)
        report = build_report([record], {})
        self.assertEqual(report["known_cost_usd"], "0.250000")
        self.assertEqual(report["unpriced_calls"], 1)
        self.assertFalse(report["model_token_pricing_complete"])

    def test_success_must_be_boolean(self):
        with self.assertRaises(UsageError):
            normalize_record({
                "task_id": "t1", "provider": "p", "model": "m",
                "input_tokens": 1, "success": "false"
            }, 1)

    def test_load_jsonl(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "usage.jsonl"
            path.write_text(json.dumps({
                "task_id": "t1", "provider": "p", "model": "m",
                "input_tokens": 10, "success": True
            }) + "\n", encoding="utf-8")
            self.assertEqual(len(load_jsonl(path)), 1)


if __name__ == "__main__":
    unittest.main()
