# Loom storyboard — Source-Quality Eval Agent (~2:00)

**Goal of the video:** prove, in two minutes, that I build *trustworthy* AI — agent + evals + guardrails — not just a demo. Tone: calm senior engineer, no hype. Screen recording, my voice.

**Setup before recording:** terminal in `evals/`, n8n open on the workflow canvas, the rubric visible in a tab. Test data only.

---

### 0:00–0:15 · The thesis (talking head or canvas)
> "Anyone can wire an AI agent in n8n. The hard part — and the part that matters in production — is knowing whether you can *trust* it. So I built an agent that judges source quality, and an eval suite that holds the agent to that standard. Let me show both."

### 0:15–0:45 · The agent (n8n canvas)
- Pan the workflow left→right.
> "Webhook in. First a **cheap guardrail** — fewer than two sources and it refuses, before spending a model call. Then the **agent** runs the rubric at temperature zero, and a **structured-output parser** forces a valid verdict — pass, fail, review, or refuse. If it's borderline, it doesn't auto-publish — it routes to a **human review** queue."
- Hover the sticky note. Click the Agent node, show the system prompt = the rubric.

### 0:45–1:05 · One live run
- Trigger with a clean test payload → show `pass` + per-rule scores.
- Trigger with a monoculture payload → show `fail` + `failing_rules: ["max_domain_share"]`.
> "Notice it doesn't just say no — it says *which rule* failed. That's observability, not a vibe."

### 1:05–1:45 · The evals (terminal) — the real point
- Run `python3 run_evals.py`.
> "Here's what most people skip. A labeled gold set, and a harness that scores the agent: accuracy, precision so we don't publish junk, recall so we don't block good content — and whether it failed for the *right reason*. There's a regression gate: drop below threshold and it exits non-zero. Wire that into CI and the agent can't silently rot when I change the prompt or the model."
- Point at the `GRADER=agent` line.
> "Same gold set runs against the live n8n agent with one env var. That's the eval loop."

### 1:45–2:00 · The close
> "This is the source-quality discipline I already run on my own content pipeline, generalized. I didn't learn this for the application — I make AI trustworthy enough to run a business on. That's the workstream I want at n8n."

---

**On-screen end card:** repo link · "github.com/SCHLUESSELKIND/source-quality-eval-agent" · "Tom Frerich — n8n in production."

**Do NOT show:** real emails, domains, API keys, the production orchestrator internals. Test data only. Run `SECURITY_CHECKLIST.md` before publishing the repo or the video.
