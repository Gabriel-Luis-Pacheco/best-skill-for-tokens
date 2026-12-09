# Evaluation, usage normalization, and cost metrics

## Normalize usage before comparing

Provider usage payloads differ. Build a provider-specific adapter that maps raw responses into a stable internal schema:

```json
{
  "task_id": "stable-id-across-retries-and-stages",
  "stage": "generation",
  "provider": "provider-name",
  "model": "exact-model-id",
  "input_tokens": 1000,
  "cached_input_tokens": 400,
  "output_tokens": 250,
  "reasoning_tokens": 80,
  "success": true,
  "tool_cost_usd": 0.0,
  "infra_cost_usd": 0.0
}
```

Semantics:
- `input_tokens` is total input; cached input is a subset.
- `cached_input_tokens` must not exceed input tokens.
- `output_tokens` is the provider's billable output quantity according to its usage schema.
- `reasoning_tokens` is informational unless the provider bills it separately. When reasoning is included in output, it must not be added again.
- For providers with a different billing model, extend the schema rather than forcing incompatible fields into this one.
- Audio/image/video, batch discounts, storage, network, and infrastructure may require separate dimensions.
- Keep raw provider usage alongside normalized records for auditability.

## Cost formula

For a common per-token text API:

`uncached_input = input_tokens - cached_input_tokens`

`token_cost = uncached_input * input_rate + cached_input_tokens * cached_input_rate + output_tokens * output_rate`

Convert per-million rates by dividing token counts by 1,000,000. Add tool, infrastructure, and other costs only when known. Some providers use different rates by modality, region, batch tier, cache write, or service tier; model these separately.

Never add reasoning tokens to output when they are already included. Never add cached input on top of total input. Never present a partial total as complete.

## Core metrics

- Total spend by provider/model/task/stage.
- Input tokens, cached input tokens, output tokens, reasoning tokens.
- Cache hit ratio = cached input / total input (subject to provider definitions).
- Cost per successful task = total workflow cost / unique successfully completed task IDs.
- Calls per task, tool calls per task, retries, escalations, and agent handoffs.
- Cost by successful/failed task.
- p50/p95 latency, timeout rate, and error rate.
- Quality score, acceptance rate, factuality, safety, and user outcome.

For multi-stage workflows, aggregate every stage and retry with the same task ID. Do not calculate cost per success from only the final successful call if earlier attempts were billable.

## Benchmark method

1. Select a representative, permission-safe dataset of real task shapes.
2. Label expected outcomes and critical errors.
3. Capture baseline usage, price card, latency, and quality.
4. Change one major variable at a time where practical (model, reasoning, context, cache, retrieval, output, tools).
5. Run the same test cases against baseline and candidate.
6. Include hard, ambiguous, long-context, and tail cases.
7. Compare cost per successful task and quality distribution, not only mean token count.
8. Review failure cases and regressions manually.
9. Calculate confidence intervals or repeat runs when model variability matters.
10. Roll out gradually and monitor live traffic.

## Cost decision

A candidate is acceptable only if:
- required quality and safety thresholds pass;
- privacy and authorization guarantees are unchanged or stronger;
- cost per successful task improves, or the trade-off is explicitly justified;
- latency and availability remain within constraints;
- failure, retry, and escalation rates are understood.

## Pricing hygiene

- Keep rate cards outside source code and version them with an effective date.
- Verify official provider pricing for exact model ID, region, modality, context tier, cache read/write, batch/flex, and service tier.
- Record currency and billing unit.
- Update rates before making financial claims.
- Mark unknown components as unpriced. Do not silently treat missing prices as zero.

## Utility

Use `scripts/cost_report.py` for a basic JSONL aggregation and rate-card estimate. It is a reporting helper, not a billing authority. Validate provider-specific token semantics before feeding records into it.
