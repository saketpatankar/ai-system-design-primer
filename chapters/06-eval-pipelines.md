# 6. Evaluation pipelines

You cannot improve or safely change what you cannot measure. Evaluation is the unit-test suite of AI systems, and it is the most under-built part of most designs.

## Layers

| Layer | What | When |
|---|---|---|
| **Offline evals** | Fixed labeled set, run on every prompt/model/retrieval change | CI, before merge |
| **Online monitoring** | Live metrics: thumbs, edits, escalations, task success, cost | Always on |
| **Human review** | Sampled expert grading, calibration of automated judges | Weekly, plus on incidents |
| **Red-teaming** | Adversarial inputs, injection, abuse | Before launch, then regularly |

## Building the dataset

- Start with 50-200 real examples from logs (with consent and privacy handling), covering normal, edge and failure cases.
- Every production bug becomes a new test case. The set grows from incidents.
- Version the dataset. Never tune on your only test set; hold out a split.

## Graders

- **Programmatic:** exact match, schema validity, regex, unit tests for generated code. Cheap and reliable; use whenever possible.
- **LLM-as-judge:** scalable, but biased (position, length, self-preference). Mitigate by randomizing order, hiding model names, using rubrics with anchored examples, and calibrating against human labels. See `modelmix` for a blind-judging implementation.
- **Human:** the ground truth; use for calibration and high-stakes slices.

## Gating a release

Compare **candidate vs baseline** on the same set, report per-slice results (not just the average), require no regression on critical slices, and look at confidence intervals; with 100 examples a 2-point difference is noise.

## Metrics to define up front

Task success rate, groundedness/citation accuracy (RAG), refusal correctness, latency p50/p95, cost per successful task, escalation rate.

## Trap

Optimizing a metric that proxies the goal (for example, judge score) until it stops tracking the goal. Re-check against human review regularly.

Prev: [Caching and cost](05-caching-and-cost.md) | Next: [Reliability and safety](07-reliability-and-safety.md)
