# 2. The LLM gateway and model routing

A gateway is the single choke point between your product and model providers. Build it early; retrofitting is painful.

## Responsibilities

- **Auth, quotas, rate limits** per user, team and tenant (token-based, not just request-based).
- **Routing** to a model by task, cost and health.
- **Fallbacks** when a provider is slow, down, or rate limiting.
- **Caching** (exact, semantic, and provider prompt caching).
- **Observability**: tokens, latency, cost, model, prompt version, outcome.
- **Policy**: redaction, allow-lists, audit logs.

## Routing strategies

| Strategy | How | Trade-off |
|---|---|---|
| Static by task | Classifier or endpoint picks the model | Simple, predictable; misses per-request variance |
| Cascade | Try the cheap model first; escalate if confidence is low | Big savings; adds latency on escalation; needs a reliable confidence signal |
| Router model | A small model predicts which model is needed | Flexible; the router itself needs evaluation |
| Hedged requests | Send to two providers, take the first good answer | Lowest tail latency; roughly doubles cost on hedged traffic |

## Failure handling

- Timeouts per hop, not one global timeout. Streaming requests need an idle timeout, not only a total one.
- Retries with exponential backoff and jitter, capped by a retry budget (for example 10% of traffic) so retries cannot amplify an outage.
- Circuit breaker per provider/model. Open it on error rate or latency, probe with a trickle to close it.
- Degrade gracefully: smaller model, shorter context, cached answer, or an honest "try again" rather than a hang.

## Key trade-offs

- **One provider vs many:** many gives resilience and leverage, but prompts rarely transfer 1:1, so you need per-model prompt variants and evals.
- **Build vs buy a gateway:** buy to start; build when you need custom policy, tenancy, or cost attribution.

Prev: [Framework](01-framework.md) | Next: [RAG at scale](03-rag-at-scale.md)
