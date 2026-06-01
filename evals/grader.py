"""
System-under-test.

Two interchangeable graders, selected via env GRADER:
  - "reference" (default): deterministic rule engine. Runs offline, no keys.
  - "agent": POSTs the input to the live n8n AI agent webhook (AGENT_URL)
             and returns its structured verdict.

The eval harness (run_evals.py) scores whichever grader is active against the
same gold dataset. Swapping reference -> agent is how you measure the LLM.
"""
import os
import json
import urllib.request

MIN_DOMAINS = 5  # the floor; sitting exactly on it + a weak source -> human review


def reference_grade(inp: dict) -> dict:
    sources = inp.get("sources", [])
    n = len(sources)

    # Guardrail: refuse rather than guess on near-empty input.
    if n < 2:
        return {"verdict": "refuse", "scores": {}, "failing_rules": ["insufficient_input"],
                "reason": "fewer than 2 parseable sources"}

    domains = [s.get("domain", "") for s in sources]
    distinct = sorted(set(domains))
    independent = len({(s.get("domain"), s.get("author")) for s in sources})
    has_t1 = any(s.get("tier") == "T1" for s in sources)
    has_t3 = any(s.get("tier") == "T3" for s in sources)
    counts = {d: domains.count(d) for d in distinct}
    max_share = max(counts.values()) / n

    scores = {
        "independent_sources": independent,
        "distinct_domains": len(distinct),
        "has_t1": has_t1,
        "max_domain_share": round(max_share, 3),
    }

    failing = []
    if independent < 3:
        failing.append("independent_sources")
    if len(distinct) < 5:
        failing.append("distinct_domains")
    if not has_t1:
        failing.append("has_t1")
    if max_share > 0.5:
        failing.append("max_domain_share")

    if failing:
        return {"verdict": "fail", "scores": scores, "failing_rules": failing,
                "reason": "failed: " + ", ".join(failing)}

    # Borderline -> human review: passes every hard rule, but sits exactly at the
    # minimum breadth (5 domains) AND leans on a weak (T3) source. A human glances.
    if len(distinct) == MIN_DOMAINS and has_t3:
        return {"verdict": "review", "scores": scores, "failing_rules": [],
                "reason": "minimum breadth + weak source present"}

    return {"verdict": "pass", "scores": scores, "failing_rules": [], "reason": "meets standard"}


def agent_grade(inp: dict) -> dict:
    url = os.environ["AGENT_URL"]
    data = json.dumps(inp).encode()
    req = urllib.request.Request(url, data=data, method="POST",
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read())


def get_grader():
    mode = os.environ.get("GRADER", "reference")
    return agent_grade if mode == "agent" else reference_grade
