# Optimization playbook

Use this file when designing or auditing a workflow. Choose interventions from measured cost drivers; this is not a checklist that must all be implemented.

## Decision order

| Order | Technique | Best fit | Main trade-off |
|---:|---|---|---|
| 1 | Deterministic code / SQL | Arithmetic, validation, filtering, CRUD, aggregation | Requires explicit business rules |
| 2 | Reduce calls and duplicate work | Repeated or unnecessary model calls | Combining steps may reduce modularity |
| 3 | Context filtering and compaction | Long conversations and oversized prompts | Bad summaries can lose state |
| 4 | RAG and retrieval filtering | Large external knowledge bases | Retrieval can omit needed evidence |
| 5 | Prompt caching | Repeated stable prefixes | Requires exact cacheable prefix and measured hits |
| 6 | Model routing / cascades | Tasks with varied difficulty | Router and escalation have overhead |
| 7 | Reasoning-effort routing | Models exposing reasoning controls | Lower effort may lower quality |
| 8 | Output constraints | Structured or repetitive outputs | Tight limits can truncate work |
| 9 | Tool and agent optimization | Large tool catalogs / many subagents | More orchestration can hurt quality |
| 10 | Batch / offline processing | Non-urgent bulk work | Less suitable for interactive latency |
| 11 | Semantic caching | Stable, repeatable, equivalent questions | Stale or cross-user answer risk |
| 12 | Fine-tuning / distillation / local inference | High volume, stable specialized tasks | Upfront data, training, and ops cost |

## Model routing

Route by task class, difficulty, risk, latency target, and minimum quality threshold.

A routing policy should define:
- eligible models and providers;
- model capabilities actually needed;
- reasoning setting if supported;
- maximum input/output budget;
- quality acceptance threshold;
- escalation condition;
- fallback behavior;
- allowed retries and spend cap.

Prefer deterministic rules or a small classifier when practical. Use model-based routing only when the router's cost and latency are offset by downstream savings. Do not rely only on a model's self-reported confidence; use measured evaluation, calibrated scores, deterministic validation, or an independent verifier.

### Cascade economics

Compare the full expected cost:

`C_cascade = C_first + C_validation + P(escalate) * (C_escalation + C_second_validation)`

against the cost and success rate of using the stronger model directly. Include failed attempts and quality differences. Do not assume a cascade is cheaper because the first model is cheaper.

## Reasoning effort

- Use low/no/minimal effort only for tasks where evaluations show it is sufficient.
- Reserve stronger reasoning for ambiguous, novel, multi-step, high-impact, or failure-prone tasks.
- Use only supported settings for the exact model/API.
- Do not treat a low final-output token count as evidence of low reasoning usage.
- Do not set a tiny output ceiling that starves reasoning or causes incomplete responses.
- Track reasoning usage according to provider billing semantics; it may be reported as a subset of output.

## Call and workflow design

- Combine steps when they use the same context, have a single objective, and do not need independent validation.
- Split steps when they have different model/quality needs, independent work, security boundaries, or expensive specialist context.
- Parallelize independent I/O and analysis. Keep dependent steps sequential.
- Avoid LLM calls for deterministic glue, parsing, joins, math, and formatting.
- Bound all loops, tool rounds, retries, and recursive delegation.
- Cache validated intermediate results when inputs and freshness rules permit.

## Prompt and output efficiency

- Delete repeated instructions, redundant examples, and irrelevant context.
- Use concise but sufficient instructions; keep safety and correctness constraints intact.
- Request only fields the application consumes.
- Use structured outputs when they reduce parsing failures or retries.
- Avoid reproducing input records, logs, or source documents in the output.
- Define a clear stop condition and a useful fallback for incomplete results.
- Do not remove examples if they materially improve accuracy on an irregular task.

## Tools

- Lazy-load tools where supported.
- Keep tool definitions stable across calls when prefix caching benefits from it.
- Keep schemas concise but semantically complete.
- Limit tool results at the source (SQL projection, pagination, filters, aggregation).
- Return IDs, relevant fields, and evidence rather than entire objects.
- Do not send raw stack traces or huge logs if a targeted excerpt is enough.
- Use programmatic tool orchestration for deterministic chains where available.
- Validate tool output before using it as trusted application state.

## RAG and retrieval

- Use chunk boundaries that preserve semantic units.
- Apply tenant/user/permission filters before retrieval.
- Consider lexical + semantic (hybrid) search where evaluation supports it.
- Rerank candidate chunks before sending a bounded selection to the LLM.
- Deduplicate overlapping chunks.
- Keep source IDs and provenance so answers can be checked.
- Compress only after retrieval and preserve exact facts/quotes required by the task.
- Evaluate retrieval recall and answer quality together; the smallest context is not always the best context.

## Caching

Distinguish:
- **Prompt/prefix cache:** reuses computation for identical eligible prompt prefixes.
- **Semantic response cache:** reuses a previous answer for a sufficiently equivalent query.
- **Application/data cache:** reuses deterministic results from databases or APIs.

For prefix caching:
- Stable instructions and tool schemas first; dynamic values later, subject to provider rules.
- Preserve exact token sequence and ordering.
- Check model-specific minimum prefix, cache retention, write/read rates, and supported modalities.
- Measure hit rate and total cost; do not pad a prefix unless the economics justify it.
- Preserve conversation history when it creates a reusable prefix; compaction/truncation can change it.

For semantic/application caching:
- Key on tenant, user/authorization scope, locale, model/prompt version, data version, and relevant parameters.
- Include TTL and invalidation.
- Do not cross tenant or user boundaries.
- Do not reuse personalized, private, rapidly changing, or high-impact answers without exact validity checks.
- Prefer caching canonical public knowledge or validated templates.

## Multimodal workloads

- Measure text, image, audio, video, transcription, speech generation, and realtime usage separately.
- Resize/crop images only when task quality permits; use the model/provider's actual image token rules.
- Avoid resending unchanged assets if the API supports safe references or caching.
- Use voice activity detection or segmentation where appropriate; do not discard speech.
- Avoid transcribing or summarizing the same audio repeatedly.
- Compare speech-to-speech with STT → LLM → TTS on quality, cost/minute, latency, and user experience.
- Account for audio duration, frame sampling, resolution, and modality-specific billing.

## Offline and local optimization

- Batch jobs when latency tolerance allows and batch pricing/throughput is beneficial.
- Use lower-cost background/flex processing where available and suitable.
- Quantization reduces model memory/compute requirements; it does not inherently reduce prompt token count.
- Speculative decoding primarily improves generation speed; it does not guarantee lower billed token usage.
- Prefix/KV caching reduces repeated prefill computation; token billing behavior depends on the serving provider.
- Evaluate fine-tuning/distillation only when volume and task stability can amortize training and operations.

## Red flags

- Model chosen by brand or prestige, not task fit.
- Every step uses the highest reasoning setting.
- Full conversation or repository is attached to every call.
- Tool outputs are returned unfiltered.
- Every request launches multiple agents.
- Retries have no cap or idempotency.
- Caches ignore user permissions or freshness.
- Prices are copied into code and never updated.
- Token reduction is reported without quality evaluation.
- A faster or cheaper first stage creates more failures and retries.
