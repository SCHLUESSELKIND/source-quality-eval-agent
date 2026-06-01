# Source-Quality Eval Agent

An n8n AI agent that decides whether a piece of research/news is **trustworthy enough to publish** — and an **eval suite** that holds the agent to that standard and catches regressions when the prompt or model changes.

> This is the "AI works in a demo vs. works in production" problem, made concrete. The agent is the easy part. **The evals are the hard part — and the point.**

---

## Why this exists (the AI-Trust thesis)

LLMs are confident liars. If you let an agent green-light content, you need to know — measurably — how often it's right, where it fails, and whether your last change made it worse. This repo is that measurement.

- **Guardrails:** the agent must return structured output; insufficient sources → hard refusal, not a guess.
- **Human-in-the-loop:** borderline scores are flagged for review, not auto-published.
- **Observability:** every verdict carries per-rule scores and reasons (a trace, not a vibe).
- **Evals + regression gate:** a labeled gold set + `run_evals.py` that **exits non-zero** if accuracy drops below threshold. Wire it into CI and the agent can't silently rot.

This is a sanitized, generalized version of the source-quality discipline I run on my own content pipeline (≥3 independent sources, tier hierarchy, no single-domain monoculture).

---

## The standard (formalized)

See [`evals/rubric.md`](evals/rubric.md). In short, content **passes** only if:
1. ≥ 3 independent sources, **and**
2. ≥ 5 distinct domains, **and**
3. ≥ 1 Tier-1 source, **and**
4. no single domain is > 50% of citations (no monoculture).

The agent's job is to apply this judgment to messy real input; the eval suite's job is to verify the agent applies it *correctly*.

---

## Run it (green, offline, no keys)

```bash
cd evals
python3 run_evals.py            # runs the deterministic reference grader
```

You'll get a scorecard: accuracy, precision/recall on the PASS class, a per-rule confusion breakdown, and a pass/fail gate.

## Run it against the live n8n agent

```bash
export GRADER=agent
export AGENT_URL="https://your-n8n/webhook/source-quality"
python3 run_evals.py
```

Same gold set, same metrics — now scoring the actual LLM agent. That's the eval.

## Files

```
evals/
  rubric.md           the standard, formalized
  dataset.jsonl       labeled gold cases (pass/fail + which rule fails)
  grader.py           system-under-test: reference (rules) | agent (n8n webhook)
  run_evals.py        the harness: metrics + regression gate
workflow/
  source-quality-agent.workflow.json   the n8n AI-agent workflow   (next build step)
LOOM_SCRIPT.md        2-minute walkthrough storyboard               (next build step)
```

MIT licensed. No secrets — bring your own AGENT_URL.
