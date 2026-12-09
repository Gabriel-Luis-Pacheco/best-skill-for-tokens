# Token Efficiency Engineering

A portable agent skill for optimizing LLM applications, coding agents, prompts, context, tools, model routing, reasoning effort, caching, RAG, multimodal pipelines, and multi-agent workflows.

**Goal:** minimize total cost per successful task without silently degrading quality, safety, privacy, or reliability.

## What is included

- `SKILL.md` — main orchestration workflow.
- `references/skill-composition.md` — discover and selectively use other installed skills.
- `references/optimization-playbook.md` — optimization techniques and decision matrix.
- `references/context-and-memory.md` — caching, compaction, RAG, history, tools, and memory patterns.
- `references/evaluation-and-metrics.md` — cost normalization, measurement, experiments, and rollout.
- `scripts/cost_report.py` — dependency-free JSONL usage/cost report generator.
- `examples/` — sample usage records and a configurable example rate card.
- `tests/` — standard-library tests for the reporting utility.
- `agents/openai.yaml` — optional ChatGPT/Codex UI metadata.

## Install

Clone this repository into the skill directory supported by your agent.

### Codex

User-level installation:

```bash
git clone https://github.com/Gabriel-Luis-Pacheco/best-skill-for-tokens.git \
  "$HOME/.agents/skills/token-efficiency-engineering"
```

Project-level installation:

```bash
git clone https://github.com/Gabriel-Luis-Pacheco/best-skill-for-tokens.git \
  ".agents/skills/token-efficiency-engineering"
```

### Claude Code

User-level installation:

```bash
git clone https://github.com/Gabriel-Luis-Pacheco/best-skill-for-tokens.git \
  "$HOME/.claude/skills/token-efficiency-engineering"
```

Project-level installation:

```bash
git clone https://github.com/Gabriel-Luis-Pacheco/best-skill-for-tokens.git \
  ".claude/skills/token-efficiency-engineering"
```

On Windows PowerShell, replace the line continuation with a single line or use PowerShell's backtick.

### Other agent hosts

Use the host's documented Agent Skills installation mechanism. This repository keeps the standard `SKILL.md` at its root so the cloned folder can be installed as the skill directory. Host-specific skill discovery and invocation syntax differ.

After installation, invoke `token-efficiency-engineering` explicitly or let the host select it based on its description.

## Use

Examples:

- "Audit this repository for LLM token and cost waste."
- "Design a model router with quality-based escalation."
- "Optimize this agent's context, tools, memory, and caching."
- "Compare the cost per successful task of these two model workflows."
- "Review my skills and AGENTS.md for context bloat."
- "Find and use the other installed skills that are relevant to this task."
- "Instrument token usage and generate a cost report."

The skill discovers available specialist skills before using them. It does not assume a particular skill exists and does not load every installed skill.

## Cost report utility

The script consumes normalized JSON Lines records. Pricing is supplied separately because provider prices and billing semantics change.

```bash
python scripts/cost_report.py examples/usage.jsonl \
  --rates examples/rates.example.json
```

To report tokens without pricing:

```bash
python scripts/cost_report.py examples/usage.jsonl
```

To emit machine-readable output:

```bash
python scripts/cost_report.py examples/usage.jsonl \
  --rates examples/rates.example.json --json
```

Validate the skill package and run tests:

```bash
python scripts/validate_skill.py .
python -m unittest discover -s tests -v
```

### Normalized usage schema

Each JSONL record:

```json
{
  "task_id": "task-001",
  "stage": "draft",
  "provider": "openai",
  "model": "example-model",
  "input_tokens": 1200,
  "cached_input_tokens": 800,
  "output_tokens": 300,
  "reasoning_tokens": 120,
  "success": true,
  "tool_cost_usd": 0.0,
  "infra_cost_usd": 0.0
}
```

Semantics:

- `input_tokens` is total input, including any cached subset.
- `cached_input_tokens` is a subset of input; the script subtracts it before applying the uncached input rate.
- `output_tokens` is the provider's billable output-token count for the record. For APIs where reasoning tokens are included in output, do not add `reasoning_tokens` again.
- `reasoning_tokens` is informational and may be a subset of output; provider-specific normalization is required.
- Cost fields are USD and can be omitted.
- Use a stable `task_id` across retries and workflow stages to calculate cost per successful task.

Rate card format:

```json
{
  "openai/example-model": {
    "input_per_1m_usd": 2.0,
    "cached_input_per_1m_usd": 0.2,
    "output_per_1m_usd": 8.0
  }
}
```

Replace example prices with verified current rates for the exact model, provider, region, modality, and pricing tier. The example rate card is illustrative only.

## Design guarantees

- No hardcoded live model prices.
- No assumption that fewer tokens always means lower total cost.
- No self-reported confidence-only routing.
- No unsafe cross-user semantic caching.
- No unbounded retry, recursion, or agent loops.
- No blanket use of every installed skill.
- No invented provider capabilities or measured savings.

## Sources and maintenance

Provider behavior changes. Consult current official documentation before relying on pricing, cache thresholds/retention, token accounting, reasoning controls, model availability, or API features. Start with the links in the reference files and update them when providers change their documentation.

The skill follows the Agent Skills folder pattern: required `SKILL.md` with YAML `name` and `description`, and optional references, scripts, examples, tests, and UI metadata.
