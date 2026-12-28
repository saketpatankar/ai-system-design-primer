# Worked solution: an enterprise knowledge assistant

**Prompt:** "Design an assistant that answers employee questions using internal documents (wikis, tickets, drive files, chat) for a 50,000-person company."

## 1. Requirements

- Users: all employees. Questions about policy, how-tos, who owns what.
- Wrong answers hurt (HR, legal, security topics), so **citations are mandatory** and the assistant must abstain when unsure.
- **Hard requirement:** a user must never see content they cannot access in the source system.
- Freshness: edits visible within 15 minutes.
- Targets: p95 time-to-first-token under 3 s; answer within 15 s.

## 2. Estimates

| Item | Assumption | Result |
|---|---|---|
| Users | 50k, 30% weekly active, 5 queries/day on active days | about 75k queries/day, peak about 10 per second |
| Documents | 20M, about 8 chunks each | 160M chunks |
| Index size | 160M x 1024 dims x 4 B x 1.5 | about 0.9 TB, so sharded, quantization worth considering |
| Tokens per query | 4k in (retrieved context), 400 out | cost per query from `tools/llm_capacity.py cost` with your prices |

## 3. High-level design

```
Connectors (wiki, drive, tickets) -> ingest queue -> parse/chunk -> embed -> index (+ ACL metadata)
                                                  \-> permission sync (groups, ACL changes)

Client -> gateway -> orchestrator -> query rewrite -> hybrid retrieve (ACL filter) -> rerank
                                  -> generate with citations -> output checks -> stream to client
                       traces + feedback -> eval store
```

## 4. Deep dives

**Access control (the risky part).** Store each chunk's ACL (users/groups) as filterable metadata. Resolve the caller's groups at query time and filter *inside* the retrieval query. Sync permission changes on a faster path than content changes: revoking access must take effect in minutes. Never rely on the prompt to hide content. Add an automated test that queries as user A for user B's private doc and asserts zero hits.

**Retrieval quality.** Hybrid (keyword + vector), retrieve about 100, cross-encoder rerank to about 8, expand with parent sections. Rewrite follow-up questions into standalone queries using chat history.

**Grounding.** The prompt requires every claim to cite a chunk ID; a post-check verifies each cited chunk exists in the retrieved set and that the quote appears in it. If top rerank score is below a threshold, answer "I could not find this" and suggest an owner or channel.

**Freshness.** Connector webhooks plus periodic crawl as a safety net; content-hash per chunk so only changed chunks are re-embedded; track ingest lag as an SLO.

## 5. Failure modes

| Failure | Response |
|---|---|
| Stale or deleted source cited | Verify document still exists at answer time; show last-updated date |
| Prompt injection inside a document | Treat retrieved text as data; no tools with side effects in this product |
| Provider outage | Gateway fallback to a second provider; degrade to search results only |
| Cost spike | Per-user quotas; cache popular questions per tenant scope; cascade to a smaller model for simple lookups |

## 6. Evaluation

300-question golden set built from real (consented) queries plus a security set of cross-permission probes. Gate releases on: recall@8, groundedness, abstention correctness, zero permission leaks, p95 latency. Online: thumbs, "no answer" rate, escalations to humans.

## 7. Trade-offs to state

Fresh vs cheap ingestion; strict abstention vs usefulness; one big index vs per-tenant indexes (isolation vs operational cost).

Back to [README](../README.md)
