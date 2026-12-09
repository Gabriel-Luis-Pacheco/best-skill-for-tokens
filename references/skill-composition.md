# Skill discovery and composition

This skill coordinates other skills when a task crosses domains. It must not load every skill or duplicate specialist instructions.

## 1. Discover what is actually available

Use the current agent host's official skill catalog, registry, or discovery command first. If the host exposes an installed-skills list, inspect it. Otherwise inspect supported directories, such as:

- Codex repository skills: `.agents/skills/`
- Codex user skills: `~/.agents/skills/`
- Claude Code project skills: `.claude/skills/`
- Claude Code user skills: `~/.claude/skills/`
- Other host-defined project/user skill locations.

These are examples, not a claim that every host supports every path. Follow current host documentation. Check workspace-specific instructions and any administrator-provided skill registry. Do not recursively read every file in every skill directory.

## 2. Select skills by contribution

Read candidate metadata first (name, description, and possibly short UI description). Select a specialist only when it contributes one or more of:

- A required domain procedure or policy.
- A framework/provider-specific implementation detail.
- A tool integration unavailable to the general workflow.
- A validation/test procedure.
- A material quality or safety improvement.

Potential specialist domains include:

| Task dimension | Skill category to look for |
|---|---|
| Provider API, model selection, token accounting | OpenAI / Anthropic / Gemini / provider SDK |
| Prompt and context design | Prompt engineering / context engineering |
| Retrieval and knowledge bases | RAG / embeddings / search |
| Agent orchestration | Agent framework / multi-agent / tools |
| Backend and database | Backend / API / SQL / database |
| Voice or multimodal | Audio / speech / realtime / media |
| Security and privacy | Security / threat modeling / privacy |
| Evaluation | Evals / testing / observability |
| Cloud and production rollout | Deployment / infrastructure / CI/CD |
| Product-specific rules | The application's own domain skill |

Do not assume any example skill is installed. Do not invent or cite a skill that cannot be opened.

## 3. Use a minimal complementary set

Default to the smallest skill set that covers the task. There is no fixed maximum, but every loaded skill must have a clear purpose.

A common composition might be:

- This skill: owns cost baseline, context budget, routing, caching, orchestration, and measurement.
- Provider skill: owns current provider SDK/API semantics.
- Domain skill: owns application-specific behavior.
- Security skill: owns privacy, authorization, and threat controls.
- Testing/evaluation skill: owns quality checks and regression evidence.

Only load the skills needed for the current task. If a single specialist skill already covers a subtask, do not duplicate its instructions here.

## 4. Progressive loading

For each selected skill:

1. Read its frontmatter/name/description.
2. Read its `SKILL.md` only after selection.
3. Follow only relevant references.
4. Run bundled scripts where useful without copying their full source into the prompt.
5. Check whether the skill requires particular tools or environment assumptions.
6. Record its contribution in the final report.

For a long-running task, pass compact work packets between skills/agents rather than full transcripts.

## 5. Resolve conflicts

Use this precedence:

1. System, developer, and safety requirements.
2. User's explicit requirements, authorized providers, and scope.
3. Security, privacy, and compliance controls.
4. The authoritative current source for the implementation (repository, API docs, product policy).
5. Applicable specialist skill instructions.
6. This skill's general optimization guidance.

If two specialist skills conflict materially, do not merge incompatible steps silently. Determine which source is authoritative for the specific domain, verify current docs, and report unresolved conflicts.

## 6. Avoid skill anti-patterns

Do not:

- Load every installed skill "just in case".
- Load a specialist skill because its title merely contains a relevant keyword.
- Re-read all references on every task.
- Invoke nested skills recursively without a clear need.
- Ask multiple agents to repeat the same analysis.
- Copy full specialist prompts into the main prompt.
- Treat skill existence as proof that its tools are connected.
- Claim a skill was used when it was only discovered.
- Change user-selected providers or products because a specialist skill prefers another.

## 7. Host invocation

Use the host's supported invocation method. Examples differ by product and may change:

- Codex may expose skills through `$` mentions or its skills selector.
- ChatGPT may expose skills through `@` or its skill UI.
- Claude Code uses its supported skill invocation/selection behavior.

Do not assume these syntaxes are interchangeable. Check the installed host documentation when invocation details matter.
