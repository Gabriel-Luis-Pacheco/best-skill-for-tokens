# Provider documentation index

Use these as starting points, not as a frozen specification. Before implementation or pricing decisions, open the current official page and verify the exact model, endpoint, region, modality, and API version.

## OpenAI

- Cost optimization: https://developers.openai.com/api/docs/guides/cost-optimization
- Prompt caching: https://developers.openai.com/api/docs/guides/prompt-caching
- Token counting: https://developers.openai.com/api/docs/guides/token-counting
- Reasoning models: https://developers.openai.com/api/docs/guides/reasoning
- Model selection: https://developers.openai.com/api/docs/guides/model-selection
- Compaction: https://developers.openai.com/api/docs/guides/compaction
- Tools and function calling: https://developers.openai.com/api/docs/guides/function-calling
- Batch API: https://developers.openai.com/api/docs/guides/batch
- Agents and multi-agent: https://developers.openai.com/api/docs/guides/agents
- Pricing: https://developers.openai.com/api/docs/pricing

## Anthropic

- Prompt caching: https://docs.anthropic.com/en/docs/build-with-claude/prompt-caching
- Context windows: https://docs.anthropic.com/en/docs/build-with-claude/context-windows
- Token counting: https://docs.anthropic.com/en/docs/build-with-claude/token-counting
- Context engineering: https://platform.claude.com/docs/en/build-with-claude/context-windows
- Tool use: https://docs.anthropic.com/en/docs/agents-and-tools/tool-use/overview
- Skills: https://docs.anthropic.com/en/docs/agents-and-tools/agent-skills/overview
- Pricing: https://www.anthropic.com/pricing

## Google Gemini

- Context caching: https://ai.google.dev/gemini-api/docs/caching
- Token counting: https://ai.google.dev/gemini-api/docs/tokens
- Models: https://ai.google.dev/gemini-api/docs/models
- Pricing: https://ai.google.dev/gemini-api/docs/pricing

## Open tooling / infrastructure

- vLLM automatic prefix caching: https://docs.vllm.ai/en/latest/features/automatic_prefix_caching/
- Redis semantic caching: https://redis.io/docs/latest/develop/ai/redisvl/0.9.0/user_guide/llmcache/
- LLMLingua: https://github.com/microsoft/LLMLingua
- Agent Skills standard: https://agentskills.io/

## Maintenance rules

- Prefer official docs for API semantics and billing.
- Prefer the exact model's pricing page over a blog or comparison chart.
- Check page update dates and deprecation notices.
- Treat provider-specific capabilities as conditional, not portable.
- If a URL moved, find the current official replacement; update this file only after verification.
- Do not copy live price values into this skill.
