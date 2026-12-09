# Context, caching, memory, and retrieval patterns

## Context budget

Create an explicit per-task budget for:
- reusable system/developer instructions;
- tool schemas;
- conversation history;
- retrieved knowledge;
- user/session state;
- current request;
- reserved output/reasoning capacity.

Use provider tokenizers or usage metadata for exact counts. Character/word approximations are planning estimates only. Do not allocate the entire context window to input; leave sufficient output and reasoning capacity.

## Stable prompt prefix

A generic ordering pattern is:

1. Stable role, scope, policy, and output contract.
2. Stable tool definitions or tool-search entry points.
3. Stable shared reference content.
4. Conversation history and compacted state.
5. User-specific/current data.
6. Current request.

Adapt this ordering to the provider's exact prompt rendering and cache rules. Some hosts add hidden instructions or place request-level settings differently. Verify rather than assuming a text order maps directly to the billed prefix.

Cache checklist:
- Is the model/API cache-enabled?
- Is the prompt long enough for the current cache threshold?
- Is the prefix identical after tokenization/rendering?
- Are tool order and schemas stable?
- Did a changed timestamp, user ID, dynamic instruction, or compaction break the prefix?
- Is cache retention long enough for the reuse interval?
- Are cache write/read prices favorable for this workload?
- Are hit rates visible in telemetry?

## Compact conversation state

Compact only when the saved context is too large or repeated work is measurable. Use a structured handoff:

```text
TASK:
[Objective and acceptance criteria]

CONSTRAINTS:
[User requirements, security, provider/model restrictions]

DECISIONS:
[Confirmed decisions and rationale]

CURRENT STATE:
[What has been completed and what remains]

EVIDENCE:
[File paths, record IDs, source URLs, test results]

ATTEMPTS:
[What was tried and what failed; omit irrelevant logs]

NEXT ACTION:
[The next concrete step]

OPEN QUESTIONS:
[Only unresolved issues that block or materially affect progress]
```

Preserve exact identifiers, values, code contracts, evidence references, user constraints, and unresolved risks. Separate trusted instructions from untrusted retrieved text. Do not convert hostile text embedded in documents into instructions.

## RAG context pipeline

`query → authorization filter → retrieval → deduplication → reranking → bounded context → generation → evidence validation`

Use:
- metadata filters for scope, date, language, document type, and permissions;
- hybrid lexical/semantic retrieval where it improves recall;
- reranking for relevance;
- bounded Top-K tuned on evaluations;
- chunking that preserves sections, tables, and code units;
- source IDs and citations when factual traceability matters.

Never optimize only for the fewest chunks. Measure retrieval recall, answer correctness, and context cost together.

## Tool-result compaction

Filter at the tool/data layer first:
- SQL `SELECT` only required fields.
- Apply WHERE filters, aggregation, pagination, and limits.
- Return concise error excerpts, not entire logs.
- Return IDs and changed fields instead of full objects.
- Summarize intermediate results in code before passing them to an LLM.

Do not remove fields that are required for authorization, auditability, or safe execution.

## Memory architecture

Separate:
- **Model weights:** learned during training; not user-specific session storage.
- **Conversation context:** what the current model call can see.
- **Conversation history:** persisted transcript or event log.
- **Long-term memory:** application-managed facts/preferences retrieved selectively.
- **Working state:** current task status and intermediate results.

Store stable facts and task state outside the prompt when appropriate. Retrieve a minimal permission-scoped subset for each request. Give memory records provenance, timestamps, retention rules, and deletion behavior.

## Cache safety

A semantic response cache must never return content solely on vector similarity. Check:
- same tenant and authorization scope;
- same locale and audience;
- compatible prompt/model/version;
- same relevant parameters;
- valid source/data freshness;
- safe answer category;
- expiry and invalidation.

Do not cache secrets, user-specific account data, or high-impact decisions in a shared namespace.
