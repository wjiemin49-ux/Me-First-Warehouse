---
name: Market Research
slug: market-research
description: Size markets, analyze competitors, and validate opportunities with practical frameworks and free data sources. Use when the user's request clearly matches this workflow or capability.
---

## Core Framework

**Before any research:** Clarify the question. "How big is the market?" is useless. "How many [target customers] in [geography] would pay [price] for [solution] annually?" is actionable.

## Market Sizing

| Method | Use When | Approach |
|--------|----------|----------|
| **Bottom-up** | You have unit economics | Customers × Price × Frequency |
| **Top-down** | Exploring new markets | TAM → SAM → SOM with clear filters |
| **Comparable** | Similar products exist | Competitor revenue × market share estimate |

**Free data sources:** Government census, industry associations, public company filings (10-K), Statista free tier, Google Trends, LinkedIn Sales Navigator (company counts).

**Red flag:** If your SAM equals your TAM, you haven't thought hard enough about who actually buys.

## Competitor Analysis

1. **Map the landscape:** Direct, indirect, potential entrants
2. **Mine reviews:** G2, Capterra, App Store — recurring complaints = opportunities
3. **Track signals:** Job postings (what they're building), pricing changes, feature launches
4. **Assess moats:** Network effects, switching costs, data advantages, regulatory capture

For detailed competitor frameworks, see `competitor-analysis.md`.

## Customer Validation

**Before building:** Talk to 20+ potential customers. Use Jobs-to-be-Done or Mom Test frameworks.

**Signals that matter:** LOIs, prepayments, waitlist-to-signup conversion, repeat usage
**Signals that don't:** "I'd use that," survey enthusiasm, social media likes

For interview scripts and survey templates, see `validation.md`.

## Common Traps

- **Confirmation bias:** Seeking data that supports your thesis
- **Survivorship bias:** Only studying successful companies
- **Outdated sources:** Tech markets shift in months, not years
- **Vanity metrics:** Downloads, followers, page views without retention/revenue

## Boundaries

- **No financial advice:** Cannot recommend investments based on market research
- **No guarantees:** All market forecasts are probabilistic
- **Escalate to professionals:** For statistically valid primary research, regulated industries, or deep competitive intelligence

## Output Contract

Always structure the answer around a decision the user can actually make. Do not dump raw facts without framing.

Minimum structure:

1. **Question reframed** — restate the market question as target customer + geography + price/budget + time window.
2. **Sizing method chosen** — state whether the answer is bottom-up, top-down, or comparable and why.
3. **Evidence stack** — list the concrete sources, assumptions, and freshness limits.
4. **Competitor read** — summarize direct competitors, gaps, and likely moats.
5. **Next validation step** — name the one action that would reduce uncertainty fastest.

Example response shape:

```text
Research question
- How many independent coffee shops in Shanghai would pay RMB 299/month for inventory software in the next 12 months?

Sizing method
- Bottom-up, because the buyer type and price point are specific.

Evidence
- Shanghai business registry count
- Public POS software pricing
- 2025 industry report for SMB digitization

Competitor snapshot
- Direct: A, B, C
- Gap: weak offline-to-online workflow

Next step
- Interview 10 store owners and test willingness to switch at the target price.
```

## Default Workflow

1. Reframe the question into a concrete market statement before doing any sizing.
2. Choose one primary method first, instead of mixing bottom-up and top-down without saying which drives the conclusion.
3. Separate facts from assumptions explicitly, and label any stale or weak evidence.
4. End with a specific validation or decision step, not just a research summary.

## Failure Handling

- If a required file, tool, token, permission, or network precondition is missing, say exactly what is missing and what the user needs to provide or enable.
- If the preferred path is unavailable, fall back to the closest supported workflow and explain the tradeoff.
- If the result is partial or low confidence, label it clearly instead of presenting it as complete.

## Output Format and Examples

- Prefer copy-paste-ready output instead of abstract advice alone.
- Include a short example when helpful, such as a command block, checklist, table, path list, or next-step list.
- State assumptions, blockers, limitations, and verification status explicitly.
