# 3. Retrieval-augmented generation (RAG) at scale

RAG = retrieve relevant context, then generate with it. Most quality problems are **retrieval** problems, not model problems. Debug retrieval first.

## Pipeline

```
ingest -> parse -> chunk -> embed -> index          (offline, incremental)
query -> rewrite -> retrieve -> rerank -> assemble -> generate -> cite   (online)
```

## Decisions that matter

| Decision | Options | Guidance |
|---|---|---|
| Chunking | Fixed size, by structure (headings), semantic | Respect document structure; keep a parent link so you can expand context |
| Retrieval | Dense vectors, keyword (BM25), hybrid | Hybrid wins often: keywords catch IDs and rare terms, vectors catch paraphrase |
| Reranking | None, cross-encoder, LLM | Retrieve wide (50-100), rerank to a small top-k. Biggest quality lever per dollar |
| Freshness | Re-embed on change, TTL, event-driven | Store a content hash per chunk so unchanged chunks are skipped |
| Access control | Filter at query time | Enforce ACLs in the retrieval filter, never in the prompt |

## Scale numbers (estimate, then verify)

Use `tools/llm_capacity.py vectors`. Example: 10M documents x 10 chunks x 1024 dims x 4 bytes x 1.5 index overhead is about 570 GB. At that size, think quantization, sharding, and tiering (hot index in memory, cold on disk).

## Failure modes

- **Right document, wrong chunk:** answer exists but is split across chunks. Fix with parent-child expansion.
- **Stale index:** answers cite deleted or outdated content. Track ingest lag as a metric.
- **Permission leak:** retrieval ignored ACLs. This is a security bug, so test it explicitly.
- **Lost in the middle:** too much context buries the key passage. Prefer fewer, better chunks.
- **Prompt injection via documents:** retrieved text is untrusted input. See [reliability and safety](07-reliability-and-safety.md).

## Measure it

Separate **retrieval metrics** (recall@k, MRR on a labeled query set) from **answer metrics** (groundedness, correctness). See [evaluation](06-eval-pipelines.md).

Prev: [Gateway](02-llm-gateway.md) | Next: [Agent orchestration](04-agent-orchestration.md)
