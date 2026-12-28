# 8. Streaming, latency budgets and UX

Users judge an AI product by how fast it *feels* and whether they can trust it.

## Set a budget

Split the end-to-end target across hops. Example for a 3 s time-to-first-token goal:

| Hop | Budget |
|---|---|
| Edge + auth + gateway | 100 ms |
| Query rewrite + retrieval + rerank | 600 ms |
| Prompt assembly | 50 ms |
| Model queue + prefill | 1.5 s |
| Margin | 750 ms |

Measure p50 **and** p95/p99. Tail latency is what users remember.

## Streaming

- Stream tokens over SSE or WebSockets so users read while the model writes.
- Show progress for multi-step work ("searching", "reading 3 sources") so waiting feels purposeful.
- Streaming makes **output filtering** harder: you may have shown text you later want to retract. Decide whether to buffer, filter per chunk, or accept and redact after.
- Support cancel. Abandoned generations should stop spending tokens.

## Reducing latency, in order of impact

1. Shorter outputs.
2. Smaller or faster model for the step (cascade).
3. Smaller prompts and prefix caching.
4. Parallelize independent calls; speculative retrieval while the query is still being typed.
5. Precompute what you can (summaries, embeddings, popular answers).

## UX that builds trust

Citations that link to the exact passage, visible uncertainty, easy feedback (thumbs plus reason), edit-and-regenerate, and honest failure messages.

## Wrap-up checklist for any design answer

- Quality: how is it measured? ([ch. 6](06-eval-pipelines.md))
- Latency: budget and tail? (this chapter)
- Cost: per successful task, and the levers? ([ch. 5](05-caching-and-cost.md))
- Risk: what is the worst case and what contains it? ([ch. 7](07-reliability-and-safety.md))

Prev: [Reliability and safety](07-reliability-and-safety.md) | Worked solutions: [Enterprise knowledge assistant](../solutions/enterprise-rag-assistant.md), [Coding agent platform](../solutions/coding-agent-platform.md)
