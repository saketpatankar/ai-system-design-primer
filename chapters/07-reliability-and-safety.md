# 7. Reliability and safety

Treat the model as an **untrusted, probabilistic component** inside a trusted system. Safety comes from the architecture around it, not from the prompt alone.

## Threats

| Threat | Example | Mitigation |
|---|---|---|
| **Prompt injection** (direct) | User says "ignore previous instructions" | Don't put secrets or privileges in the prompt; enforce permissions in code |
| **Indirect injection** | A retrieved web page or email contains hidden instructions | Treat all retrieved/tool content as data. Separate it clearly, restrict what actions follow from it, require confirmation for sensitive actions |
| **Data exfiltration** | Model is tricked into sending private data to a URL | Egress allow-lists, no auto-rendered remote images or links from model output, redact secrets |
| **Excessive agency** | Agent has write access it does not need | Least privilege, scoped short-lived credentials, approval gates |
| **Hallucination** | Confident wrong answer | Grounding with citations, abstain when retrieval is weak, verify with tools |
| **PII leakage** | User data in logs or prompts | Redaction at the gateway, retention limits, tenant isolation |

## The "lethal trifecta" check

An agent is especially dangerous if it simultaneously has (1) access to private data, (2) exposure to untrusted content, and (3) a way to communicate externally. Remove at least one leg by design.

## Reliability patterns

- **Validate outputs:** parse structured output with a strict schema; on failure, retry once with the error, then fall back.
- **Defense in depth:** input filters, output filters, and action-level permissions. Any single layer will miss things.
- **Kill switches and feature flags** per model, per tool, per tenant.
- **Canary and shadow:** send a small share of traffic (or a shadow copy) to a new model/prompt and compare before cutting over.
- **Graceful abstention:** "I do not know" is a feature. Measure it.

## Operational basics

Audit log of every tool action with who/what/why, SLOs for availability and latency, incident runbooks that include "disable the model/tool", and regular review of traces for new failure patterns.

Prev: [Evaluation](06-eval-pipelines.md) | Next: [Latency and streaming](08-latency-and-streaming.md)
