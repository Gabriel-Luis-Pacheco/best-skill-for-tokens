#!/usr/bin/env python3
"""Aggregate normalized LLM usage JSONL records and optionally estimate USD cost.

No third-party dependencies. Pricing is supplied by the caller in a separate JSON
rate card so the script does not embed or imply current provider prices.

Input semantics:
- input_tokens includes cached_input_tokens.
- cached_input_tokens is a subset of input_tokens.
- output_tokens is the provider's billable output count. If reasoning is
  included in output, do not add reasoning_tokens a second time.
- reasoning_tokens is informational only in this report.
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import defaultdict
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Any


TOKEN_FIELDS = ("input_tokens", "cached_input_tokens", "output_tokens", "reasoning_tokens")
COST_FIELDS = ("tool_cost_usd", "infra_cost_usd", "other_cost_usd")


class UsageError(ValueError):
    """Raised when a usage record is invalid."""


def _non_negative_int(value: Any, field: str, line_no: int) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        raise UsageError(f"line {line_no}: {field} must be a non-negative integer")
    return value


def _decimal(value: Any, field: str, line_no: int) -> Decimal:
    if value is None:
        return Decimal("0")
    try:
        amount = Decimal(str(value))
    except (InvalidOperation, ValueError):
        raise UsageError(f"line {line_no}: {field} must be a non-negative number") from None
    if not amount.is_finite() or amount < 0:
        raise UsageError(f"line {line_no}: {field} must be a finite non-negative number")
    return amount


def normalize_record(raw: Any, line_no: int) -> dict[str, Any]:
    if not isinstance(raw, dict):
        raise UsageError(f"line {line_no}: each JSONL entry must be an object")

    provider = raw.get("provider")
    model = raw.get("model")
    task_id = raw.get("task_id")
    if not all(isinstance(x, str) and x.strip() for x in (provider, model, task_id)):
        raise UsageError(f"line {line_no}: provider, model, and task_id must be non-empty strings")

    success = raw.get("success", False)
    if not isinstance(success, bool):
        raise UsageError(f"line {line_no}: success must be a boolean")

    record: dict[str, Any] = {
        "task_id": task_id.strip(),
        "stage": str(raw.get("stage") or "unspecified"),
        "provider": provider.strip(),
        "model": model.strip(),
        "success": success,
    }
    for field in TOKEN_FIELDS:
        record[field] = _non_negative_int(raw.get(field, 0), field, line_no)
    if record["cached_input_tokens"] > record["input_tokens"]:
        raise UsageError(f"line {line_no}: cached_input_tokens cannot exceed input_tokens")

    for field in COST_FIELDS:
        record[field] = _decimal(raw.get(field), field, line_no)

    return record


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    try:
        with path.open("r", encoding="utf-8") as handle:
            for line_no, line in enumerate(handle, start=1):
                if not line.strip() or line.lstrip().startswith("#"):
                    continue
                try:
                    raw = json.loads(line)
                except json.JSONDecodeError as exc:
                    raise UsageError(f"line {line_no}: invalid JSON: {exc.msg}") from None
                records.append(normalize_record(raw, line_no))
    except OSError as exc:
        raise UsageError(f"cannot read {path}: {exc}") from None
    if not records:
        raise UsageError(f"no usage records found in {path}")
    return records


def load_rates(path: Path | None) -> dict[str, dict[str, Decimal]]:
    if path is None:
        return {}
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except OSError as exc:
        raise UsageError(f"cannot read rate card {path}: {exc}") from None
    except json.JSONDecodeError as exc:
        raise UsageError(f"invalid rate card JSON: {exc.msg}") from None

    if not isinstance(payload, dict):
        raise UsageError("rate card must be a JSON object keyed by 'provider/model'")

    rates: dict[str, dict[str, Decimal]] = {}
    required = ("input_per_1m_usd", "cached_input_per_1m_usd", "output_per_1m_usd")
    for key, values in payload.items():
        if not isinstance(key, str) or not isinstance(values, dict):
            raise UsageError("each rate card entry must map 'provider/model' to an object")
        rates[key] = {}
        for field in required:
            if field not in values:
                raise UsageError(f"rate card entry {key!r} is missing {field}")
            rates[key][field] = _decimal(values[field], f"{key}.{field}", 0)
    return rates


def calculate_record_cost(
    record: dict[str, Any], rates: dict[str, dict[str, Decimal]]
) -> tuple[Decimal, bool]:
    """Return known USD cost and whether model token rates were available."""
    key = f"{record['provider']}/{record['model']}"
    rate = rates.get(key)
    known_external_cost = sum((record[field] for field in COST_FIELDS), Decimal("0"))
    if rate is None:
        return known_external_cost, False
    uncached_input = record["input_tokens"] - record["cached_input_tokens"]
    million = Decimal("1000000")
    token_cost = (
        Decimal(uncached_input) * Decimal(str(rate["input_per_1m_usd"]))
        + Decimal(record["cached_input_tokens"]) * Decimal(str(rate["cached_input_per_1m_usd"]))
        + Decimal(record["output_tokens"]) * Decimal(str(rate["output_per_1m_usd"]))
    ) / million
    return token_cost + known_external_cost, True


def build_report(records: list[dict[str, Any]], rates: dict[str, dict[str, Decimal]]) -> dict[str, Any]:
    total = {field: 0 for field in TOKEN_FIELDS}
    known_cost = Decimal("0")
    unpriced_calls = 0
    priced_calls = 0
    costs_by_model: dict[str, Decimal] = defaultdict(Decimal)
    calls_by_model: dict[str, int] = defaultdict(int)
    usage_by_stage: dict[str, dict[str, int]] = defaultdict(lambda: {field: 0 for field in TOKEN_FIELDS})
    task_costs: dict[str, Decimal] = defaultdict(Decimal)
    successful_tasks: set[str] = set()

    for record in records:
        for field in TOKEN_FIELDS:
            total[field] += record[field]
            usage_by_stage[record["stage"]][field] += record[field]

        key = f"{record['provider']}/{record['model']}"
        calls_by_model[key] += 1
        cost, token_priced = calculate_record_cost(record, rates)
        if token_priced:
            priced_calls += 1
        else:
            unpriced_calls += 1
        known_cost += cost
        costs_by_model[key] += cost
        task_costs[record["task_id"]] += cost

        if record["success"]:
            successful_tasks.add(record["task_id"])

    token_pricing_complete = bool(rates) and unpriced_calls == 0
    cost_per_success = (
        known_cost / Decimal(len(successful_tasks)) if successful_tasks and rates else None
    )

    return {
        "records": len(records),
        "unique_tasks": len({r["task_id"] for r in records}),
        "successful_tasks": len(successful_tasks),
        "tokens": total,
        "input_cache_hit_ratio": (
            total["cached_input_tokens"] / total["input_tokens"]
            if total["input_tokens"] else None
        ),
        "known_cost_usd": str(known_cost.quantize(Decimal("0.000001"))),
        "cost_per_successful_task_usd": (
            str(cost_per_success.quantize(Decimal("0.000001")))
            if cost_per_success is not None else None
        ),
        "model_token_pricing_complete": token_pricing_complete,
        "priced_calls": priced_calls,
        "unpriced_calls": unpriced_calls,
        "cost_by_model_usd": {
            key: str(value.quantize(Decimal("0.000001")))
            for key, value in sorted(costs_by_model.items())
        },
        "calls_by_model": dict(sorted(calls_by_model.items())),
        "usage_by_stage": dict(sorted(usage_by_stage.items())),
        "notes": [
            "Known cost may be partial when calls have no matching rate-card entry.",
            "Reasoning tokens are informational and are not added to output tokens.",
            "Tool, infrastructure, and other costs are included only when supplied per record.",
            "Cost per successful task divides all known spend in the observed cohort by unique successful task IDs; include complete cohorts for fair comparisons.",
            "Model token pricing completeness does not guarantee that external tools or infrastructure were fully instrumented."
        ],
    }


def print_text_report(report: dict[str, Any]) -> None:
    tokens = report["tokens"]
    print("LLM USAGE REPORT")
    print("=" * 64)
    print(f"Records:                 {report['records']}")
    print(f"Unique tasks:            {report['unique_tasks']}")
    print(f"Successful tasks:        {report['successful_tasks']}")
    print(f"Input tokens:            {tokens['input_tokens']:,}")
    print(f"Cached input tokens:     {tokens['cached_input_tokens']:,}")
    print(f"Uncached input tokens:   {tokens['input_tokens'] - tokens['cached_input_tokens']:,}")
    print(f"Output tokens:           {tokens['output_tokens']:,}")
    print(f"Reasoning tokens:        {tokens['reasoning_tokens']:,} (informational; not added)")
    ratio = report["input_cache_hit_ratio"]
    print(f"Input cache hit ratio:   {ratio:.1%}" if ratio is not None else "Input cache hit ratio:   n/a")
    print(f"Known cost (USD):        ${report['known_cost_usd']}")
    cps = report["cost_per_successful_task_usd"]
    print(f"Cost / successful task:  ${cps}" if cps is not None else "Cost / successful task:  n/a")
    print(f"Model token pricing:     {report['model_token_pricing_complete']}")
    print(f"Priced / unpriced calls: {report['priced_calls']} / {report['unpriced_calls']}")

    if report["cost_by_model_usd"]:
        print("\nCost by model (USD):")
        for model, cost in report["cost_by_model_usd"].items():
            print(f"  {model:<40} ${cost}")

    print("\nUsage by stage:")
    for stage, usage in report["usage_by_stage"].items():
        print(
            f"  {stage}: input={usage['input_tokens']:,}, "
            f"cached={usage['cached_input_tokens']:,}, "
            f"output={usage['output_tokens']:,}, "
            f"reasoning={usage['reasoning_tokens']:,}"
        )

    if report["unpriced_calls"]:
        print("\nWARNING: Some calls have no rate-card entry; cost is partial.")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("usage_jsonl", type=Path, help="Normalized JSONL usage records")
    parser.add_argument("--rates", type=Path, help="Optional JSON rate card")
    parser.add_argument("--json", action="store_true", help="Print machine-readable JSON")
    parser.add_argument("--strict-pricing", action="store_true", help="Fail if rates are missing or incomplete")
    args = parser.parse_args(argv)

    try:
        records = load_jsonl(args.usage_jsonl)
        rates = load_rates(args.rates)
        report = build_report(records, rates)
        if args.strict_pricing and (not rates or report["unpriced_calls"]):
            raise UsageError("strict pricing requested but rates are missing for one or more calls")
        if args.json:
            print(json.dumps(report, indent=2))
        else:
            print_text_report(report)
        return 0
    except UsageError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
