# 4. Agent orchestration

An agent is a loop: the model decides, a tool acts, the result goes back to the model, repeat until done. Most production "agents" should be **workflows with a little model judgment**, not open-ended loops.

## Workflow vs agent

| | Workflow | Agent loop |
|---|---|---|
| Control flow | Fixed in code | Chosen by the model |
| Predictability | High | Lower |
| Cost / latency | Bounded | Can run away |
| Use when | Steps are known | The path depends on what is discovered |

Start with a workflow. Add model-driven branching only where it earns its keep.

## Core components

- **Planner / loop controller** with hard limits: max steps, max tokens, max wall time, max spend.
- **Tool layer:** typed schemas, validation, timeouts, idempotency keys, least-privilege credentials.
- **State:** durable run state (so a crash resumes rather than restarts) separate from the model's context.
- **Memory:** short-term (the context window), long-term (retrieved notes). Summarize and prune deliberately.
- **Human-in-the-loop:** approval gates for irreversible actions.

## Multi-agent: when and why

Splitting into specialist agents helps with context isolation, parallelism, and independent verification. It costs more tokens and adds coordination bugs. A good default is one orchestrator with sub-agents that return **short, structured results**, not transcripts.

## Failure modes

- **Infinite or wasteful loops:** enforce step and spend budgets, and detect repeated identical tool calls.
- **Tool misuse:** validate arguments server-side; never trust the model to respect a schema.
- **Compounding errors:** a 95%-reliable step repeated 10 times succeeds only about 60% of the time (0.95^10). Shorten chains, add checkpoints and verification.
- **Context bloat:** tool outputs pile up. Truncate, summarize, or store large results by reference.
- **Side effects on retry:** use idempotency keys so a retried "send email" does not send twice.

## Design checklist

Budgets set? Durable state? Idempotent tools? Approval for irreversible steps? Traces for every step? An evaluation set of multi-step tasks?

Prev: [RAG](03-rag-at-scale.md) | Next: [Caching and cost](05-caching-and-cost.md)
