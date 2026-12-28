# 1. The framework: how to approach an AI system design question

Everything in AI system design is a trade-off between **quality, latency, cost, and risk**. Say that out loud early; interviewers listen for it.

## Four steps (about 35-45 minutes)

1. **Clarify requirements (5 min).** Who are the users? What does a good answer look like? What is the cost of a wrong answer?
2. **Estimate scale (5 min).** Requests per second, tokens per request, documents, growth. Use the [calculator](../tools/llm_capacity.py).
3. **High-level design (10 min).** Boxes and arrows: client, gateway, retrieval, model(s), tools, storage, evaluation.
4. **Deep dive and trade-offs (15+ min).** Pick the two riskiest components and go deep. Close with failure modes and how you would measure success.

## Questions that separate strong answers

| Ask | Why it matters |
|---|---|
| What is the cost of a wrong answer? | Decides human review, citations, refusal behaviour |
| Is freshness required? | Decides RAG vs fine-tuning vs both |
| Latency budget: first token vs full answer? | Decides streaming, model size, caching |
| Who owns the data, and who may see it? | Decides tenancy, ACL-aware retrieval, logging |
| How will we know it works? | Decides the evaluation plan (chapter 6) |

## The default skeleton

```
client -> gateway (auth, limits, routing, cache) -> orchestrator
                                                     |-- retrieval (index, rerank)
                                                     |-- model(s)
                                                     |-- tools (sandboxed)
                                                     '-- guardrails (in / out)
            logs + traces + eval hooks <--- every hop
```

## Common mistakes

- Jumping to "use a vector database" before stating what is being retrieved and why.
- Designing the happy path only. Models are probabilistic, so design the failure path first.
- No evaluation plan. "We will try it and see" is not a design.
- Ignoring cost until the end. Token cost is usually the largest variable cost line.

Next: [LLM gateway and routing](02-llm-gateway.md)
