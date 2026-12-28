# 5. Caching, latency and cost

Cost per request is roughly `input_tokens x input_price + output_tokens x output_price`. Output tokens are typically priced higher and generated serially, so they dominate latency too. Run the numbers with `tools/llm_capacity.py cost`. For a deeper catalogue of savings, see the companion repo `llm-cost-playbook`.

## Three kinds of cache

| Cache | Hit when | Risk |
|---|---|---|
| **Exact** (hash of prompt + params) | Identical request | Almost none; low hit rate on free text |
| **Semantic** (embedding similarity) | Similar request | Wrong answer served for a subtly different question. Scope per tenant, set a strict threshold, never cache personalized or time-sensitive answers |
| **Provider prompt cache** | Same long prefix | Needs a stable prefix: put static instructions and documents first, variable user input last |

## Latency anatomy

`total = queueing + time-to-first-token (prefill) + output_tokens x per-token decode time`

- Prefill scales with input length; decode scales with output length.
- **Stream** tokens so perceived latency is time-to-first-token.
- Cut output: structured short answers, `max_tokens`, no restating the question.
- Cut input: retrieve fewer, better chunks; trim history.
- Parallelize independent calls; run guardrail checks concurrently with generation where safe.

## Serving knobs (if you host models)

- **Continuous batching** raises throughput at some latency cost per request.
- **KV cache** memory grows with context length and batch size (`tools/llm_capacity.py kv`), often the real capacity limit.
- **Quantization** shrinks memory and speeds decode, with a quality cost you must measure.
- **Autoscaling** on queue depth or tokens in flight, not CPU.

## Rules of thumb

1. Route easy traffic to small models; reserve large models for hard cases.
2. Measure cost per *successful task*, not per call. Retries and failures are real cost.
3. Attribute spend to teams and features, or nobody optimizes it.

Prev: [Agents](04-agent-orchestration.md) | Next: [Evaluation](06-eval-pipelines.md)
