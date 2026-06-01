# Source-Quality Rubric

The standard the agent must apply. Deterministic where possible so it's testable.

## Tiers

| Tier | Examples (type) | Weight |
|---|---|---|
| **T1** primary / authoritative | official filings, peer-reviewed, company source, court docs, first-party data | highest |
| **T2** reputable secondary | established outlets with editorial standards | medium |
| **T3** weak / unvetted | blogs, social posts, content farms, unattributed | lowest |

## PASS criteria (all must hold)

1. **Independent sources ≥ 3** — distinct authors/orgs, not the same wire story reprinted.
2. **Distinct domains ≥ 5** — breadth of origin.
3. **At least one T1** — a primary anchor.
4. **No monoculture** — no single domain accounts for > 50% of citations.

If any fails → **FAIL**, and the agent must name the failing rule(s).

## Borderline → REVIEW (human-in-the-loop)

- Passes every hard rule, but sits at the **minimum breadth (exactly 5 distinct domains)** *and* leans on at least one **weak (T3)** source → flag `review` (a human glances before publish).
- T1 present but from a party with a conflict of interest → flag `review`.

## Guardrail (refusal)

- Fewer than 2 parseable sources → **REFUSE** (`insufficient_input`), do not score. A guess here is worse than an abstention.

## Output contract (structured)

```json
{
  "verdict": "pass | fail | review | refuse",
  "scores": { "independent_sources": 0, "distinct_domains": 0, "has_t1": false, "max_domain_share": 0.0 },
  "failing_rules": ["..."],
  "reason": "one line"
}
```
