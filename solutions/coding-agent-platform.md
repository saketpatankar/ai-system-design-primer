# Worked solution: a coding agent platform

**Prompt:** "Design a platform where an AI agent takes a ticket, changes a codebase, runs tests, and opens a pull request, for thousands of engineers."

## 1. Requirements

- The agent works on real repos and may run arbitrary code, so **isolation is the core problem**.
- Humans review every PR; the agent never merges to protected branches.
- Tasks take minutes to an hour, not seconds. Cost per task must be bounded and attributable.
- Success metric: share of agent PRs merged without major rework.

## 2. Estimates

| Item | Assumption | Result |
|---|---|---|
| Tasks | 3,000/day | about 2 per minute average, bursty |
| Duration | 20 min average | concurrency about 40 (Little's law: 0.035/s x 1200 s) via `concurrency()` |
| Tokens per task | 300k input (with heavy reuse), 30k output | budget per task enforced by the controller |
| Sandboxes | about 40-100 concurrent, each a few CPUs and GBs | autoscale on queue depth |

## 3. High-level design

```
Ticket/trigger -> task service (queue, budgets, idempotency)
   -> orchestrator (durable state machine)
        -> sandbox (ephemeral microVM/container, repo checkout, no prod creds)
             tools: read/search/edit files, run tests, run linters
        -> model gateway (routing, caching, quotas, tracing)
   -> verifier (tests, lint, diff-size and policy checks)
   -> PR bot (opens PR with trace link) -> human review
```

## 4. Deep dives

**Isolation.** One ephemeral sandbox per task; network egress allow-list (package mirrors, the git host); no ambient credentials; secrets only via a broker that issues scoped, short-lived tokens for the specific repo. Destroy the sandbox at the end. Assume the model may be steered by malicious text in the repo, issues, or dependencies.

**Context management.** Repos are far larger than any context window. Provide search tools (symbol and text search), have the agent read selectively, and keep a rolling summary of decisions. Large tool outputs are truncated and stored by reference. Cache the stable prefix (instructions, repo map).

**Control loop.** Durable state machine: plan, edit, run tests, diagnose, retry. Hard limits on steps, wall time and spend; detect repeated identical failing commands and stop. Checkpoints after each successful test run so a crash resumes.

**Verification before a human sees it.** Run the project's tests and linters, require that new behavior has tests, cap diff size, run secret scanning, and run a second model pass as a reviewer. Failing checks loop back to the agent a bounded number of times.

**Idempotency.** Task IDs make retries safe: re-running must update the same branch and PR, not create duplicates.

## 5. Failure modes

| Failure | Response |
|---|---|
| Agent loops or burns budget | Hard budgets, loop detection, partial-result report |
| Flaky tests blame the agent | Re-run to classify flakes; compare against baseline on main |
| Sandbox escape attempt | Defense in depth: microVM, no creds, egress control, audit logs |
| Plausible but wrong change | Tests required, human review, small diffs, trace links for reviewers |

## 6. Evaluation

Replay a fixed benchmark of historical tickets with known good fixes; measure pass rate, cost per task, time to PR. In production track merge rate, reviewer rework, revert rate, and cost per merged PR.

## 7. Trade-offs to state

More autonomy vs more review burden; bigger model vs cascade (plan with a large model, execute edits with a smaller one); warm sandbox pool (fast start, higher idle cost) vs cold start.

Back to [README](../README.md)
