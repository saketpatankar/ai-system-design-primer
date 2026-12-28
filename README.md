# AI System Design Primer

**Learn how to design LLM-powered systems, and prepare for AI system design interviews. Free and open source.**

Classic system design resources teach load balancers and databases. AI systems add new trade-offs: probabilistic outputs, token economics, retrieval quality, evaluation, and prompt injection. This primer covers those, in the spirit of "everything is a trade-off".

## Contents

| # | Chapter | You will learn |
|---|---|---|
| 1 | [Framework](chapters/01-framework.md) | A four-step approach and the questions that matter |
| 2 | [LLM gateway and routing](chapters/02-llm-gateway.md) | Routing, fallbacks, retries, circuit breakers |
| 3 | [RAG at scale](chapters/03-rag-at-scale.md) | Chunking, hybrid retrieval, reranking, ACLs, freshness |
| 4 | [Agent orchestration](chapters/04-agent-orchestration.md) | Workflows vs agents, budgets, tools, state |
| 5 | [Caching, latency and cost](chapters/05-caching-and-cost.md) | Three kinds of cache, latency anatomy, serving knobs |
| 6 | [Evaluation pipelines](chapters/06-eval-pipelines.md) | Datasets, graders, judge bias, release gates |
| 7 | [Reliability and safety](chapters/07-reliability-and-safety.md) | Injection, exfiltration, least privilege, kill switches |
| 8 | [Streaming and latency budgets](chapters/08-latency-and-streaming.md) | Budgets, streaming, trust-building UX |

**Worked solutions:** [Enterprise knowledge assistant](solutions/enterprise-rag-assistant.md) and [Coding agent platform](solutions/coding-agent-platform.md).

**Flashcards:** import [`resources/anki_ai_system_design.csv`](resources/anki_ai_system_design.csv) into Anki (File > Import, two fields: front and back).

## Back-of-envelope calculators

Standard library only; you supply the assumptions (prices and throughput change constantly).

```bash
python tools/llm_capacity.py cost --in-tokens 4000 --out-tokens 400 --price-in 3 --price-out 15 --cached 0.5 --requests-per-day 75000
python tools/llm_capacity.py kv --layers 32 --kv-heads 8 --head-dim 128 --seq 8192 --batch 16
python tools/llm_capacity.py gpus --rps 20 --out-tokens 500 --tps-per-gpu 2000
python tools/llm_capacity.py vectors --docs 10000000 --chunks 10 --dims 1024
```

The `3` and `15` above are illustrative placeholders, not any vendor's prices.

## Study plans

| Time | Do this |
|---|---|
| 1 day | Chapter 1, skim 3-5, read one worked solution, drill the flashcards |
| 1 week | All chapters, both solutions (redraw the diagram from memory), flashcards daily |
| Ongoing | Design a system you use daily, then compare with the chapters |

## Contributing

Corrections, new worked solutions, diagrams, flashcards and translations are welcome. Keep claims vendor-neutral and avoid hard-coding prices or model names that go stale. Run `python -m unittest discover -s tests` before opening a PR (it validates links and the flashcard file).

## Related

- `llm-cost-playbook`: ways to cut token spend, with runnable models
- `modelmix`: blind-compare model outputs and merge the best parts
- `promptdiet`: find and trim token waste in prompts

## License

MIT
